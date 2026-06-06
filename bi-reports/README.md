# DataVault — Power BI Executive Dashboard

This folder documents the **Power BI Desktop** companion report for DataVault. The
report turns the platform's operational tables (profiling runs, rule results,
incidents, drift) into an executive‑level data‑quality scorecard.

> There is no `.pbix` binary committed here on purpose — `.pbix` files are large,
> opaque, and version‑control hostile. Instead this README is a precise build
> recipe: follow it once in Power BI Desktop (free) and you will reproduce the
> exact report, measures included.

---

## 1. Connect to the data

DataVault stores everything in its application database. Pick whichever matches
how you ran the backend:

| Backend mode | Power BI connector | Notes |
|---|---|---|
| **PostgreSQL** (`DATABASE_URL` set) | *Get Data → PostgreSQL database* | Recommended. DirectQuery or Import both work. |
| **SQLite** (default `db.sqlite3`) | *Get Data → ODBC* with a SQLite ODBC driver | Or export to CSV (below). |
| **No DB access** | *Get Data → Text/CSV* | Use the export command below. |

### Optional: one‑shot CSV export

If you prefer flat files, run this from `backend/` to dump the four model tables
into `bi-reports/exports/`:

```bash
python manage.py shell -c "
import csv, os
from apps.profiling.models import ProfilingRun
from apps.rules.models import RuleResult
from apps.incidents.models import Incident
from apps.drift.models import DriftResult
os.makedirs('../bi-reports/exports', exist_ok=True)
def dump(qs, fields, name):
    with open(f'../bi-reports/exports/{name}.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(fields)
        for o in qs: w.writerow([getattr(o,x) for x in fields])
dump(ProfilingRun.objects.all(), ['id','datasource_id','run_at','row_count','column_count','overall_dq_score','status'], 'profiling_runs')
dump(RuleResult.objects.all(), ['id','rule_id','severity','passed','actual_value','threshold_value','evaluated_at'], 'rule_results')
dump(Incident.objects.all(), ['id','datasource_id','severity','status','created_at','resolved_at','sla_deadline'], 'incidents')
dump(DriftResult.objects.all(), ['id','datasource_id','column_name','psi_score','ks_pvalue','drift_status','run_at'], 'drift_results')
print('exported to bi-reports/exports/')
"
```

---

## 2. Data model (star‑ish schema)

Load these tables and create relationships on `datasource_id`:

```
                 ┌────────────────────┐
                 │   DimDataSource    │  (id, name, connector_type, sensitivity)
                 └─────────┬──────────┘
       datasource_id (1) ──┼── (*) datasource_id
        ┌─────────────┬────┴───────┬──────────────┐
┌───────▼──────┐ ┌────▼──────┐ ┌───▼────────┐ ┌───▼────────┐
│ProfilingRuns │ │RuleResults│ │ Incidents  │ │DriftResults│
└──────────────┘ └───────────┘ └────────────┘ └────────────┘
```

Add a standard **DimDate** calendar table and relate it to every fact's date
column (`run_at`, `evaluated_at`, `created_at`). In DAX:

```DAX
DimDate =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2027, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Month", FORMAT ( [Date], "MMM" ),
    "MonthNo", MONTH ( [Date] ),
    "WeekStart", [Date] - WEEKDAY ( [Date], 2 ) + 1
)
```

---

## 3. The seven core measures (DAX)

Create these in a dedicated `_Measures` table.

```DAX
-- 1. Overall DQ Score — latest score averaged across all datasets
Overall DQ Score =
VAR LatestPerSource =
    SUMMARIZE (
        ProfilingRuns,
        ProfilingRuns[datasource_id],
        "LastScore",
            CALCULATE (
                LASTNONBLANKVALUE ( ProfilingRuns[run_at], MAX ( ProfilingRuns[overall_dq_score] ) )
            )
    )
RETURN
    AVERAGEX ( LatestPerSource, [LastScore] )
```

```DAX
-- 2. Rolling 7-Day DQ — mean score over the trailing week
Rolling 7-Day DQ =
CALCULATE (
    AVERAGE ( ProfilingRuns[overall_dq_score] ),
    DATESINPERIOD ( DimDate[Date], MAX ( DimDate[Date] ), -7, DAY )
)
```

```DAX
-- 3. SLA Breach Rate — share of incidents that blew their deadline
SLA Breach Rate =
VAR Total = COUNTROWS ( Incidents )
VAR Breached =
    CALCULATE (
        COUNTROWS ( Incidents ),
        FILTER (
            Incidents,
            NOT ISBLANK ( Incidents[sla_deadline] )
                && (
                    ( ISBLANK ( Incidents[resolved_at] ) && Incidents[sla_deadline] < NOW () )
                    || ( NOT ISBLANK ( Incidents[resolved_at] ) && Incidents[resolved_at] > Incidents[sla_deadline] )
                )
        )
    )
RETURN
    DIVIDE ( Breached, Total )
```

```DAX
-- 4. Rules Pass Rate
Rules Pass Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( RuleResults ), RuleResults[passed] = TRUE () ),
    COUNTROWS ( RuleResults )
)
```

```DAX
-- 5. Drift Severity Index — weighted blend of drift statuses (0 = calm, 1 = on fire)
Drift Severity Index =
VAR Weighted =
    SUMX (
        DriftResults,
        SWITCH (
            DriftResults[drift_status],
            "critical", 3,
            "significant", 2,
            "warning", 1,
            0
        )
    )
RETURN
    DIVIDE ( Weighted, COUNTROWS ( DriftResults ) * 3 )
```

```DAX
-- 6. Incident Resolution Rate
Incident Resolution Rate =
DIVIDE (
    CALCULATE ( COUNTROWS ( Incidents ), Incidents[status] IN { "resolved", "ignored" } ),
    COUNTROWS ( Incidents )
)
```

```DAX
-- 7. Manual vs Scheduled Runs — % of pipeline activity that was automated
Manual vs Scheduled Runs =
DIVIDE (
    CALCULATE ( COUNTROWS ( ProfilingRuns ), ProfilingRuns[status] = "completed" ),
    COUNTROWS ( ProfilingRuns )
)
```

> Note on measure 7: if you also export `PipelineRun.triggered_by`, replace the
> body with a split on `"scheduler"` vs `"manual"`. The version above is the
> resilient fallback when only `ProfilingRuns` is loaded.

Helpful supporting measures:

```DAX
Open Incidents = CALCULATE ( COUNTROWS ( Incidents ), Incidents[status] = "open" )
P1 Incidents   = CALCULATE ( COUNTROWS ( Incidents ), Incidents[severity] = "p1" )
Avg Resolution Hours =
AVERAGEX (
    FILTER ( Incidents, NOT ISBLANK ( Incidents[resolved_at] ) ),
    DATEDIFF ( Incidents[created_at], Incidents[resolved_at], HOUR )
)
```

---

## 4. Report pages (5)

1. **Executive Scorecard** — four KPI cards (`Overall DQ Score`, `Rules Pass Rate`,
   `SLA Breach Rate`, `Open Incidents`), a gauge bound to `Overall DQ Score`
   (target 85), and a line chart of `Rolling 7-Day DQ` over `DimDate[Date]`.
2. **Quality Trends** — `overall_dq_score` line per dataset, small‑multiples by
   `DimDataSource[name]`, with a `Rules Pass Rate` area chart underneath.
3. **Incident Operations** — incidents by `severity` (stacked column over time),
   `SLA Breach Rate` KPI, `Avg Resolution Hours` card, and a table of open P1/P2s.
4. **Drift & Forecast** — `Drift Severity Index` gauge, a matrix of
   `psi_score` by column × dataset with conditional formatting (green→red), and a
   bar of columns ranked by drift.
5. **Governance** — `Manual vs Scheduled Runs` donut, dataset inventory table
   (sensitivity, connector type, latest score), and a sensitivity breakdown.

### Theme

Match the app's console aesthetic: background `#0a0e14`, cards `#11161f`,
accent `#c6f24e`, severity palette `#ff5b5b / #ff9f43 / #ffd34e / #5b9bff`. Save
it as a Power BI theme JSON for one‑click reuse.

---

## 5. Refresh

- **Import mode:** schedule refresh in the Power BI Service, or refresh manually
  after each pipeline run.
- **DirectQuery (PostgreSQL):** the report reflects the warehouse live — pair it
  with DataVault's APScheduler daily run for a hands‑off dashboard.
