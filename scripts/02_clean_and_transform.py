"""
Stage 4 & 5: Data Cleaning and Data Transformation.
Reads raw CSVs from dataset/, preserves raw files intact, produces cleaned and
transformed Parquet outputs and a complete audit JSON in dataset/.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"
SUMMARY_JSON = DATASET_DIR / "cleaning_transform_summary.json"
SESSION_TIMEOUT_MS = 30 * 60 * 1000  # 30 minutes


def build_category_hierarchy() -> pd.DataFrame:
    cat = pd.read_csv(DATASET_DIR / "category_tree.csv")
    cat["categoryid"] = cat["categoryid"].astype("int64")
    cat["parentid_int"] = cat["parentid"].astype("Int64")

    parent_map = dict(zip(cat["categoryid"], cat["parentid"]))
    roots = {}
    depths = {}
    for cid in cat["categoryid"]:
        curr = int(cid)
        d = 0
        seen = set()
        while pd.notna(parent_map.get(curr)) and curr not in seen:
            seen.add(curr)
            curr = int(parent_map[curr])
            d += 1
        roots[int(cid)] = curr
        depths[int(cid)] = d

    cat["root_category_id"] = cat["categoryid"].map(roots).astype("int64")
    cat["category_depth"] = cat["categoryid"].map(depths).astype("int32")
    cat["is_root"] = cat["parentid"].isna()
    return cat[["categoryid", "parentid_int", "root_category_id", "category_depth", "is_root"]].rename(
        columns={"parentid_int": "parentid"}
    )


def extract_item_snapshots() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    cat_chunks = []
    avail_chunks = []
    parts = ["item_properties_part1.csv", "item_properties_part2.csv"]
    raw_cat_rows = 0
    raw_avail_rows = 0

    for fname in parts:
        for chunk in pd.read_csv(
            DATASET_DIR / fname,
            chunksize=1_000_000,
            dtype={"timestamp": "int64", "itemid": "int64", "property": "string", "value": "string"},
        ):
            cm = chunk["property"] == "categoryid"
            if cm.any():
                sub = chunk.loc[cm, ["timestamp", "itemid", "value"]].copy()
                raw_cat_rows += len(sub)
                cat_chunks.append(sub)
            am = chunk["property"] == "available"
            if am.any():
                sub = chunk.loc[am, ["timestamp", "itemid", "value"]].copy()
                raw_avail_rows += len(sub)
                avail_chunks.append(sub)

    cat_df = pd.concat(cat_chunks, ignore_index=True)
    cat_df["categoryid"] = pd.to_numeric(cat_df["value"], errors="coerce").astype("Int64")
    cat_df = cat_df.drop(columns=["value"]).dropna(subset=["categoryid"])
    cat_dups = int(cat_df.duplicated(subset=["timestamp", "itemid", "categoryid"]).sum())
    cat_df = cat_df.drop_duplicates(subset=["timestamp", "itemid", "categoryid"]).sort_values(
        ["itemid", "timestamp"]
    ).reset_index(drop=True)

    avail_df = pd.concat(avail_chunks, ignore_index=True)
    avail_df["available"] = pd.to_numeric(avail_df["value"], errors="coerce").astype("Int8")
    avail_df = avail_df.drop(columns=["value"]).dropna(subset=["available"])
    avail_dups = int(avail_df.duplicated(subset=["timestamp", "itemid", "available"]).sum())
    avail_df = avail_df.drop_duplicates(subset=["timestamp", "itemid", "available"]).sort_values(
        ["itemid", "timestamp"]
    ).reset_index(drop=True)

    stats = {
        "raw_categoryid_rows": raw_cat_rows,
        "cleaned_categoryid_rows": len(cat_df),
        "categoryid_duplicates_removed": cat_dups,
        "items_with_category_snapshot": int(cat_df["itemid"].nunique()),
        "raw_available_rows": raw_avail_rows,
        "cleaned_available_rows": len(avail_df),
        "available_duplicates_removed": avail_dups,
        "items_with_available_snapshot": int(avail_df["itemid"].nunique()),
    }
    return cat_df, avail_df, stats


def clean_events() -> tuple[pd.DataFrame, dict]:
    raw_df = pd.read_csv(
        DATASET_DIR / "events.csv",
        dtype={"timestamp": "int64", "visitorid": "int64", "event": "string", "itemid": "int64", "transactionid": "string"},
    )
    raw_rows = len(raw_df)
    raw_event_counts = {str(k): int(v) for k, v in raw_df["event"].value_counts().items()}

    exact_dups_mask = raw_df.duplicated(keep="first")
    dups_by_event = {str(k): int(v) for k, v in raw_df.loc[exact_dups_mask, "event"].value_counts().items()}

    df = raw_df.drop_duplicates(keep="first").copy()
    df["transactionid"] = pd.to_numeric(df["transactionid"], errors="coerce").astype("Int64")

    # Sort deterministically by visitorid, timestamp, event order
    event_order = {"view": 0, "addtocart": 1, "transaction": 2}
    df["_ev_ord"] = df["event"].map(event_order).fillna(9).astype("int8")
    df = df.sort_values(["visitorid", "timestamp", "_ev_ord", "itemid"]).drop(columns=["_ev_ord"]).reset_index(drop=True)

    # Time features (UTC)
    dt = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df["event_dt_utc"] = dt
    df["event_date"] = dt.dt.strftime("%Y-%m-%d")
    df["event_hour"] = dt.dt.hour.astype("int8")
    df["event_dow"] = dt.dt.dayofweek.astype("int8")  # 0=Monday .. 6=Sunday
    df["is_weekend"] = (df["event_dow"] >= 5)

    # Heavy visitor / outlier flag (IQR Q3 + 1.5*IQR = 2 + 1.5*1 = 3.5; P99 = 13; extreme >= 100)
    vis_counts = df.groupby("visitorid")["event"].transform("count")
    df["visitor_total_events"] = vis_counts.astype("int32")
    df["is_p99_outlier_visitor"] = df["visitor_total_events"] > 13
    df["is_extreme_visitor_ge100"] = df["visitor_total_events"] >= 100

    cleaned_rows = len(df)
    cleaned_event_counts = {str(k): int(v) for k, v in df["event"].value_counts().items()}

    stats = {
        "raw_rows": raw_rows,
        "cleaned_rows": cleaned_rows,
        "exact_duplicates_removed": raw_rows - cleaned_rows,
        "duplicates_removed_by_event": dups_by_event,
        "raw_event_counts": raw_event_counts,
        "cleaned_event_counts": cleaned_event_counts,
        "unique_visitors": int(df["visitorid"].nunique()),
        "unique_items": int(df["itemid"].nunique()),
        "unique_transactions": int(df["transactionid"].dropna().nunique()),
        "p99_outlier_visitors_count": int(df.loc[df["is_p99_outlier_visitor"], "visitorid"].nunique()),
        "extreme_visitors_ge100_count": int(df.loc[df["is_extreme_visitor_ge100"], "visitorid"].nunique()),
        "extreme_visitors_ge100_events": int(df["is_extreme_visitor_ge100"].sum()),
    }
    return df, stats


def assign_sessions_and_enrich(
    df: pd.DataFrame,
    cat_tree: pd.DataFrame,
    item_cat: pd.DataFrame,
    item_avail: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    # Sessionize with 30-minute inactivity threshold per visitorid
    prev_vis = df["visitorid"].shift(1)
    prev_ts = df["timestamp"].shift(1)
    new_session = (df["visitorid"] != prev_vis) | ((df["timestamp"] - prev_ts) > SESSION_TIMEOUT_MS)
    df["session_seq"] = new_session.cumsum().astype("int64")

    # Map itemid -> latest categoryid & latest/mode availability (plus point-in-time availability via asof)
    # Use merge_asof on timestamp per itemid for accurate point-in-time category & availability,
    # and backfill earliest known snapshot for events occurring slightly before 2015-05-10 snapshot start.
    df["_orig_idx"] = np.arange(len(df), dtype="int64")
    df_sorted_ts = df.sort_values("timestamp").reset_index(drop=True)

    # Category asof (backward, then fallback to earliest item category)
    item_cat_sorted = item_cat.sort_values("timestamp").reset_index(drop=True)
    merged_cat = pd.merge_asof(
        df_sorted_ts[["_orig_idx", "timestamp", "itemid"]],
        item_cat_sorted,
        on="timestamp",
        by="itemid",
        direction="backward",
    )
    first_cat = item_cat_sorted.drop_duplicates("itemid", keep="first").set_index("itemid")["categoryid"]
    merged_cat["categoryid"] = merged_cat["categoryid"].fillna(merged_cat["itemid"].map(first_cat))

    # Availability asof (backward, then fallback to earliest item availability)
    item_avail_sorted = item_avail.sort_values("timestamp").reset_index(drop=True)
    merged_avail = pd.merge_asof(
        df_sorted_ts[["_orig_idx", "timestamp", "itemid"]],
        item_avail_sorted,
        on="timestamp",
        by="itemid",
        direction="backward",
    )
    first_avail = item_avail_sorted.drop_duplicates("itemid", keep="first").set_index("itemid")["available"]
    merged_avail["available"] = merged_avail["available"].fillna(merged_avail["itemid"].map(first_avail))

    # Restore original sort order
    cat_series = merged_cat.sort_values("_orig_idx")["categoryid"].to_numpy()
    avail_series = merged_avail.sort_values("_orig_idx")["available"].to_numpy()
    df["categoryid"] = pd.Series(cat_series, dtype="Int64")
    df["available"] = pd.Series(avail_series, dtype="Int8")
    df = df.drop(columns=["_orig_idx"])

    # Join root_category_id & category_depth from category_tree
    cat_lookup = cat_tree.set_index("categoryid")[["parentid", "root_category_id", "category_depth"]]
    df["root_category_id"] = df["categoryid"].map(cat_lookup["root_category_id"]).astype("Int64")
    df["category_depth"] = df["categoryid"].map(cat_lookup["category_depth"]).astype("Int32")

    # Session-level aggregation
    df["is_view"] = (df["event"] == "view").astype("int8")
    df["is_addtocart"] = (df["event"] == "addtocart").astype("int8")
    df["is_tx"] = (df["event"] == "transaction").astype("int8")

    sess = (
        df.groupby("session_seq", as_index=False)
        .agg(
            visitorid=("visitorid", "first"),
            start_ts=("timestamp", "min"),
            end_ts=("timestamp", "max"),
            session_date=("event_date", "first"),
            start_hour=("event_hour", "first"),
            start_dow=("event_dow", "first"),
            is_weekend=("is_weekend", "first"),
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_items=("itemid", "nunique"),
            unique_tx=("transactionid", "nunique"),
            is_extreme_visitor_ge100=("is_extreme_visitor_ge100", "first"),
        )
    )
    sess["duration_sec"] = (sess["end_ts"] - sess["start_ts"]) / 1000.0
    sess["has_view"] = sess["views"] > 0
    sess["has_addtocart"] = sess["addtocarts"] > 0
    sess["has_tx"] = sess["transactions"] > 0
    sess["funnel_stage_reached"] = np.where(
        sess["has_tx"],
        "Transaction",
        np.where(sess["has_addtocart"], "Add-to-Cart Only", "View Only"),
    )
    sess["is_single_event_bounce"] = sess["total_events"] == 1

    enrich_stats = {
        "total_sessions": int(len(sess)),
        "sessions_with_view": int(sess["has_view"].sum()),
        "sessions_with_addtocart": int(sess["has_addtocart"].sum()),
        "sessions_with_transaction": int(sess["has_tx"].sum()),
        "single_event_bounce_sessions": int(sess["is_single_event_bounce"].sum()),
        "events_with_categoryid": int(df["categoryid"].notna().sum()),
        "events_without_categoryid": int(df["categoryid"].isna().sum()),
        "events_with_root_category": int(df["root_category_id"].notna().sum()),
        "events_with_availability": int(df["available"].notna().sum()),
        "events_available_1": int((df["available"] == 1).sum()),
        "events_available_0": int((df["available"] == 0).sum()),
    }
    return df, sess, enrich_stats


def build_derived_tables(df: pd.DataFrame, sess: pd.DataFrame, cat_tree: pd.DataFrame):
    # 1. Visitor funnel summary
    vis = (
        df.groupby("visitorid", as_index=False)
        .agg(
            first_ts=("timestamp", "min"),
            last_ts=("timestamp", "max"),
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_items=("itemid", "nunique"),
            unique_tx=("transactionid", "nunique"),
            session_count=("session_seq", "nunique"),
            active_days=("event_date", "nunique"),
        )
    )
    vis["active_span_days"] = (vis["last_ts"] - vis["first_ts"]) / (1000.0 * 86400.0)
    vis["is_converter"] = vis["transactions"] > 0
    vis["is_cart_abandoner"] = (vis["addtocarts"] > 0) & (vis["transactions"] == 0)
    vis["visitor_segment"] = np.where(
        vis["unique_tx"] >= 2,
        "Repeat Converter (2+ Tx)",
        np.where(
            vis["unique_tx"] == 1,
            "One-Time Converter",
            np.where(
                vis["addtocarts"] > 0,
                "Cart Abandoner",
                np.where(vis["views"] >= 2, "Multi-View Browser", "Single-View Visitor"),
            ),
        ),
    )

    # 2. Category funnel summary (by categoryid and root_category_id)
    cat_ev = df.dropna(subset=["categoryid"]).copy()
    cat_sum = (
        cat_ev.groupby("categoryid", as_index=False)
        .agg(
            root_category_id=("root_category_id", "first"),
            category_depth=("category_depth", "first"),
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_visitors=("visitorid", "nunique"),
            unique_items=("itemid", "nunique"),
            unique_tx=("transactionid", "nunique"),
        )
    )
    cat_sum["view_to_cart_rate"] = np.where(cat_sum["views"] > 0, cat_sum["addtocarts"] / cat_sum["views"], 0.0)
    cat_sum["cart_to_tx_rate"] = np.where(cat_sum["addtocarts"] > 0, cat_sum["transactions"] / cat_sum["addtocarts"], 0.0)
    cat_sum["view_to_tx_rate"] = np.where(cat_sum["views"] > 0, cat_sum["transactions"] / cat_sum["views"], 0.0)

    # 3. Daily funnel metrics
    daily_ev = (
        df.groupby("event_date", as_index=False)
        .agg(
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_visitors=("visitorid", "nunique"),
            unique_items=("itemid", "nunique"),
            unique_tx=("transactionid", "nunique"),
            sessions=("session_seq", "nunique"),
            is_weekend=("is_weekend", "first"),
            event_dow=("event_dow", "first"),
        )
        .sort_values("event_date")
        .reset_index(drop=True)
    )
    daily_ev["view_to_cart_rate"] = np.where(daily_ev["views"] > 0, daily_ev["addtocarts"] / daily_ev["views"], 0.0)
    daily_ev["cart_to_tx_rate"] = np.where(daily_ev["addtocarts"] > 0, daily_ev["transactions"] / daily_ev["addtocarts"], 0.0)
    daily_ev["view_to_tx_rate"] = np.where(daily_ev["views"] > 0, daily_ev["transactions"] / daily_ev["views"], 0.0)

    return vis, cat_sum, daily_ev


def main():
    print("1/5 Building category hierarchy...")
    cat_tree = build_category_hierarchy()
    cat_tree.to_parquet(DATASET_DIR / "category_tree_cleaned.parquet", index=False)

    print("2/5 Extracting item category & availability snapshots...")
    item_cat, item_avail, ip_stats = extract_item_snapshots()
    item_cat.to_parquet(DATASET_DIR / "item_category_snapshots.parquet", index=False)
    item_avail.to_parquet(DATASET_DIR / "item_availability_snapshots.parquet", index=False)

    print("3/5 Cleaning events.csv...")
    events_df, ev_stats = clean_events()

    print("4/5 Sessionizing and enriching events...")
    events_df, sess_df, enrich_stats = assign_sessions_and_enrich(events_df, cat_tree, item_cat, item_avail)

    print("5/5 Building derived analytical tables and saving Parquet files...")
    vis_df, cat_sum_df, daily_df = build_derived_tables(events_df, sess_df, cat_tree)

    events_df.to_parquet(DATASET_DIR / "events_cleaned.parquet", index=False)
    sess_df.to_parquet(DATASET_DIR / "sessions_transformed.parquet", index=False)
    vis_df.to_parquet(DATASET_DIR / "visitor_funnel_summary.parquet", index=False)
    cat_sum_df.to_parquet(DATASET_DIR / "category_funnel_summary.parquet", index=False)
    daily_df.to_parquet(DATASET_DIR / "daily_funnel_metrics.parquet", index=False)

    summary = {
        "events_cleaning": ev_stats,
        "item_properties_extraction": ip_stats,
        "session_and_enrichment": enrich_stats,
        "derived_table_row_counts": {
            "category_tree_cleaned": len(cat_tree),
            "item_category_snapshots": len(item_cat),
            "item_availability_snapshots": len(item_avail),
            "events_cleaned": len(events_df),
            "sessions_transformed": len(sess_df),
            "visitor_funnel_summary": len(vis_df),
            "category_funnel_summary": len(cat_sum_df),
            "daily_funnel_metrics": len(daily_df),
        },
    }
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("Saved cleaning & transformation summary to", SUMMARY_JSON)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
