"""Seed DataVault with a complete, self-contained demo.

Creates users, a realistic NYC-taxi-shaped CSV (generated offline so no internet
is required), two datasources, five DQ rules, runs the real pipeline on both,
and adds sample incidents, a schema-change event and a lineage graph.
"""
from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = "Load DataVault demo data (users, datasets, pipeline runs, incidents)."

    def handle(self, *args, **options):
        from django.contrib.auth import get_user_model

        from apps.catalog.models import DataSource
        from apps.incidents.models import Incident
        from apps.lineage.models import LineageEdge, LineageNode
        from apps.pipeline.models import PipelineRun
        from apps.rules.models import DQRule
        from apps.schema_tracker.models import SchemaChangeEvent

        User = get_user_model()

        self.stdout.write("Creating users...")
        admin = self._user(User, "admin", "admin", "admin")
        steward = self._user(User, "steward", "steward", "steward")
        self._user(User, "viewer", "viewer", "viewer")

        self.stdout.write("Generating NYC taxi sample CSV...")
        self._generate_csv()

        self.stdout.write("Registering datasources...")
        csv_ds, _ = DataSource.objects.get_or_create(
            name="NYC Taxi (CSV)",
            defaults=dict(
                description="10k-row NYC taxi sample ingested from a local CSV file.",
                connector_type="csv",
                connection_config={"path": "local_data/nyc_taxi_sample.csv"},
                owner=admin,
                sensitivity="internal",
                tags=["demo", "taxi", "csv"],
            ),
        )
        fs_ds, _ = DataSource.objects.get_or_create(
            name="NYC Taxi (Filesystem Watch)",
            defaults=dict(
                description="Same taxi data ingested via the watched local folder.",
                connector_type="filesystem",
                connection_config={"folder": "local_data"},
                owner=steward,
                sensitivity="internal",
                tags=["demo", "taxi", "filesystem"],
            ),
        )

        self.stdout.write("Creating DQ rules...")
        self._rules(DQRule, csv_ds, admin)

        self.stdout.write("Running pipeline on both datasources...")
        from apps.pipeline.runner import run_pipeline

        summary_csv = run_pipeline(csv_ds.id, triggered_by="manual")
        summary_fs = run_pipeline(fs_ds.id, triggered_by="manual")

        self.stdout.write("Creating sample incidents + schema change...")
        self._incidents(Incident, csv_ds)
        SchemaChangeEvent.objects.get_or_create(
            datasource=csv_ds,
            change_type="column_added",
            column_name="surcharge",
            defaults=dict(
                before_state=None,
                after_state={"type": "float64"},
                is_breaking=False,
            ),
        )

        self.stdout.write("Building lineage graph...")
        self._lineage(LineageNode, LineageEdge, csv_ds)

        pipeline_runs = PipelineRun.objects.count()
        incident_count = Incident.objects.count()
        self.stdout.write(self.style.SUCCESS(
            "\n\u2705 DataVault demo data loaded successfully!\n"
            "   Visit: http://localhost:3000\n"
            "   Login: admin / admin\n"
            f"   Datasets loaded: {DataSource.objects.count()}\n"
            f"   Pipeline runs: {pipeline_runs}\n"
            f"   Incidents created: {incident_count}\n"
            f"   CSV run summary: {summary_csv}\n"
            f"   Filesystem run summary: {summary_fs}\n"
        ))

    # ------------------------------------------------------------------ utils
    def _user(self, User, username, password, role):
        user = User.objects.filter(username=username).first()
        if user:
            return user
        is_admin = role == "admin"
        user = User(username=username, role=role, domain="demo",
                    is_staff=is_admin, is_superuser=is_admin)
        user.set_password(password)
        user.save()
        return user

    def _generate_csv(self):
        path = settings.LOCAL_DATA_DIR / "nyc_taxi_sample.csv"
        settings.LOCAL_DATA_DIR.mkdir(parents=True, exist_ok=True)
        if path.exists():
            return path

        rng = np.random.default_rng(42)
        n = 10000
        boroughs = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
        zones = ["Midtown", "Downtown", "Upper East", "Williamsburg", "Astoria",
                 "Harlem", "Flushing", "JFK", "LGA", "Financial District"]
        payment = ["Credit", "Cash", "Wallet", "Voided"]

        distance = np.round(rng.gamma(2.0, 1.6, n) + 0.3, 2)
        duration = np.round(distance * rng.uniform(2.5, 4.5, n) + rng.normal(3, 1, n), 1)
        duration = np.clip(duration, 1, None)
        fare = np.round(2.5 + distance * rng.uniform(2.3, 3.1, n), 2)
        tip = np.where(rng.random(n) > 0.35,
                       np.round(fare * rng.uniform(0.1, 0.3, n), 2), 0.0)
        total = np.round(fare + tip + rng.uniform(0.5, 1.5, n), 2)

        df = pd.DataFrame({
            "trip_id": [f"T{1000000 + i}" for i in range(n)],
            "pickup_borough": rng.choice(boroughs, n, p=[0.5, 0.2, 0.15, 0.1, 0.05]),
            "pickup_zone": rng.choice(zones, n),
            "pickup_hour": rng.integers(0, 24, n),
            "day_of_week": rng.choice(
                ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], n),
            "passenger_count": rng.choice([1, 2, 3, 4, 5, 6], n,
                                          p=[0.6, 0.2, 0.08, 0.07, 0.03, 0.02]),
            "trip_distance": distance,
            "trip_duration_minutes": duration,
            "fare_amount": fare,
            "tip_amount": tip,
            "total_amount": total,
            "payment_type": rng.choice(payment, n, p=[0.6, 0.3, 0.08, 0.02]),
        })

        # Inject realistic dirtiness so DQ rules have something to find.
        null_idx = rng.choice(n, size=int(n * 0.012), replace=False)
        df.loc[null_idx, "passenger_count"] = np.nan
        tip_null = rng.choice(n, size=int(n * 0.05), replace=False)
        df.loc[tip_null, "tip_amount"] = np.nan
        outlier_idx = rng.choice(n, size=20, replace=False)
        df.loc[outlier_idx, "fare_amount"] = rng.uniform(500, 900, len(outlier_idx))

        df.to_csv(path, index=False)
        return path

    def _rules(self, DQRule, datasource, creator):
        specs = [
            dict(name="Passenger count completeness", rule_type="null_rate",
                 column_name="passenger_count", severity="high", threshold=0.01),
            dict(name="Fare amount outliers", rule_type="outlier_rate",
                 column_name="fare_amount", severity="medium", threshold=0.001),
            dict(name="Trip ID uniqueness", rule_type="uniqueness",
                 column_name="trip_id", severity="critical", threshold=0.999),
            dict(name="Trip distance range", rule_type="range",
                 column_name="trip_distance", severity="medium", threshold=0.0,
                 sql_assertion="0,100"),
            dict(name="Data freshness (24h)", rule_type="freshness",
                 column_name=None, severity="low", threshold=24),
        ]
        for spec in specs:
            DQRule.objects.get_or_create(
                datasource=datasource, name=spec["name"],
                defaults={**spec, "created_by": creator},
            )

    def _incidents(self, Incident, datasource):
        from apps.ai.explainer import explain_incident

        if Incident.objects.filter(title__startswith="Distribution drift").exists():
            return
        inc1 = Incident.objects.create(
            datasource=datasource,
            title="Distribution drift on fare_amount",
            description=(
                "The fare_amount distribution shifted versus the prior run; a small "
                "cluster of very high fares appeared in the latest batch."
            ),
            severity=Incident.Severity.P2,
            status=Incident.Status.INVESTIGATING,
            sla_deadline=timezone.now() + timedelta(hours=12),
        )
        inc1.ai_explanation = explain_incident(inc1)
        inc1.save(update_fields=["ai_explanation"])

        Incident.objects.create(
            datasource=datasource,
            title="Elevated null rate on tip_amount",
            description="tip_amount null rate exceeded the configured threshold.",
            severity=Incident.Severity.P3,
            status=Incident.Status.OPEN,
            sla_deadline=timezone.now() + timedelta(hours=48),
        )

    def _lineage(self, LineageNode, LineageEdge, datasource):
        if LineageNode.objects.exists():
            return
        raw = LineageNode.objects.create(
            node_type="source", label="Raw CSV (NYC Taxi)",
            datasource=datasource, metadata={"format": "csv"})
        engine = LineageNode.objects.create(
            node_type="transform", label="DataVault Profiling Engine",
            metadata={"steps": ["profile", "rules", "drift", "schema"]})
        analytics = LineageNode.objects.create(
            node_type="transform", label="Analytics DB",
            metadata={"store": "sqlite/postgres"})
        bi = LineageNode.objects.create(
            node_type="output", label="BI Reports (Power BI / Tableau)",
            metadata={"tools": ["powerbi", "tableau"]})
        LineageEdge.objects.create(source_node=raw, target_node=engine,
                                   transformation_description="Ingest + profile")
        LineageEdge.objects.create(source_node=engine, target_node=analytics,
                                   transformation_description="Persist metrics")
        LineageEdge.objects.create(source_node=analytics, target_node=bi,
                                   transformation_description="Serve dashboards")
