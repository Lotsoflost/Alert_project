from __future__ import annotations

import pandas as pd

# Expected dataset columns (from the statement)
EXPECTED_COLUMNS = [
    "error_code",
    "error_message",
    "severity",
    "log_location",
    "mode",
    "model",
    "graphics",
    "session_id",
    "sdkv",
    "test_mode",
    "flow_id",
    "flow_type",
    "sdk_date",
    "publisher_id",
    "game_id",
    "bundle_id",
    "appv",
    "language",
    "os",
    "adv_id",
    "gdpr",
    "ccpa",
    "country_code",
    "date",
]


def normalize_chunk(raw: pd.DataFrame) -> pd.DataFrame:
    """
    Supports two cases:
    1) Raw chunk already has the correct named columns.
    2) Raw chunk has numeric columns 0..23 (common when header=None).
    """

    df = raw.copy()

    # Case when columns are integers 0..23
    if list(df.columns) == list(range(len(EXPECTED_COLUMNS))):
        df.columns = EXPECTED_COLUMNS

    # If still unknown, attempt best-effort mapping by column count
    if set(EXPECTED_COLUMNS).issubset(set(df.columns)) is False:
        if df.shape[1] == len(EXPECTED_COLUMNS):
            df.columns = EXPECTED_COLUMNS
        else:
            # Not enough columns → can't parse reliably
            return pd.DataFrame()

    # Normalize required columns
    df["severity"] = df["severity"].astype("string")

    # date is promised to be stable format; in sample it is unix seconds float.
    # Convert to integer seconds (epoch)
    df["date"] = pd.to_numeric(df["date"], errors="coerce")
    df = df.dropna(subset=["date", "severity"])

    df["event_sec"] = df["date"].astype("int64")
    df["event_minute"] = (df["event_sec"] // 60).astype("int64")

    # Ensure bundle_id exists as string (some rules depend on it)
    df["bundle_id"] = df["bundle_id"].astype("string")

    return df
