-- SQL Query Templates for Power Query Connections
-- Use these queries when setting up Excel database connections

-- ============================================================
-- Facts_Queries Sheet Connection
-- ============================================================
-- This query returns data in the format matching Facts_Queries sheet
SELECT 
    ticker,
    company_name,
    sector,
    quarter || ' ' || metric_name AS quarter_metric,
    metric_value AS value,
    scrape_timestamp
FROM quarterly_data
ORDER BY ticker, quarter, metric_name;

-- Or use the pre-created view:
SELECT * FROM view_facts_queries;

-- ============================================================
-- Sector Sheet Queries (Filter by Sector)
-- ============================================================

-- IT Sector Sheet
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE sector = 'IT'
ORDER BY ticker, quarter,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END;

-- Banking Sector Sheet (replace 'IT' with 'Banking')
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE sector = 'Banking'
ORDER BY ticker, quarter,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END;

-- Energy Sector Sheet
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE sector = 'Energy'
ORDER BY ticker, quarter,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END;

-- FMCG Sector Sheet
SELECT 
    ticker,
    company_name,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE sector = 'FMCG'
ORDER BY ticker, quarter,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END;

-- ============================================================
-- Company-Specific Query (for single company in sector sheet)
-- ============================================================
-- Use this for populating a specific company's data in sector sheet
SELECT 
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE ticker = 'TCS' AND sector = 'IT'
ORDER BY quarter,
    CASE metric_name
        WHEN 'Sales' THEN 1
        WHEN 'Sales Growth(YoY) %' THEN 2
        WHEN 'Sales Growth(QoQ) %' THEN 3
        WHEN 'Expenses' THEN 4
        WHEN 'Operating Profit' THEN 5
        WHEN 'OPM %' THEN 6
        WHEN 'Other Income' THEN 7
        WHEN 'Interest' THEN 8
        WHEN 'Depreciation' THEN 9
        WHEN 'Profit before tax' THEN 10
        WHEN 'Tax %' THEN 11
        WHEN 'Net Profit' THEN 12
        WHEN 'EPS in Rs' THEN 13
        WHEN 'EPS Growth(YoY) %' THEN 14
        WHEN 'EPS Growth(QoQ) %' THEN 15
        ELSE 99
    END;

-- ============================================================
-- Latest Quarters Only (for performance)
-- ============================================================
-- Get only the latest 4 quarters
SELECT 
    ticker,
    company_name,
    sector,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE quarter IN (
    SELECT DISTINCT quarter 
    FROM quarterly_data 
    ORDER BY quarter DESC 
    LIMIT 4
)
ORDER BY ticker, quarter, metric_name;

-- ============================================================
-- Dashboard Query (BUY/SELL Signals)
-- ============================================================
-- This can be used for dashboard calculations
SELECT 
    ticker,
    company_name,
    sector,
    quarter,
    metric_name,
    metric_value
FROM quarterly_data
WHERE metric_name IN ('Sales Growth(YoY) %', 'EPS Growth(YoY) %')
ORDER BY ticker, quarter DESC
LIMIT 100;

