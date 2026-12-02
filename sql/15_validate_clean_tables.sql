-- VALIDASI JUMLAH SELURUH TABEL CLEAN

SELECT 'clean_food_demand' AS nama_tabel,
       COUNT(*) AS jumlah_data
FROM clean_food_demand

UNION ALL

SELECT 'clean_food_recipes',
       COUNT(*)
FROM clean_food_recipes

UNION ALL

SELECT 'clean_usda_foods',
       COUNT(*)
FROM clean_usda_foods

UNION ALL

SELECT 'clean_usda_nutrients',
       COUNT(*)
FROM clean_usda_nutrients;

-- CEK FDC ID NUTRIENTS YANG TIDAK ADA DI USDA FOODS

SELECT COUNT(*) AS fdc_id_tidak_ditemukan
FROM clean_usda_nutrients n
LEFT JOIN clean_usda_foods f
    ON n.fdc_id = f.fdc_id
WHERE f.fdc_id IS NULL;