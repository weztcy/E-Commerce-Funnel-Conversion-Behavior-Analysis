"""
Dashboard Backend API Service.
Serves validated analytical outputs from dataset/analysis_results.json
with interactive filtering by date range, day type, root category, and outlier sensitivity.
"""
import json
from functools import lru_cache
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent
ANALYSIS_JSON = PROJECT_ROOT / "dataset" / "analysis_results.json"

app = FastAPI(title="E-Commerce Funnel Analytics Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@lru_cache(maxsize=1)
def load_analysis_data() -> dict:
    if not ANALYSIS_JSON.exists():
        raise FileNotFoundError(f"Analysis output not found: {ANALYSIS_JSON}")
    return json.loads(ANALYSIS_JSON.read_text(encoding="utf-8"))


@app.get("/api/health")
def health_check():
    try:
        data = load_analysis_data()
        return {"status": "ok", "daily_points": len(data.get("daily_trend", []))}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/api/dashboard")
def get_dashboard_data(
    start_date: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    end_date: Optional[str] = Query(default=None, description="YYYY-MM-DD"),
    day_type: str = Query(default="all", pattern="^(all|weekday|weekend)$"),
    root_category: str = Query(default="all"),
    exclude_extreme: bool = Query(default=False),
    search: str = Query(default=""),
):
    data = load_analysis_data()
    daily_all = data["daily_trend"]

    min_date = daily_all[0]["event_date"] if daily_all else "2015-05-03"
    max_date = daily_all[-1]["event_date"] if daily_all else "2015-09-18"
    eff_start = start_date or min_date
    eff_end = end_date or max_date

    filtered_daily = [
        row
        for row in daily_all
        if eff_start <= row["event_date"] <= eff_end
        and (
            day_type == "all"
            or (day_type == "weekday" and not row["is_weekend"])
            or (day_type == "weekend" and row["is_weekend"])
        )
    ]

    is_full_period = (eff_start == min_date) and (eff_end == max_date) and (day_type == "all")
    period_views = sum(r["views"] for r in filtered_daily)
    period_carts = sum(r["addtocarts"] for r in filtered_daily)
    period_tx = sum(r["transactions"] for r in filtered_daily)
    period_unique_tx = sum(r["unique_tx"] for r in filtered_daily)
    period_sessions = sum(r.get("sess_count", r["sessions"]) for r in filtered_daily)
    period_sess_view = sum(r.get("sess_view", r["sessions"]) for r in filtered_daily)
    period_sess_cart = sum(r.get("sess_cart", 0) for r in filtered_daily)
    period_sess_tx = sum(r.get("sess_tx", 0) for r in filtered_daily)
    period_events = sum(r["total_events"] for r in filtered_daily)

    base_kpis = data["kpis"]
    sens = base_kpis["sensitivity_excluding_extreme_ge100"]
    root_cats = data["root_categories"]
    selected_root_obj = next((c for c in root_cats if c["root_cat_label"] == root_category), None)

    if selected_root_obj is not None:
        rc = selected_root_obj
        v2c = rc["view_to_cart_rate"]
        c2t = rc["cart_to_tx_rate"]
        v2t = rc["view_to_tx_rate"]
        kpis_summary = {
            "total_events": rc["total_events"],
            "views": rc["views"],
            "addtocarts": rc["addtocarts"],
            "transactions": rc["transactions"],
            "unique_transactions": rc["unique_tx"],
            "unique_visitors": rc["unique_visitors"],
            "total_sessions": base_kpis["sessions"]["total_sessions"],
            "bounce_rate": base_kpis["sessions"]["bounce_rate"],
            "view_to_cart_rate": v2c,
            "cart_to_tx_rate": c2t,
            "session_conversion_rate": v2t,
            "cart_abandonment_rate": (1.0 - c2t) if rc["addtocarts"] else 0.0,
            "event_view_to_cart_ratio": v2c,
            "event_cart_to_tx_ratio": c2t,
            "event_view_to_tx_ratio": v2t,
            "is_filtered": True,
            "scope_label": f"Kategori Terpilih: {root_category} ({rc['unique_items']:,} item)",
        }
    elif is_full_period and not exclude_extreme:
        kpis_summary = {
            "total_events": base_kpis["events"]["total_events"],
            "views": base_kpis["events"]["views"],
            "addtocarts": base_kpis["events"]["addtocarts"],
            "transactions": base_kpis["events"]["transactions"],
            "unique_transactions": base_kpis["events"]["unique_transactions"],
            "unique_visitors": base_kpis["visitors"]["total_visitors"],
            "total_sessions": base_kpis["sessions"]["total_sessions"],
            "bounce_rate": base_kpis["sessions"]["bounce_rate"],
            "view_to_cart_rate": base_kpis["sessions"]["session_view_to_cart_rate"],
            "cart_to_tx_rate": base_kpis["sessions"]["session_cart_to_tx_rate"],
            "session_conversion_rate": base_kpis["sessions"]["session_conversion_rate"],
            "cart_abandonment_rate": base_kpis["sessions"]["cart_abandonment_rate"],
            "event_view_to_cart_ratio": base_kpis["events"]["view_to_cart_ratio"],
            "event_cart_to_tx_ratio": base_kpis["events"]["cart_to_tx_ratio"],
            "event_view_to_tx_ratio": base_kpis["events"]["view_to_tx_ratio"],
            "is_filtered": False,
            "scope_label": "Seluruh Pengunjung (N = 1.407.580)",
        }
    elif is_full_period and exclude_extreme:
        kpis_summary = {
            "total_events": sens["remaining_events"],
            "views": base_kpis["events"]["views"],
            "addtocarts": base_kpis["events"]["addtocarts"],
            "transactions": base_kpis["events"]["transactions"],
            "unique_transactions": base_kpis["events"]["unique_transactions"],
            "unique_visitors": base_kpis["visitors"]["total_visitors"] - sens["excluded_visitors"],
            "total_sessions": sens["remaining_sessions"],
            "bounce_rate": base_kpis["sessions"]["bounce_rate"],
            "view_to_cart_rate": sens["session_view_to_cart_rate"],
            "cart_to_tx_rate": sens["session_cart_to_tx_rate"],
            "session_conversion_rate": sens["session_conversion_rate"],
            "cart_abandonment_rate": 1.0 - sens["session_cart_to_tx_rate"],
            "event_view_to_cart_ratio": sens["session_view_to_cart_rate"],
            "event_cart_to_tx_ratio": sens["session_cart_to_tx_rate"],
            "event_view_to_tx_ratio": sens["session_conversion_rate"],
            "is_filtered": True,
            "scope_label": f"Tanpa Outlier Ekstrem >=100 Event ({sens['excluded_visitors']} pengunjung dikecualikan)",
        }
    else:
        ev_v2c = (period_carts / period_views) if period_views else 0.0
        ev_c2t = (period_tx / period_carts) if period_carts else 0.0
        ev_v2t = (period_tx / period_views) if period_views else 0.0
        s_v2c = (period_sess_cart / period_sess_view) if period_sess_view else 0.0
        s_c2t = (period_sess_tx / period_sess_cart) if period_sess_cart else 0.0
        s_conv = (period_sess_tx / period_sessions) if period_sessions else 0.0
        kpis_summary = {
            "total_events": period_events,
            "views": period_views,
            "addtocarts": period_carts,
            "transactions": period_tx,
            "unique_transactions": period_unique_tx,
            "unique_visitors": sum(r["unique_visitors"] for r in filtered_daily),
            "total_sessions": period_sessions,
            "bounce_rate": base_kpis["sessions"]["bounce_rate"],
            "view_to_cart_rate": s_v2c,
            "cart_to_tx_rate": s_c2t,
            "session_conversion_rate": s_conv,
            "cart_abandonment_rate": (1.0 - s_c2t) if period_sess_cart else 0.0,
            "event_view_to_cart_ratio": ev_v2c,
            "event_cart_to_tx_ratio": ev_c2t,
            "event_view_to_tx_ratio": ev_v2t,
            "is_filtered": True,
            "scope_label": f"Filter Periode ({eff_start} s.d. {eff_end}, {day_type})",
        }

    root_cats_filtered = (
        [c for c in root_cats if c["root_cat_label"] == root_category]
        if root_category != "all"
        else root_cats
    )

    q = search.strip().lower()
    subcats_tx = data["top_subcategories_by_tx"]
    subcats_conv = data["top_subcategories_by_conv_rate"]
    top_items = data["top_items_by_tx"]
    bottleneck_items = data["bottleneck_high_view_zero_tx_items"]

    if root_category != "all" and root_category.startswith("Root "):
        rc_id = int(root_category.replace("Root ", ""))
        subcats_tx = [s for s in subcats_tx if s.get("root_category_id") == rc_id]
        subcats_conv = [s for s in subcats_conv if s.get("root_category_id") == rc_id]
        top_items = [i for i in top_items if i.get("root_category_id") == rc_id]
        bottleneck_items = [i for i in bottleneck_items if i.get("root_category_id") == rc_id]

    if q:
        subcats_tx = [
            s for s in subcats_tx
            if q in str(s.get("categoryid", "")).lower() or q in str(s.get("root_category_id", "")).lower()
        ]
        subcats_conv = [
            s for s in subcats_conv
            if q in str(s.get("categoryid", "")).lower() or q in str(s.get("root_category_id", "")).lower()
        ]
        top_items = [
            i for i in top_items
            if q in str(i.get("itemid", "")).lower()
            or q in str(i.get("categoryid", "")).lower()
            or q in str(i.get("root_category_id", "")).lower()
        ]
        bottleneck_items = [
            i for i in bottleneck_items
            if q in str(i.get("itemid", "")).lower()
            or q in str(i.get("categoryid", "")).lower()
            or q in str(i.get("root_category_id", "")).lower()
        ]

    return {
        "meta": {
            "project_title": "E-Commerce Funnel & Conversion Behavior Analysis",
            "min_date": min_date,
            "max_date": max_date,
            "filtered_days": len(filtered_daily),
            "root_category_options": [c["root_cat_label"] for c in root_cats[:15]],
        },
        "kpis": kpis_summary,
        "raw_kpis": base_kpis,
        "daily_trend": filtered_daily,
        "weekly_trend": data["weekly_trend"],
        "hourly_pattern": data["hourly_pattern"],
        "day_of_week_pattern": data["day_of_week_pattern"],
        "visitor_segments": data["visitor_segments"],
        "session_outcomes": data["session_outcomes"],
        "session_view_buckets": data["session_view_buckets"],
        "distributions": data["distributions"],
        "statistical_tests": data["statistical_tests"],
        "root_categories": root_cats_filtered[:15],
        "all_root_categories": root_cats[:15],
        "top_subcategories_by_tx": subcats_tx[:15],
        "top_subcategories_by_conv_rate": subcats_conv[:15],
        "availability_breakdown": data["availability_breakdown"],
        "basket_summary": data["basket_summary"],
        "top_items_by_tx": top_items[:15],
        "bottleneck_items": bottleneck_items[:15],
    }
