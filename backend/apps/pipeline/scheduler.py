"""APScheduler integration.

A BackgroundScheduler starts automatically inside Django's AppConfig.ready()
(guarded so it only runs in the main runserver process, never during migrate
or tests). It runs a daily job at 06:00 that executes the pipeline for every
active DataSource. Jobs are persisted to a dedicated SQLite job store when
SQLAlchemy is available, falling back to an in-memory store otherwise.
"""
from __future__ import annotations

import logging

from django.conf import settings

logger = logging.getLogger(__name__)

_scheduler = None


def _build_jobstores():
    try:
        from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
        url = f"sqlite:///{settings.BASE_DIR / 'scheduler_jobs.sqlite3'}"
        return {"default": SQLAlchemyJobStore(url=url)}
    except Exception:  # noqa: BLE001 - SQLAlchemy optional; use memory store
        return None


def run_all_active_datasources():
    """Job target: run the pipeline for every active datasource."""
    from apps.catalog.models import DataSource
    from apps.pipeline.runner import run_pipeline

    for ds in DataSource.objects.filter(is_active=True):
        try:
            run_pipeline(ds.id, triggered_by="scheduler")
        except Exception:  # noqa: BLE001
            logger.exception("Scheduled pipeline failed for datasource %s", ds.id)


def start_scheduler():
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.cron import CronTrigger

    jobstores = _build_jobstores()
    _scheduler = (
        BackgroundScheduler(jobstores=jobstores, timezone=str(settings.TIME_ZONE))
        if jobstores
        else BackgroundScheduler(timezone=str(settings.TIME_ZONE))
    )
    _scheduler.add_job(
        run_all_active_datasources,
        trigger=CronTrigger(hour=6, minute=0),
        id="daily_pipeline",
        name="Daily DataVault pipeline (06:00)",
        replace_existing=True,
        misfire_grace_time=3600,
    )
    _scheduler.start()
    logger.info("APScheduler started — daily pipeline at 06:00.")
    return _scheduler


def get_status() -> dict:
    if _scheduler is None or not _scheduler.running:
        return {"running": False, "next_run": None, "jobs": []}
    jobs = []
    next_run = None
    for job in _scheduler.get_jobs():
        nr = job.next_run_time.isoformat() if job.next_run_time else None
        jobs.append({"id": job.id, "name": job.name, "next_run": nr})
        if job.next_run_time and (next_run is None or job.next_run_time.isoformat() < next_run):
            next_run = nr
    return {"running": True, "next_run": next_run, "jobs": jobs}
