import asyncio
import logging
from datetime import datetime, timezone
from app.core.registry import source_registry
from app.services.providers.arlington_gis import arlington_gis_adapter

logger = logging.getLogger(__name__)

class IngestionScheduler:
    """
    Background worker loop for continuous data synchronization.
    Polls Arlington GIS and updates health registry.
    """
    def __init__(self):
        self._running = False
        self._task: asyncio.Task | None = None

    def start(self):
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._sync_loop())
            logger.info("IngestionScheduler background worker started.")

    def stop(self):
        self._running = False
        if self._task:
            self._task.cancel()
            logger.info("IngestionScheduler background worker stopped.")

    async def _sync_loop(self):
        while self._running:
            try:
                # 1. Sync Arlington GIS signals
                features = await arlington_gis_adapter.fetch_live_transportation_features()
                logger.info(f"[SyncWorker] Arlington GIS synchronized {len(features)} live features.")

                # Wait before next sync cycle (e.g. 5 minutes in background)
                await asyncio.sleep(300)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"[SyncWorker] Ingestion cycle error: {e}")
                await asyncio.sleep(30)

ingestion_scheduler = IngestionScheduler()
