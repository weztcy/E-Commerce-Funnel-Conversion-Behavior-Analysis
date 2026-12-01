"""
Stage 6 & 7: Exploratory Data Analysis (EDA) and Statistical Data Analysis.
Reads cleaned/transformed Parquet tables from dataset/ and outputs
dataset/analysis_results.json for reports and the FastAPI dashboard service.
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"
OUT_JSON = DATASET_DIR / "analysis_results.json"


def summarize_distribution(series: pd.Series) -> dict:
    s = series.dropna()
    if len(s) == 0:
        return {}
    q = s.quantile([0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99])
    return {
        "count": int(len(s)),
        "mean": float(s.mean()),
        "std": float(s.std(ddof=1)) if len(s) > 1 else 0.0,
        "min": float(s.min()),
        "p10": float(q.loc[0.1]),
        "p25": float(q.loc[0.25]),
        "median": float(q.loc[0.5]),
        "p75": float(q.loc[0.75]),
        "p90": float(q.loc[0.9]),
        "p95": float(q.loc[0.95]),
        "p99": float(q.loc[0.99]),
        "max": float(s.max()),
        "skewness": float(stats.skew(s)) if len(s) > 2 else 0.0,
    }


def main():
    print("Loading cleaned & transformed Parquet tables...")
    events = pd.read_parquet(DATASET_DIR / "events_cleaned.parquet")
    sessions = pd.read_parquet(DATASET_DIR / "sessions_transformed.parquet")
    visitors = pd.read_parquet(DATASET_DIR / "visitor_funnel_summary.parquet")
    cat_sum = pd.read_parquet(DATASET_DIR / "category_funnel_summary.parquet")
    daily = pd.read_parquet(DATASET_DIR / "daily_funnel_metrics.parquet")

    # 1. Overall Funnel KPIs (Event, Session, Visitor)
    ev_views = int((events["event"] == "view").sum())
    ev_carts = int((events["event"] == "addtocart").sum())
    ev_tx = int((events["event"] == "transaction").sum())
    unique_tx = int(events["transactionid"].dropna().nunique())

    sess_total = int(len(sessions))
    sess_view = int(sessions["has_view"].sum())
    sess_cart = int(sessions["has_addtocart"].sum())
    sess_tx = int(sessions["has_tx"].sum())
    sess_bounce = int(sessions["is_single_event_bounce"].sum())

    vis_total = int(len(visitors))
    vis_view = int((visitors["views"] > 0).sum())
    vis_cart = int((visitors["addtocarts"] > 0).sum())
    vis_tx = int((visitors["transactions"] > 0).sum())

    # Sensitivity check excluding extreme visitors (>= 100 events)
    ev_no_ext = events.loc[~events["is_extreme_visitor_ge100"]]
    sess_no_ext = sessions.loc[~sessions["is_extreme_visitor_ge100"]]

    kpis = {
        "events": {
            "total_events": int(len(events)),
            "views": ev_views,
            "addtocarts": ev_carts,
            "transactions": ev_tx,
            "unique_transactions": unique_tx,
            "unique_visitors": vis_total,
            "unique_items": int(events["itemid"].nunique()),
            "view_to_cart_ratio": ev_carts / ev_views if ev_views else 0.0,
            "cart_to_tx_ratio": ev_tx / ev_carts if ev_carts else 0.0,
            "view_to_tx_ratio": ev_tx / ev_views if ev_views else 0.0,
        },
        "sessions": {
            "total_sessions": sess_total,
            "sessions_with_view": sess_view,
            "sessions_with_addtocart": sess_cart,
            "sessions_with_transaction": sess_tx,
            "single_event_bounce_sessions": sess_bounce,
            "bounce_rate": sess_bounce / sess_total if sess_total else 0.0,
            "session_view_to_cart_rate": sess_cart / sess_view if sess_view else 0.0,
            "session_cart_to_tx_rate": sess_tx / sess_cart if sess_cart else 0.0,
            "session_conversion_rate": sess_tx / sess_total if sess_total else 0.0,
            "cart_abandonment_rate": (sess_cart - sess_tx) / sess_cart if sess_cart else 0.0,
        },
        "visitors": {
            "total_visitors": vis_total,
            "visitors_with_view": vis_view,
            "visitors_with_addtocart": vis_cart,
            "visitors_with_transaction": vis_tx,
            "visitor_view_to_cart_rate": vis_cart / vis_view if vis_view else 0.0,
            "visitor_cart_to_tx_rate": vis_tx / vis_cart if vis_cart else 0.0,
            "visitor_conversion_rate": vis_tx / vis_total if vis_total else 0.0,
            "repeat_converters": int((visitors["unique_tx"] >= 2).sum()),
        },
        "sensitivity_excluding_extreme_ge100": {
            "excluded_visitors": int((visitors["total_events"] >= 100).sum()),
            "excluded_events": int(events["is_extreme_visitor_ge100"].sum()),
            "remaining_events": int(len(ev_no_ext)),
            "remaining_sessions": int(len(sess_no_ext)),
            "session_conversion_rate": float(sess_no_ext["has_tx"].mean()),
            "session_view_to_cart_rate": float(sess_no_ext["has_addtocart"].sum() / max(1, sess_no_ext["has_view"].sum())),
            "session_cart_to_tx_rate": float(sess_no_ext["has_tx"].sum() / max(1, sess_no_ext["has_addtocart"].sum())),
        },
    }

    # 2. Daily & Weekly Trends (enrich with session-level cart & tx counts per session_date)
    daily_sess_agg = (
        sessions.groupby("session_date", as_index=False)
        .agg(
            sess_count=("session_seq", "count"),
            sess_view=("has_view", "sum"),
            sess_cart=("has_addtocart", "sum"),
            sess_tx=("has_tx", "sum"),
        )
        .rename(columns={"session_date": "event_date"})
    )
    daily = daily.merge(daily_sess_agg, on="event_date", how="left").fillna(0)
    daily_records = daily.to_dict(orient="records")
    for r in daily_records:
        r["is_weekend"] = bool(r["is_weekend"])
        for k in ["total_events", "views", "addtocarts", "transactions", "unique_visitors", "unique_items", "unique_tx", "sessions", "event_dow", "sess_count", "sess_view", "sess_cart", "sess_tx"]:
            r[k] = int(r[k])
        for k in ["view_to_cart_rate", "cart_to_tx_rate", "view_to_tx_rate"]:
            r[k] = float(r[k])

    daily_dt = pd.to_datetime(daily["event_date"])
    daily["year_week"] = daily_dt.dt.strftime("%Y-W%W")
    weekly = (
        daily.groupby("year_week", as_index=False)
        .agg(
            start_date=("event_date", "min"),
            end_date=("event_date", "max"),
            days=("event_date", "count"),
            total_events=("total_events", "sum"),
            views=("views", "sum"),
            addtocarts=("addtocarts", "sum"),
            transactions=("transactions", "sum"),
            unique_tx=("unique_tx", "sum"),
            sessions=("sessions", "sum"),
        )
    )
    weekly["view_to_cart_rate"] = weekly["addtocarts"] / weekly["views"].replace(0, np.nan)
    weekly["cart_to_tx_rate"] = weekly["transactions"] / weekly["addtocarts"].replace(0, np.nan)
    weekly["view_to_tx_rate"] = weekly["transactions"] / weekly["views"].replace(0, np.nan)
    weekly_records = weekly.fillna(0.0).to_dict(orient="records")

    # 3. Hourly & Day-of-Week Patterns + Statistical Test (Weekday vs Weekend)
    hourly_ev = (
        events.groupby("event_hour", as_index=False)
        .agg(
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
        )
        .sort_values("event_hour")
    )
    hourly_sess = (
        sessions.groupby("start_hour", as_index=False)
        .agg(
            sessions=("session_seq", "count"),
            sess_cart=("has_addtocart", "sum"),
            sess_tx=("has_tx", "sum"),
        )
        .rename(columns={"start_hour": "event_hour"})
    )
    hourly = hourly_ev.merge(hourly_sess, on="event_hour", how="left")
    hourly["session_conversion_rate"] = hourly["sess_tx"] / hourly["sessions"]
    hourly["view_to_cart_rate"] = hourly["addtocarts"] / hourly["views"]
    hourly["cart_to_tx_rate"] = hourly["transactions"] / hourly["addtocarts"]

    dow_names = {0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis", 4: "Jumat", 5: "Sabtu", 6: "Minggu"}
    dow_sess = (
        sessions.groupby("start_dow", as_index=False)
        .agg(
            sessions=("session_seq", "count"),
            views=("views", "sum"),
            addtocarts=("addtocarts", "sum"),
            transactions=("transactions", "sum"),
            sess_cart=("has_addtocart", "sum"),
            sess_tx=("has_tx", "sum"),
            bounce_sessions=("is_single_event_bounce", "sum"),
        )
        .sort_values("start_dow")
    )
    dow_sess["day_name"] = dow_sess["start_dow"].map(dow_names)
    dow_sess["session_conversion_rate"] = dow_sess["sess_tx"] / dow_sess["sessions"]
    dow_sess["view_to_cart_rate"] = dow_sess["addtocarts"] / dow_sess["views"]
    dow_sess["cart_to_tx_rate"] = dow_sess["transactions"] / dow_sess["addtocarts"]
    dow_sess["bounce_rate"] = dow_sess["bounce_sessions"] / dow_sess["sessions"]

    # Chi-square test: Weekday vs Weekend session conversion
    wk_ct = pd.crosstab(sessions["is_weekend"], sessions["has_tx"])
    chi2_wk, p_wk, _, _ = stats.chi2_contingency(wk_ct)
    wk_rates = sessions.groupby("is_weekend")["has_tx"].agg(["count", "sum", "mean"]).to_dict("index")

    # 4. Visitor Segments & Session Funnel Outcomes
    seg_order = [
        "Single-View Visitor",
        "Multi-View Browser",
        "Cart Abandoner",
        "One-Time Converter",
        "Repeat Converter (2+ Tx)",
    ]
    vis_seg = (
        visitors.groupby("visitor_segment", as_index=False)
        .agg(
            visitors=("visitorid", "count"),
            total_events=("total_events", "sum"),
            views=("views", "sum"),
            addtocarts=("addtocarts", "sum"),
            transactions=("transactions", "sum"),
            avg_sessions=("session_count", "mean"),
            avg_events=("total_events", "mean"),
            median_events=("total_events", "median"),
        )
    )
    vis_seg["visitor_share"] = vis_seg["visitors"] / vis_total
    vis_seg["event_share"] = vis_seg["total_events"] / len(events)
    vis_seg["tx_share"] = vis_seg["transactions"] / max(1, ev_tx)
    vis_seg["_ord"] = vis_seg["visitor_segment"].apply(lambda x: seg_order.index(x) if x in seg_order else 99)
    vis_seg = vis_seg.sort_values("_ord").drop(columns=["_ord"])

    sess_outcome = (
        sessions.groupby("funnel_stage_reached", as_index=False)
        .agg(
            sessions=("session_seq", "count"),
            avg_events=("total_events", "mean"),
            median_events=("total_events", "median"),
            avg_views=("views", "mean"),
            median_views=("views", "median"),
            avg_duration_sec=("duration_sec", "mean"),
            median_duration_sec=("duration_sec", "median"),
            p90_duration_sec=("duration_sec", lambda s: float(s.quantile(0.9))),
            avg_unique_items=("unique_items", "mean"),
        )
    )
    sess_outcome["session_share"] = sess_outcome["sessions"] / sess_total

    # Distributions & Statistical tests on Session Views & Duration (Converting vs Non-Converting)
    conv_sess = sessions.loc[sessions["has_tx"]]
    non_conv_sess = sessions.loc[~sessions["has_tx"]]
    # Use random sample of 200,000 non-converting sessions with fixed seed for Mann-Whitney U speed & reproducibility
    rng = np.random.default_rng(42)
    sample_idx = rng.choice(non_conv_sess.index.to_numpy(), size=min(200_000, len(non_conv_sess)), replace=False)
    non_conv_sample = non_conv_sess.loc[sample_idx]
    mw_dur_stat, mw_dur_p = stats.mannwhitneyu(conv_sess["duration_sec"], non_conv_sample["duration_sec"], alternative="two-sided")
    mw_view_stat, mw_view_p = stats.mannwhitneyu(conv_sess["views"], non_conv_sample["views"], alternative="two-sided")

    # Spearman correlation on session sample
    sess_sample = sessions.sample(n=min(300_000, len(sessions)), random_state=42)
    sp_views_tx, sp_views_p = stats.spearmanr(sess_sample["views"], sess_sample["has_tx"].astype(int))
    sp_dur_tx, sp_dur_p = stats.spearmanr(sess_sample["duration_sec"], sess_sample["has_tx"].astype(int))

    # Session depth buckets -> conversion rate
    sessions["view_bucket"] = pd.cut(
        sessions["views"],
        bins=[-1, 0, 1, 2, 5, 10, 1_000_000],
        labels=["0 Views (Direct Cart/Tx)", "1 View", "2 Views", "3-5 Views", "6-10 Views", "11+ Views"],
    )
    view_bucket_df = (
        sessions.groupby("view_bucket", observed=False, as_index=False)
        .agg(
            sessions=("session_seq", "count"),
            sess_cart=("has_addtocart", "sum"),
            sess_tx=("has_tx", "sum"),
        )
    )
    view_bucket_df["view_bucket"] = view_bucket_df["view_bucket"].astype(str)
    view_bucket_df["session_share"] = view_bucket_df["sessions"] / sess_total
    view_bucket_df["cart_rate"] = view_bucket_df["sess_cart"] / view_bucket_df["sessions"]
    view_bucket_df["conversion_rate"] = view_bucket_df["sess_tx"] / view_bucket_df["sessions"]

    # 5. Time-to-Convert inside Converting Sessions
    conv_events = events.loc[events["session_seq"].isin(conv_sess["session_seq"])]
    first_view = conv_events.loc[conv_events["event"] == "view"].groupby("session_seq")["timestamp"].min()
    first_cart = conv_events.loc[conv_events["event"] == "addtocart"].groupby("session_seq")["timestamp"].min()
    first_tx = conv_events.loc[conv_events["event"] == "transaction"].groupby("session_seq")["timestamp"].min()
    ttc_df = pd.DataFrame({"first_view": first_view, "first_cart": first_cart, "first_tx": first_tx})
    view_to_tx_min = ((ttc_df["first_tx"] - ttc_df["first_view"]).dropna() / 60000.0)
    view_to_tx_min = view_to_tx_min[view_to_tx_min >= 0]
    cart_to_tx_min = ((ttc_df["first_tx"] - ttc_df["first_cart"]).dropna() / 60000.0)
    cart_to_tx_min = cart_to_tx_min[cart_to_tx_min >= 0]

    # 6. Root Category & Sub-Category Funnel Performance
    ev_cat = events.copy()
    ev_cat["root_cat_label"] = np.where(
        ev_cat["root_category_id"].notna(),
        "Root " + ev_cat["root_category_id"].astype("Int64").astype(str),
        np.where(ev_cat["categoryid"].notna(), "Category Not In Tree", "Unmapped Item"),
    )
    root_cat_df = (
        ev_cat.groupby("root_cat_label", as_index=False)
        .agg(
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_visitors=("visitorid", "nunique"),
            unique_items=("itemid", "nunique"),
            unique_tx=("transactionid", "nunique"),
        )
        .sort_values("views", ascending=False)
    )
    root_cat_df["view_to_cart_rate"] = np.where(root_cat_df["views"] > 0, root_cat_df["addtocarts"] / root_cat_df["views"], 0.0)
    root_cat_df["cart_to_tx_rate"] = np.where(root_cat_df["addtocarts"] > 0, root_cat_df["transactions"] / root_cat_df["addtocarts"], 0.0)
    root_cat_df["view_to_tx_rate"] = np.where(root_cat_df["views"] > 0, root_cat_df["transactions"] / root_cat_df["views"], 0.0)
    root_cat_df["tx_share"] = root_cat_df["transactions"] / max(1, ev_tx)

    # Top leaf/sub categories with meaningful traffic (views >= 1000)
    top_subcats_vol = cat_sum.sort_values("transactions", ascending=False).head(20)
    top_subcats_conv = cat_sum.loc[cat_sum["views"] >= 1000].sort_values("view_to_tx_rate", ascending=False).head(20)

    # Chi-square test across top 10 mapped root categories on view vs transaction
    mapped_roots = root_cat_df.loc[~root_cat_df["root_cat_label"].isin(["Unmapped Item", "Category Not In Tree"])].head(10)
    root_contingency = np.column_stack([mapped_roots["transactions"].to_numpy(), (mapped_roots["views"] - mapped_roots["transactions"]).to_numpy()])
    chi2_root, p_root, _, _ = stats.chi2_contingency(root_contingency)

    # 7. Availability Status Association
    ev_avail = events.copy()
    avail_code = ev_avail["available"].fillna(-1).astype("int8")
    ev_avail["avail_label"] = np.where(
        avail_code == 1,
        "Available (1)",
        np.where(avail_code == 0, "Unavailable (0)", "Unknown / Unmapped"),
    )
    avail_df = (
        ev_avail.groupby("avail_label", as_index=False)
        .agg(
            total_events=("event", "count"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_items=("itemid", "nunique"),
        )
    )
    avail_df["view_to_cart_rate"] = np.where(avail_df["views"] > 0, avail_df["addtocarts"] / avail_df["views"], 0.0)
    avail_df["cart_to_tx_rate"] = np.where(avail_df["addtocarts"] > 0, avail_df["transactions"] / avail_df["addtocarts"], 0.0)
    avail_df["view_to_tx_rate"] = np.where(avail_df["views"] > 0, avail_df["transactions"] / avail_df["views"], 0.0)

    # Chi-square Available (1) vs Unavailable (0)
    av1 = avail_df.loc[avail_df["avail_label"] == "Available (1)"].iloc[0]
    av0 = avail_df.loc[avail_df["avail_label"] == "Unavailable (0)"].iloc[0]
    chi2_av, p_av, _, _ = stats.chi2_contingency([
        [int(av1["transactions"]), int(av1["views"] - av1["transactions"])],
        [int(av0["transactions"]), int(av0["views"] - av0["transactions"])],
    ])

    # 8. Basket size (items per transactionid) & Top/Bottleneck Items
    tx_items = events.loc[events["event"] == "transaction"].groupby("transactionid")["itemid"].nunique()
    basket_dist = tx_items.value_counts().sort_index()
    basket_summary = {
        "mean_items_per_tx": float(tx_items.mean()),
        "median_items_per_tx": float(tx_items.median()),
        "max_items_per_tx": int(tx_items.max()),
        "single_item_tx_count": int((tx_items == 1).sum()),
        "multi_item_tx_count": int((tx_items >= 2).sum()),
        "single_item_tx_share": float((tx_items == 1).mean()),
    }

    item_funnel = (
        events.groupby("itemid", as_index=False)
        .agg(
            categoryid=("categoryid", "first"),
            root_category_id=("root_category_id", "first"),
            views=("is_view", "sum"),
            addtocarts=("is_addtocart", "sum"),
            transactions=("is_tx", "sum"),
            unique_visitors=("visitorid", "nunique"),
        )
    )
    item_funnel["view_to_cart_rate"] = np.where(item_funnel["views"] > 0, item_funnel["addtocarts"] / item_funnel["views"], 0.0)
    item_funnel["view_to_tx_rate"] = np.where(item_funnel["views"] > 0, item_funnel["transactions"] / item_funnel["views"], 0.0)
    top_items_tx = item_funnel.sort_values(["transactions", "views"], ascending=[False, False]).head(20)
    bottleneck_items = item_funnel.loc[(item_funnel["views"] >= 500) & (item_funnel["transactions"] == 0)].sort_values("views", ascending=False).head(20)

    results = {
        "kpis": kpis,
        "daily_trend": daily_records,
        "weekly_trend": weekly_records,
        "hourly_pattern": hourly.to_dict(orient="records"),
        "day_of_week_pattern": dow_sess.to_dict(orient="records"),
        "visitor_segments": vis_seg.to_dict(orient="records"),
        "session_outcomes": sess_outcome.to_dict(orient="records"),
        "session_view_buckets": view_bucket_df.to_dict(orient="records"),
        "distributions": {
            "session_duration_all_sec": summarize_distribution(sessions["duration_sec"]),
            "session_duration_converting_sec": summarize_distribution(conv_sess["duration_sec"]),
            "session_duration_non_converting_sec": summarize_distribution(non_conv_sess["duration_sec"]),
            "session_views_converting": summarize_distribution(conv_sess["views"]),
            "session_views_non_converting": summarize_distribution(non_conv_sess["views"]),
            "time_to_convert_view_to_tx_min": summarize_distribution(view_to_tx_min),
            "time_to_convert_cart_to_tx_min": summarize_distribution(cart_to_tx_min),
            "visitor_total_events": summarize_distribution(visitors["total_events"]),
        },
        "statistical_tests": {
            "weekday_vs_weekend_conversion": {
                "weekday_sessions": int(wk_rates[False]["count"]),
                "weekday_tx_sessions": int(wk_rates[False]["sum"]),
                "weekday_conv_rate": float(wk_rates[False]["mean"]),
                "weekend_sessions": int(wk_rates[True]["count"]),
                "weekend_tx_sessions": int(wk_rates[True]["sum"]),
                "weekend_conv_rate": float(wk_rates[True]["mean"]),
                "chi2": float(chi2_wk),
                "p_value": float(p_wk),
            },
            "mann_whitney_converting_vs_nonconverting_duration": {
                "u_statistic": float(mw_dur_stat),
                "p_value": float(mw_dur_p),
                "converting_median_sec": float(conv_sess["duration_sec"].median()),
                "non_converting_median_sec": float(non_conv_sess["duration_sec"].median()),
            },
            "mann_whitney_converting_vs_nonconverting_views": {
                "u_statistic": float(mw_view_stat),
                "p_value": float(mw_view_p),
                "converting_median_views": float(conv_sess["views"].median()),
                "non_converting_median_views": float(non_conv_sess["views"].median()),
            },
            "spearman_session_correlations": {
                "views_vs_tx_rho": float(sp_views_tx),
                "views_vs_tx_p": float(sp_views_p),
                "duration_vs_tx_rho": float(sp_dur_tx),
                "duration_vs_tx_p": float(sp_dur_p),
            },
            "top10_root_category_conversion_chi2": {
                "chi2": float(chi2_root),
                "p_value": float(p_root),
            },
            "availability_vs_conversion_chi2": {
                "chi2": float(chi2_av),
                "p_value": float(p_av),
            },
        },
        "root_categories": root_cat_df.to_dict(orient="records"),
        "top_subcategories_by_tx": top_subcats_vol.fillna(-1).to_dict(orient="records"),
        "top_subcategories_by_conv_rate": top_subcats_conv.fillna(-1).to_dict(orient="records"),
        "availability_breakdown": avail_df.to_dict(orient="records"),
        "basket_summary": basket_summary,
        "top_items_by_tx": top_items_tx.fillna(-1).to_dict(orient="records"),
        "bottleneck_high_view_zero_tx_items": bottleneck_items.fillna(-1).to_dict(orient="records"),
    }

    OUT_JSON.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Saved complete analysis results to", OUT_JSON)
    print("Key KPI summary:")
    print(json.dumps(kpis, indent=2))
    print("Statistical tests:")
    print(json.dumps(results["statistical_tests"], indent=2))


if __name__ == "__main__":
    main()
