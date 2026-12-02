SELECT
    recipe_id,
    name,
    ingredients,
    steps
FROM stg_food_recipes
WHERE steps IS NULL;

SELECT
    COUNT(*) AS total_data,
    COUNT(DISTINCT recipe_id) AS total_recipe_unik,
    COUNT(*) - COUNT(DISTINCT recipe_id) AS jumlah_duplikat
FROM stg_food_recipes;

SELECT
    COUNT(*) FILTER (WHERE recipe_id IS NULL) AS recipe_id_kosong,
    COUNT(*) FILTER (WHERE name IS NULL) AS name_kosong,
    COUNT(*) FILTER (WHERE ingredients IS NULL) AS ingredients_kosong,
    COUNT(*) FILTER (WHERE steps IS NULL) AS steps_kosong
FROM stg_food_recipes;