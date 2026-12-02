-- CEK STRUKTUR SELURUH TABEL CLEAN

SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name IN (
      'clean_food_demand',
      'clean_food_recipes',
      'clean_usda_foods',
      'clean_usda_nutrients'
  )
ORDER BY table_name, ordinal_position;