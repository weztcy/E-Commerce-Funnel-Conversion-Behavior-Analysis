# Portfolio Project Data — E-Commerce Funnel & Conversion Behavior Analysis

- **Category:** `data-analysis` (`Data Analytics`)
- **Accent Color:** `emerald`
- **Target Assets Folder:** `public/images/projects/e_commerce_funnel_conversion/`
- **Required Local Images:** `banner.webp`, `slide01.webp` .. `slide15.webp`

## TypeScript Data (`ProjectCaseStudy`)

```typescript
{
  "id": "e-commerce-funnel-conversion-behavior-analysis",
  "code": "PRO-106 // DA-28",
  "title": "E-Commerce Funnel & Conversion Behavior Analysis",
  "category": "data-analysis",
  "categoryLabel": "Data Analytics",
  "year": "2026",
  "status": "Completed",
  "accentColor": "emerald",
  "repoUrl": "https://github.com/weztcy/E-Commerce-Funnel-Conversion-Behavior-Analysis",
  "license": "MIT License",
  "banner": "/images/projects/e_commerce_funnel_conversion/banner.webp",
  "summary": "Analyzes 2.76M e-commerce events across 1.76M sessions to pinpoint pre-cart drop-offs, unavailable stock friction, and category conversion gaps.",
  "projectDescription": "End-to-end e-commerce funnel analysis processing 2.76M behavioral events across 1.76M sessions and 1.41M visitors. Combines Python sessionization, point-in-time catalog joins, statistical testing, and a FastAPI plus Next.js dashboard to isolate pre-cart leakage and stock availability friction.",
  "architectureSummary": "Raw CSV Logs -> Python Profiling & Cleaning -> 30-Min Sessionized Parquet Marts -> SciPy Statistical Engine -> FastAPI + Next.js Dashboard",
  "techStack": [
    "Python",
    "Pandas",
    "NumPy",
    "SciPy",
    "PyArrow",
    "FastAPI",
    "Uvicorn",
    "Next.js",
    "React",
    "TypeScript",
    "Tailwind CSS"
  ],
  "telemetryMatrix": {
    "projectType": "Code-Based Behavioral Analytics",
    "targetPlatform": "Web Dashboard & Executive Deck",
    "primaryDomain": "E-Commerce Retail Funnel",
    "architecturePipeline": "CSV -> Parquet Marts -> FastAPI + Next.js",
    "testingAndAudit": "Verified",
    "projectStatus": "Completed",
    "projectYear": "2026"
  },
  "dataAnalyticsProjectInfo": {
    "projectType": "Funnel Diagnostics & Interactive BI Web App",
    "developmentStatus": "Completed",
    "analysisYear": "2026",
    "dataDomain": "E-Commerce Retail",
    "projectCategory": "Data Analytics"
  },
  "dataAnalyticsBusinessContext": "High top-of-funnel e-commerce traffic often masks severe conversion losses before checkout. Without session-level journey tracking, category benchmarking, and historical stock visibility, teams cannot pinpoint whether drop-offs stem from checkout UX, poor discovery, or unavailable item exposure.",
  "dataAnalyticsAnalyticalObjectives": [
    {
      "title": "Multi-Grain Funnel Drop-Off Quantification",
      "description": "Measure stage-by-stage transitions from product view to add-to-cart and transaction across event, 30-minute session, and visitor grains.",
      "targetMetric": "Session View-to-Cart & Conversion Rate"
    },
    {
      "title": "Catalog Stock Availability Association",
      "description": "Evaluate how point-in-time item availability status (available = 1 vs. 0) affects add-to-cart propensity and purchase conversion.",
      "targetMetric": "View-to-Cart Ratio by Availability"
    },
    {
      "title": "Visitor Segmentation & Session Depth",
      "description": "Classify visitors into behavioral tiers and quantify how exploration depth and session duration correlate with purchase likelihood.",
      "targetMetric": "Transaction Share & Depth Conversion"
    },
    {
      "title": "Temporal & Category Benchmarking",
      "description": "Identify weekday versus weekend conversion disparities, UTC hourly peaks, and conversion efficiency across 25 root categories.",
      "targetMetric": "Weekday vs. Weekend & Category View-to-Tx"
    }
  ],
  "dataAnalyticsDatasetOverview": {
    "dataSource": "Retail E-Commerce Event Logs, Category Tree & Item Property Snapshots (events.csv, category_tree.csv, item_properties_part1/2.csv)",
    "dataPeriod": "May 3, 2015 – September 18, 2015 (UTC, 139 Calendar Days)",
    "recordsCount": "2,755,641 Cleaned Events (1,761,675 Sessions; 20,275,902 Property Snapshots)",
    "variablesCount": "5 Raw Event Columns / 19 Enriched Event Columns / 21 Session Mart Columns",
    "description": "Clickstream behavioral logs capturing 1,407,580 unique visitors, 235,061 items, and 17,672 unique transactions, enriched with a 1,669-node category hierarchy and weekly item availability snapshots."
  },
  "dataAnalyticsDataPreparation": [
    {
      "step": "01",
      "title": "Exact Duplicate Removal & Type Enforcement",
      "description": "Removed 460 exact duplicate rows (366 add-to-cart, 94 view) from events.csv and coerced transactionid, categoryid, parentid, and available to nullable integer types.",
      "badge": "Deduplication"
    },
    {
      "step": "02",
      "title": "Deterministic Event Sequencing & Outlier Flagging",
      "description": "Sorted same-millisecond interactions by funnel order (view -> addtocart -> transaction) and flagged 417 extreme visitors (>= 100 events) for sensitivity testing without deletion.",
      "badge": "Quality Guard"
    },
    {
      "step": "03",
      "title": "Category Hierarchy & Point-in-Time Snapshot Join",
      "description": "Resolved 25 root categories and 5 hierarchy levels, then applied backward pd.merge_asof with earliest-snapshot backfill to map 90.73% of events while labeling 49,815 unmapped items.",
      "badge": "As-Of Enrichment"
    },
    {
      "step": "04",
      "title": "30-Minute Sessionization & Parquet Mart Materialization",
      "description": "Grouped visitor logs using a 1,800,000 ms inactivity threshold into 1,761,675 sessions and generated visitor, category, and daily Parquet marts with 100% volume reconciliation.",
      "badge": "Sessionization"
    }
  ],
  "analyticalMethodology": {
    "summary": "Combines multi-grain funnel accounting across event, session, and visitor levels with extreme-visitor sensitivity analysis, Chi-Square tests of independence, Mann-Whitney U comparisons, and Spearman rank correlations evaluated across 300,000 sampled sessions.",
    "methods": [
      {
        "name": "Multi-Grain Funnel & Sensitivity Analysis",
        "description": "Computes stage transition rates across events, 30-minute sessions, and visitors, then verifies directional stability by excluding 417 extreme visitors (>= 100 events).",
        "badge": "Funnel Accounting"
      },
      {
        "name": "Chi-Square Tests of Independence",
        "description": "Tests conversion differences across weekday vs. weekend sessions, top 10 root categories, and available (1) vs. unavailable (0) item snapshots.",
        "badge": "Contingency Test"
      },
      {
        "name": "Mann-Whitney U & Spearman Rank Correlation",
        "description": "Evaluates non-parametric differences in session duration and view counts between converting and non-converting sessions alongside monotonic correlation.",
        "badge": "Non-Parametric"
      },
      {
        "name": "Behavioral Segmentation & Time-to-Convert",
        "description": "Segments 1.41M visitors into five funnel tiers and computes quantile latency distributions from first view and first cart addition to transaction.",
        "badge": "Segmentation"
      }
    ]
  },
  "analysisWorkflow": {
    "summary": "Ten-stage reproducible workflow linking raw clickstream profiling, Parquet data marts, SciPy statistical validation, interactive dashboard delivery, and executive presentation.",
    "steps": [
      {
        "stepNumber": "01",
        "phase": "Business Understanding",
        "title": "Funnel KPI & Scope Definition",
        "description": "Defined seven core conversion, bounce, abandonment, and latency KPIs aligned with stakeholder questions."
      },
      {
        "stepNumber": "02",
        "phase": "Data Understanding",
        "title": "Multi-File Schema & Coverage Audit",
        "description": "Inspected 941.75 MB of raw CSV logs, taxonomy nodes, and weekly property snapshots."
      },
      {
        "stepNumber": "03",
        "phase": "Data Profiling",
        "title": "Completeness & Integrity Assessment",
        "description": "Detected 460 duplicates, 49,815 unmapped items, and extreme right-skewness across 1.41M visitors."
      },
      {
        "stepNumber": "04",
        "phase": "Data Cleaning",
        "title": "Deduplication & Outlier Flagging",
        "description": "Eliminated duplicate logs, standardized nullable IDs, and added boolean flags for sensitivity checks."
      },
      {
        "stepNumber": "05",
        "phase": "Data Transformation",
        "title": "Sessionization & As-Of Enrichment",
        "description": "Constructed 1.76M sessions, resolved 25 root categories, and built four analytical Parquet tables."
      },
      {
        "stepNumber": "06",
        "phase": "Exploratory Analysis",
        "title": "Distributions, Segments & Temporal Trends",
        "description": "Profiled bounce rates, basket sizes, time-to-convert quantiles, and UTC hourly traffic cycles."
      },
      {
        "stepNumber": "07",
        "phase": "Statistical Analysis",
        "title": "Hypothesis Testing & Sensitivity Checks",
        "description": "Executed Chi-Square, Mann-Whitney U, and Spearman tests confirming significance across all dimensions."
      },
      {
        "stepNumber": "08",
        "phase": "Data Visualization",
        "title": "Interactive Dark-Mode Web Dashboard",
        "description": "Built a FastAPI and Next.js analytics app with dynamic filters and full-page PNG exports."
      },
      {
        "stepNumber": "09",
        "phase": "Insight & Recommendations",
        "title": "Prioritized Growth & Catalog Roadmap",
        "description": "Synthesized five evidence-backed action items across availability, cart recovery, UX, and catalog hygiene."
      },
      {
        "stepNumber": "10",
        "phase": "Presentation",
        "title": "15-Slide Executive Deck Delivery",
        "description": "Compiled verified visual slides and exported PPTX and PDF deliverables for stakeholder review."
      }
    ]
  },
  "dataAnalyticsPresentationSlides": [
    {
      "slideNumber": 1,
      "title": "Cover: E-Commerce Funnel & Conversion Behavior Analysis",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide01.webp"
    },
    {
      "slideNumber": 2,
      "title": "Executive Summary",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide02.webp"
    },
    {
      "slideNumber": 3,
      "title": "Business Context & Problem Framing",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide03.webp"
    },
    {
      "slideNumber": 4,
      "title": "Business Objectives & Analytical Questions",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide04.webp"
    },
    {
      "slideNumber": 5,
      "title": "Dataset Overview & Scope",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide05.webp"
    },
    {
      "slideNumber": 6,
      "title": "Data Quality & Data Preparation",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide06.webp"
    },
    {
      "slideNumber": 7,
      "title": "Methodology & Analytical Approach",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide07.webp"
    },
    {
      "slideNumber": 8,
      "title": "Overall Funnel Performance Summary",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide08.webp"
    },
    {
      "slideNumber": 9,
      "title": "Key Finding I: Drop-Off & Stock Availability Impact",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide09.webp"
    },
    {
      "slideNumber": 10,
      "title": "Key Finding II: Visitor Segmentation & Session Depth",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide10.webp"
    },
    {
      "slideNumber": 11,
      "title": "Key Finding III: Temporal Patterns & Category Performance",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide11.webp"
    },
    {
      "slideNumber": 12,
      "title": "Business Insights & Strategic Implications",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide12.webp"
    },
    {
      "slideNumber": 13,
      "title": "Recommendations & Action Plan",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide13.webp"
    },
    {
      "slideNumber": 14,
      "title": "Conclusion & Next Steps",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide14.webp"
    },
    {
      "slideNumber": 15,
      "title": "Appendix: Statistical Tests Summary & Limitations",
      "imageUrl": "/images/projects/e_commerce_funnel_conversion/slide15.webp"
    }
  ],
  "dataAnalyticsKeyFindings": [
    {
      "metricValue": "97.50%",
      "metricLabel": "Pre-Cart Session Drop-Off",
      "title": "Funnel Leakage Concentrates Before Cart Addition",
      "description": "Only 2.50% of viewing sessions add an item to cart and 78.28% bounce after one event, whereas 32.55% of cart sessions convert to purchase.",
      "impactTag": "Funnel Bottleneck"
    },
    {
      "metricValue": "0.45%",
      "metricLabel": "Unavailable View-to-Cart",
      "title": "Unavailable Stock Exposure Slashes Cart Addition ~10x",
      "description": "36.74% of views (978,828) hit unavailable (0) items with 0.45% view-to-cart vs. 4.46% for available (1) items (Chi2 = 10,142.84, p < 0.0001).",
      "impactTag": "Inventory Friction"
    },
    {
      "metricValue": "40.98%",
      "metricLabel": "Repeat Converter Tx Share",
      "title": "Tiny Repeat Buyer Cohort Drives Over Two-Fifths of Orders",
      "description": "Just 1,063 repeat converters (0.08% of visitors) generate 9,203 of 22,457 transaction events, while 70.97% of visitors leave after one view.",
      "impactTag": "Buyer Retention"
    },
    {
      "metricValue": "4.41 min",
      "metricLabel": "Median Cart-to-Purchase",
      "title": "High-Intent Checkouts Complete Rapidly Despite 67.45% Abandonment",
      "description": "75% of converting sessions finish checkout within 9.03 minutes of cart addition, yet 27,146 cart abandoners leave 41,560 cart additions unpurchased.",
      "impactTag": "Checkout Velocity"
    },
    {
      "metricValue": "+40.4%",
      "metricLabel": "Weekday Conversion Lift",
      "title": "Weekday Sessions Substantially Outperform Weekends",
      "description": "Weekday session conversion reaches 0.87% (Wednesday peak 0.94%) compared with 0.62% on weekends (Saturday low 0.60%; Chi2 = 246.73, p < 0.0001).",
      "impactTag": "Temporal Pattern"
    },
    {
      "metricValue": "15.95%",
      "metricLabel": "11+ Views Conversion",
      "title": "Deeper Exploration & Root Category Efficiency Diverge Sharply",
      "description": "Conversion climbs from 0.28% (1 view) to 15.95% (11+ views), while Root 140 leads volume (33.54% share) and Root 1224 leads efficiency (1.91%).",
      "impactTag": "Engagement & Mix"
    }
  ],
  "recommendationsAndConclusion": {
    "recommendations": [
      {
        "title": "Down-Rank Unavailable SKUs & Show In-Stock Substitutes",
        "action": "Demote available = 0 items in search results and embed same-category in-stock alternatives (prioritizing Root 140 and 1600) to redirect 36.74% wasted views.",
        "priority": "HIGH"
      },
      {
        "title": "Deploy 15–30 Minute Cart Abandonment Recovery Triggers",
        "action": "Send automated cart reminders or conditional checkout nudges within 15–30 minutes after add-to-cart to capture the 27,146 cart abandoner segment.",
        "priority": "HIGH"
      },
      {
        "title": "Introduce Product-Page Bundling & Cross-Sell Modules",
        "action": "Add complementary item bundles on product and cart pages to lift multi-view exploration and expand basket size beyond 85.04% single-item orders.",
        "priority": "MEDIUM"
      },
      {
        "title": "Test Weekend Promotions & Replicate Root 1224 UX",
        "action": "Launch Friday–Sunday conditional free-shipping tests to close the 0.62% weekend gap and apply Root 1224 catalog standards to lagging categories.",
        "priority": "MEDIUM"
      },
      {
        "title": "Audit Unmapped Catalog Items & Instrument Price Telemetry",
        "action": "Backfill category and stock metadata for 49,815 unmapped items (254.3k views) and add native session IDs, SKU prices, and real-time inventory events.",
        "priority": "STRATEGIC"
      }
    ],
    "conclusion": "E-commerce conversion bottlenecks stem primarily from pre-cart discovery friction and unavailable item exposure rather than checkout failure. Prioritizing in-stock substitution, rapid cart recovery, guided cross-sell, and catalog telemetry fixes establishes a scalable foundation for measurable conversion growth."
  },
  "dataAnalyticsSupportingFiles": [
    {
      "name": "E-Commerce Funnel Analysis.pptx",
      "format": "PPTX"
    },
    {
      "name": "E-Commerce Funnel Analysis.pdf",
      "format": "PDF"
    },
    {
      "name": "dashboard_full-page.png",
      "format": "PNG"
    },
    {
      "name": "01_profile_data.py",
      "format": "PY"
    },
    {
      "name": "02_clean_and_transform.py",
      "format": "PY"
    },
    {
      "name": "03_eda_and_analysis.py",
      "format": "PY"
    },
    {
      "name": "analysis_results.json",
      "format": "JSON"
    },
    {
      "name": "07. Data Analysis.md",
      "format": "MD"
    },
    {
      "name": "09. Business Insights & Recommendations.md",
      "format": "MD"
    }
  ]
}
```
