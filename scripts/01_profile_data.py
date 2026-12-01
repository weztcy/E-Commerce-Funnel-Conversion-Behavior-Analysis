"""
Stage 2 & 3: Data Understanding and Profiling Script.
Profiles all raw CSV files in dataset/ and saves structured JSON summary for reporting.
"""
import json
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"
OUT_JSON = DATASET_DIR / "profiling_summary.json"


def profile_events() -> dict:
    df = pd.read_csv(
        DATASET_DIR / "events.csv",
        dtype={"visitorid": "int64", "event": "string", "itemid": "int64", "transactionid": "string"},
    )
    total_rows = len(df)
    exact_dups = int(df.duplicated().sum())
    nulls = {col: int(df[col].isna().sum()) for col in df.columns}
    event_counts = df["event"].value_counts(dropna=False).to_dict()
    event_counts = {str(k): int(v) for k, v in event_counts.items()}

    # Validity checks
    tx_nonnull_non_tx_event = int(((df["event"] != "transaction") & df["transactionid"].notna()).sum())
    tx_null_on_tx_event = int(((df["event"] == "transaction") & df["transactionid"].isna()).sum())
    neg_or_zero_ts = int((df["timestamp"] <= 0).sum())
    neg_visitor = int((df["visitorid"] < 0).sum())
    neg_item = int((df["itemid"] < 0).sum())

    ts_min = int(df["timestamp"].min())
    ts_max = int(df["timestamp"].max())
    dt_min = pd.to_datetime(ts_min, unit="ms", utc=True).isoformat()
    dt_max = pd.to_datetime(ts_max, unit="ms", utc=True).isoformat()

    # Check duplicate (timestamp, visitorid, event, itemid) excluding transactionid
    subset_dups = int(df.duplicated(subset=["timestamp", "visitorid", "event", "itemid"]).sum())

    # Visitor activity distribution
    vis_counts = df.groupby("visitorid").size()
    vis_desc = vis_counts.describe(percentiles=[0.25, 0.5, 0.75, 0.9, 0.95, 0.99]).to_dict()

    # Item activity distribution
    item_counts = df.groupby("itemid").size()
    item_desc = item_counts.describe(percentiles=[0.25, 0.5, 0.75, 0.9, 0.95, 0.99]).to_dict()

    return {
        "file": "events.csv",
        "rows": total_rows,
        "columns": list(df.columns),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "exact_duplicates": exact_dups,
        "subset_duplicates_no_txid": subset_dups,
        "null_counts": nulls,
        "event_counts": event_counts,
        "unique_visitors": int(df["visitorid"].nunique()),
        "unique_items": int(df["itemid"].nunique()),
        "unique_transactions": int(df["transactionid"].dropna().nunique()),
        "txid_nonnull_on_non_tx": tx_nonnull_non_tx_event,
        "txid_null_on_tx": tx_null_on_tx_event,
        "invalid_timestamp_le_0": neg_or_zero_ts,
        "negative_visitorid": neg_visitor,
        "negative_itemid": neg_item,
        "timestamp_min_ms": ts_min,
        "timestamp_max_ms": ts_max,
        "datetime_min_utc": dt_min,
        "datetime_max_utc": dt_max,
        "visitor_events_stats": {k: float(v) for k, v in vis_desc.items()},
        "item_events_stats": {k: float(v) for k, v in item_desc.items()},
        "raw_event_item_set_sample_count": int(df["itemid"].nunique()),
    }


def profile_category_tree() -> dict:
    df = pd.read_csv(DATASET_DIR / "category_tree.csv")
    total_rows = len(df)
    nulls = {col: int(df[col].isna().sum()) for col in df.columns}
    dups = int(df.duplicated().sum())
    dup_catid = int(df["categoryid"].duplicated().sum())
    root_cats = int(df["parentid"].isna().sum())
    parent_ids = set(df["parentid"].dropna().astype(int).tolist())
    cat_ids = set(df["categoryid"].astype(int).tolist())
    orphan_parents = len(parent_ids - cat_ids)
    self_loops = int((df["categoryid"] == df["parentid"]).sum())

    # Compute hierarchy depth
    parent_map = dict(zip(df["categoryid"], df["parentid"]))
    depths = {}
    for cid in parent_map:
        d = 0
        curr = cid
        seen = set()
        while pd.notna(parent_map.get(curr)) and curr not in seen:
            seen.add(curr)
            curr = int(parent_map[curr])
            d += 1
        depths[cid] = d
    depth_counts = pd.Series(list(depths.values())).value_counts().sort_index().to_dict()

    return {
        "file": "category_tree.csv",
        "rows": total_rows,
        "columns": list(df.columns),
        "dtypes": {c: str(df[c].dtype) for c in df.columns},
        "null_counts": nulls,
        "exact_duplicates": dups,
        "duplicate_categoryid": dup_catid,
        "root_categories_count": root_cats,
        "unique_categories": len(cat_ids),
        "orphan_parent_ids_not_in_categoryid": orphan_parents,
        "self_loops": self_loops,
        "depth_distribution": {int(k): int(v) for k, v in depth_counts.items()},
    }


def profile_item_properties() -> dict:
    parts = ["item_properties_part1.csv", "item_properties_part2.csv"]
    total_rows = 0
    nulls_total = {"timestamp": 0, "itemid": 0, "property": 0, "value": 0}
    prop_counts = {}
    unique_items = set()
    categoryid_rows = 0
    available_rows = 0
    ts_min, ts_max = None, None
    exact_dups_per_file = {}
    cat_items = set()
    cat_values = set()

    for fname in parts:
        fpath = DATASET_DIR / fname
        file_rows = 0
        file_dups_check = []
        for chunk in pd.read_csv(
            fpath,
            chunksize=1_000_000,
            dtype={"timestamp": "int64", "itemid": "int64", "property": "string", "value": "string"},
        ):
            file_rows += len(chunk)
            total_rows += len(chunk)
            for c in chunk.columns:
                nulls_total[c] += int(chunk[c].isna().sum())
            cmin = int(chunk["timestamp"].min())
            cmax = int(chunk["timestamp"].max())
            ts_min = cmin if ts_min is None else min(ts_min, cmin)
            ts_max = cmax if ts_max is None else max(ts_max, cmax)

            unique_items.update(chunk["itemid"].unique().tolist())

            vc = chunk["property"].value_counts()
            for k, v in vc.items():
                prop_counts[str(k)] = prop_counts.get(str(k), 0) + int(v)

            cat_mask = chunk["property"] == "categoryid"
            if cat_mask.any():
                sub_cat = chunk.loc[cat_mask]
                categoryid_rows += len(sub_cat)
                cat_items.update(sub_cat["itemid"].unique().tolist())
                cat_values.update(sub_cat["value"].dropna().unique().tolist())

            avail_mask = chunk["property"] == "available"
            if avail_mask.any():
                available_rows += int(avail_mask.sum())

        exact_dups_per_file[fname] = file_rows

    top_props = sorted(prop_counts.items(), key=lambda x: x[1], reverse=True)[:15]

    return {
        "files": parts,
        "rows_per_file": exact_dups_per_file,
        "total_rows": total_rows,
        "columns": ["timestamp", "itemid", "property", "value"],
        "null_counts": nulls_total,
        "unique_items": len(unique_items),
        "unique_properties": len(prop_counts),
        "top_15_properties": [{"property": k, "count": v} for k, v in top_props],
        "categoryid_rows": categoryid_rows,
        "items_with_categoryid": len(cat_items),
        "unique_categoryid_values_in_props": len(cat_values),
        "available_rows": available_rows,
        "timestamp_min_ms": ts_min,
        "timestamp_max_ms": ts_max,
        "datetime_min_utc": pd.to_datetime(ts_min, unit="ms", utc=True).isoformat() if ts_min else None,
        "datetime_max_utc": pd.to_datetime(ts_max, unit="ms", utc=True).isoformat() if ts_max else None,
    }


def main():
    print("Profiling events.csv...")
    ev = profile_events()
    print("Profiling category_tree.csv...")
    cat = profile_category_tree()
    print("Profiling item_properties_part1/2.csv...")
    ip = profile_item_properties()

    # Cross-file referential checks
    ev_df = pd.read_csv(DATASET_DIR / "events.csv", usecols=["itemid"], dtype={"itemid": "int64"})
    ev_items = set(ev_df["itemid"].unique().tolist())
    # Re-read categoryid items and available items quickly
    cat_items = set()
    all_ip_items = set()
    cat_vals = set()
    for fname in ["item_properties_part1.csv", "item_properties_part2.csv"]:
        for chunk in pd.read_csv(
            DATASET_DIR / fname,
            chunksize=1_000_000,
            usecols=["itemid", "property", "value"],
            dtype={"itemid": "int64", "property": "string", "value": "string"},
        ):
            all_ip_items.update(chunk["itemid"].unique().tolist())
            cm = chunk["property"] == "categoryid"
            if cm.any():
                cat_items.update(chunk.loc[cm, "itemid"].unique().tolist())
                cat_vals.update(chunk.loc[cm, "value"].dropna().unique().tolist())

    cat_tree_df = pd.read_csv(DATASET_DIR / "category_tree.csv")
    tree_cats = set(cat_tree_df["categoryid"].astype(str).tolist())
    unmapped_cat_vals = len(cat_vals - tree_cats)

    cross = {
        "event_items_total": len(ev_items),
        "event_items_in_item_properties": len(ev_items & all_ip_items),
        "event_items_missing_from_item_properties": len(ev_items - all_ip_items),
        "event_items_with_categoryid": len(ev_items & cat_items),
        "event_items_without_categoryid": len(ev_items - cat_items),
        "category_values_in_props_not_in_category_tree": unmapped_cat_vals,
    }

    summary = {
        "events": ev,
        "category_tree": cat,
        "item_properties": ip,
        "cross_file_integrity": cross,
    }
    OUT_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Saved profiling summary to", OUT_JSON)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
