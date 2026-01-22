from __future__ import annotations

import os
import time
from pathlib import Path

import pandas as pd


def env_int(name: str, default: int) -> int:
    v = os.getenv(name)
    return int(v) if v else default


def env_float(name: str, default: float) -> float:
    v = os.getenv(name)
    return float(v) if v else default


def main() -> None:
    source_csv = os.getenv("SOURCE_CSV", "/data/source/logs.csv")
    out_dir = Path(os.getenv("OUT_DIR", "/data/incoming"))
    batch_rows = env_int("BATCH_ROWS", 200_000)
    sleep_sec = env_float("SLEEP_SEC", 1.0)

    out_dir.mkdir(parents=True, exist_ok=True)

    # We read without header because sample has 0..23 columns, and multiline messages exist.
    reader = pd.read_csv(
        source_csv,
        header=None,
        on_bad_lines="skip",
        low_memory=False,
        chunksize=batch_rows,
    )

    i = 0
    for chunk in reader:
        i += 1
        tmp_path = out_dir / f"batch_{i:06d}.tmp"
        final_path = out_dir / f"batch_{i:06d}.csv"

        chunk.to_csv(tmp_path, index=False, header=False)
        os.rename(tmp_path, final_path)  # atomic publish

        print(f"[generator] wrote {final_path} rows={len(chunk)}")
        time.sleep(sleep_sec)


if __name__ == "__main__":
    main()
