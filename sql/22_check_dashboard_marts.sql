SELECT 'mart_weekly_demand' AS table_name, COUNT(*) AS total_rows
FROM mart_weekly_demand

UNION ALL

SELECT 'mart_category_demand', COUNT(*)
FROM mart_category_demand

UNION ALL

SELECT 'mart_cuisine_demand', COUNT(*)
FROM mart_cuisine_demand

UNION ALL

SELECT 'mart_center_demand', COUNT(*)
FROM mart_center_demand

UNION ALL

SELECT 'mart_promotion_impact', COUNT(*)
FROM mart_promotion_impact

UNION ALL

SELECT 'mart_discount_analysis', COUNT(*)
FROM mart_discount_analysis

UNION ALL

SELECT 'mart_top_ingredients', COUNT(*)
FROM mart_top_ingredients

UNION ALL

SELECT 'mart_nutrition_summary', COUNT(*)
FROM mart_nutrition_summary;