SELECT
    table_name,
    column_name,
    data_type,
    ordinal_position
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name IN (
    'stg_food_demand',
    'stg_food_recipes',
    'stg_usda_foods',
    'stg_usda_nutrients'
)
ORDER BY table_name, ordinal_position;