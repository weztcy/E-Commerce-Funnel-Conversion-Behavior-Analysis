export interface DailyPoint {
  event_date: string;
  total_events: number;
  views: number;
  addtocarts: number;
  transactions: number;
  unique_visitors: number;
  unique_items: number;
  unique_tx: number;
  sessions: number;
  is_weekend: boolean;
  event_dow: number;
  view_to_cart_rate: number;
  cart_to_tx_rate: number;
  view_to_tx_rate: number;
}

export interface HourlyPoint {
  event_hour: number;
  total_events: number;
  views: number;
  addtocarts: number;
  transactions: number;
  sessions: number;
  sess_cart: number;
  sess_tx: number;
  session_conversion_rate: number;
  view_to_cart_rate: number;
  cart_to_tx_rate: number;
}

export interface DowPoint {
  start_dow: number;
  day_name: string;
  sessions: number;
  views: number;
  addtocarts: number;
  transactions: number;
  sess_cart: number;
  sess_tx: number;
  bounce_sessions: number;
  session_conversion_rate: number;
  view_to_cart_rate: number;
  cart_to_tx_rate: number;
  bounce_rate: number;
}

export interface VisitorSegment {
  visitor_segment: string;
  visitors: number;
  total_events: number;
  views: number;
  addtocarts: number;
  transactions: number;
  avg_sessions: number;
  avg_events: number;
  median_events: number;
  visitor_share: number;
  event_share: number;
  tx_share: number;
}

export interface SessionOutcome {
  funnel_stage_reached: string;
  sessions: number;
  avg_events: number;
  median_events: number;
  avg_views: number;
  median_views: number;
  avg_duration_sec: number;
  median_duration_sec: number;
  p90_duration_sec: number;
  avg_unique_items: number;
  session_share: number;
}

export interface ViewBucket {
  view_bucket: string;
  sessions: number;
  sess_cart: number;
  sess_tx: number;
  session_share: number;
  cart_rate: number;
  conversion_rate: number;
}

export interface RootCategory {
  root_cat_label: string;
  total_events: number;
  views: number;
  addtocarts: number;
  transactions: number;
  unique_visitors: number;
  unique_items: number;
  unique_tx: number;
  view_to_cart_rate: number;
  cart_to_tx_rate: number;
  view_to_tx_rate: number;
  tx_share: number;
}

export interface SubCategory {
  categoryid: number;
  root_category_id: number;
  category_depth: number;
  total_events: number;
  views: number;
  addtocarts: number;
  transactions: number;
  unique_visitors: number;
  unique_items: number;
  unique_tx: number;
  view_to_cart_rate: number;
  cart_to_tx_rate: number;
  view_to_tx_rate: number;
}

export interface AvailabilityRow {
  avail_label: string;
  total_events: number;
  views: number;
  addtocarts: number;
  transactions: number;
  unique_items: number;
  view_to_cart_rate: number;
  cart_to_tx_rate: number;
  view_to_tx_rate: number;
}

export interface ItemRow {
  itemid: number;
  categoryid: number;
  root_category_id: number;
  views: number;
  addtocarts: number;
  transactions: number;
  unique_visitors: number;
  view_to_cart_rate: number;
  view_to_tx_rate: number;
}

export interface DashboardPayload {
  meta: {
    project_title: string;
    min_date: string;
    max_date: string;
    filtered_days: number;
    root_category_options: string[];
  };
  kpis: {
    total_events: number;
    views: number;
    addtocarts: number;
    transactions: number;
    unique_transactions: number;
    unique_visitors: number;
    total_sessions: number;
    bounce_rate: number;
    view_to_cart_rate: number;
    cart_to_tx_rate: number;
    session_conversion_rate: number;
    cart_abandonment_rate: number;
    event_view_to_cart_ratio: number;
    event_cart_to_tx_ratio: number;
    event_view_to_tx_ratio: number;
    is_filtered: boolean;
    scope_label: string;
  };
  raw_kpis: {
    events: Record<string, number>;
    sessions: Record<string, number>;
    visitors: Record<string, number>;
    sensitivity_excluding_extreme_ge100: Record<string, number>;
  };
  daily_trend: DailyPoint[];
  hourly_pattern: HourlyPoint[];
  day_of_week_pattern: DowPoint[];
  visitor_segments: VisitorSegment[];
  session_outcomes: SessionOutcome[];
  session_view_buckets: ViewBucket[];
  distributions: Record<string, Record<string, number>>;
  statistical_tests: {
    weekday_vs_weekend_conversion: {
      weekday_sessions: number;
      weekday_tx_sessions: number;
      weekday_conv_rate: number;
      weekend_sessions: number;
      weekend_tx_sessions: number;
      weekend_conv_rate: number;
      chi2: number;
      p_value: number;
    };
    mann_whitney_converting_vs_nonconverting_duration: {
      u_statistic: number;
      p_value: number;
      converting_median_sec: number;
      non_converting_median_sec: number;
    };
    mann_whitney_converting_vs_nonconverting_views: {
      u_statistic: number;
      p_value: number;
      converting_median_views: number;
      non_converting_median_views: number;
    };
    spearman_session_correlations: {
      views_vs_tx_rho: number;
      views_vs_tx_p: number;
      duration_vs_tx_rho: number;
      duration_vs_tx_p: number;
    };
    top10_root_category_conversion_chi2: { chi2: number; p_value: number };
    availability_vs_conversion_chi2: { chi2: number; p_value: number };
  };
  root_categories: RootCategory[];
  all_root_categories: RootCategory[];
  top_subcategories_by_tx: SubCategory[];
  top_subcategories_by_conv_rate: SubCategory[];
  availability_breakdown: AvailabilityRow[];
  basket_summary: {
    mean_items_per_tx: number;
    median_items_per_tx: number;
    max_items_per_tx: number;
    single_item_tx_count: number;
    multi_item_tx_count: number;
    single_item_tx_share: number;
  };
  top_items_by_tx: ItemRow[];
  bottleneck_items: ItemRow[];
}
