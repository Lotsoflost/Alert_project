from __future__ import annotations

import logging
import os
import time

from alerting.config import Settings
from alerting.engine import build_engine
from alerting.ingest.file_watcher import FileWatcher

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
logger = logging.getLogger("alerting.main")


def main() -> None:
    settings = Settings.from_env()
    logger.info("Starting processor. Watching: %s", settings.incoming_dir)

    engine = build_engine(settings)
    watcher = FileWatcher(
        incoming_dir=settings.incoming_dir,
        processed_dir=settings.processed_dir,
        failed_dir=settings.failed_dir,
        poll_interval_sec=settings.poll_interval_sec,
    )

    while True:
        any_files = False
        for filepath in watcher.iter_ready_files():
            any_files = True
            try:
                engine.process_file(filepath, chunksize=settings.chunksize)
                watcher.mark_processed(filepath)
            except Exception:
                logger.exception("Failed processing file: %s", filepath)
                watcher.mark_failed(filepath)

        if not any_files:
            time.sleep(settings.poll_interval_sec)


if __name__ == "__main__":
    main()
