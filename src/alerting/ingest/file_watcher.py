from __future__ import annotations

import os
import shutil
import time
from pathlib import Path
from typing import Iterator


class FileWatcher:
    """
    Polls a directory for incoming *.csv files.
    Uses atomic rename to "lock" the file before processing.
    """

    def __init__(
        self,
        incoming_dir: str,
        processed_dir: str,
        failed_dir: str,
        poll_interval_sec: float = 1.0,
    ) -> None:
        self.incoming_dir = Path(incoming_dir)
        self.processed_dir = Path(processed_dir)
        self.failed_dir = Path(failed_dir)
        self.poll_interval_sec = poll_interval_sec

        self.incoming_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.failed_dir.mkdir(parents=True, exist_ok=True)

    def iter_ready_files(self) -> Iterator[str]:
        # Only process .csv files (generator writes .tmp then renames to .csv)
        candidates = sorted(self.incoming_dir.glob("*.csv"))
        for path in candidates:
            locked = self._try_lock(path)
            if locked is not None:
                yield str(locked)

    def _try_lock(self, path: Path) -> Path | None:
        """
        Atomic rename to indicate processing.
        If rename fails, someone else took it (or OS error).
        """
        locked = path.with_suffix(".processing")
        try:
            os.rename(path, locked)
            return locked
        except OSError:
            return None

    def mark_processed(self, processing_path: str) -> None:
        p = Path(processing_path)
        out = self.processed_dir / p.name.replace(".processing", ".csv")
        shutil.move(str(p), str(out))

    def mark_failed(self, processing_path: str) -> None:
        p = Path(processing_path)
        out = self.failed_dir / p.name.replace(".processing", ".csv")
        shutil.move(str(p), str(out))
        time.sleep(self.poll_interval_sec)
