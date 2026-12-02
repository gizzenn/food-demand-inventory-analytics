-- Struktur tabel mart
SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name IN (
    'dim_week',
    'mart_weekly_demand',
    'mart_category_demand',
    'mart_cuisine_demand',
    'mart_center_demand',
    'mart_promotion_impact',
    'mart_discount_analysis',
    'mart_top_ingredients',
    'mart_nutrition_summary'
)
ORDER BY table_name, ordinal_position;


-- Contoh data minggu
SELECT *
FROM dim_week
LIMIT 5;


-- Contoh data permintaan mingguan
SELECT *
FROM mart_weekly_demand
LIMIT 5;


-- Contoh data nutrisi
SELECT *
FROM mart_nutrition_summary
LIMIT 10;