SELECT 'stg_food_demand' AS nama_tabel, COUNT(*) AS jumlah_data
FROM stg_food_demand

UNION ALL

SELECT 'stg_food_recipes', COUNT(*)
FROM stg_food_recipes

UNION ALL

SELECT 'stg_usda_foods', COUNT(*)
FROM stg_usda_foods

UNION ALL

SELECT 'stg_usda_nutrients', COUNT(*)
FROM stg_usda_nutrients;