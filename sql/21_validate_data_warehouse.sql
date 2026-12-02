SELECT 'dim_week' AS nama_tabel, COUNT(*) AS jumlah_data
FROM dim_week

UNION ALL
SELECT 'dim_center', COUNT(*) FROM dim_center

UNION ALL
SELECT 'dim_meal', COUNT(*) FROM dim_meal

UNION ALL
SELECT 'fact_food_demand', COUNT(*) FROM fact_food_demand

UNION ALL
SELECT 'dim_recipe', COUNT(*) FROM dim_recipe

UNION ALL
SELECT 'dim_usda_food', COUNT(*) FROM dim_usda_food

UNION ALL
SELECT 'fact_usda_nutrient', COUNT(*) FROM fact_usda_nutrient;

SELECT
    tc.table_name,
    tc.constraint_name,
    tc.constraint_type
FROM information_schema.table_constraints tc
WHERE tc.table_schema = 'public'
  AND tc.constraint_type = 'PRIMARY KEY'
  AND tc.table_name IN (
      'dim_week',
      'dim_center',
      'dim_meal',
      'fact_food_demand',
      'dim_recipe',
      'dim_usda_food',
      'fact_usda_nutrient'
  )
ORDER BY tc.table_name;

SELECT
    tc.table_name,
    kcu.column_name,
    ccu.table_name AS tabel_referensi,
    ccu.column_name AS kolom_referensi
FROM information_schema.table_constraints tc
JOIN information_schema.key_column_usage kcu
    ON tc.constraint_name = kcu.constraint_name
   AND tc.constraint_schema = kcu.constraint_schema
JOIN information_schema.constraint_column_usage ccu
    ON tc.constraint_name = ccu.constraint_name
   AND tc.constraint_schema = ccu.constraint_schema
WHERE tc.constraint_type = 'FOREIGN KEY'
  AND tc.table_schema = 'public'
ORDER BY tc.table_name;