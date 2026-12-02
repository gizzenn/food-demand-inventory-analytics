-- CLEAN FOOD RECIPES

DROP TABLE IF EXISTS clean_food_recipes;

CREATE TABLE clean_food_recipes AS
SELECT
    recipe_id::BIGINT AS recipe_id,
    TRIM(name) AS name,
    NULLIF(TRIM(description), '') AS description,
    TRIM(ingredients) AS ingredients,
    NULLIF(TRIM(steps), '') AS steps
FROM stg_food_recipes
WHERE recipe_id IS NOT NULL
  AND TRIM(recipe_id) <> ''
  AND name IS NOT NULL
  AND TRIM(name) <> ''
  AND ingredients IS NOT NULL
  AND TRIM(ingredients) <> '';

-- VALIDASI JUMLAH DATA

SELECT COUNT(*) AS total_data
FROM clean_food_recipes;

-- VALIDASI MISSING VALUES

SELECT
    COUNT(*) FILTER (WHERE recipe_id IS NULL) AS recipe_id_kosong,
    COUNT(*) FILTER (WHERE name IS NULL) AS name_kosong,
    COUNT(*) FILTER (WHERE ingredients IS NULL) AS ingredients_kosong,
    COUNT(*) FILTER (WHERE steps IS NULL) AS steps_kosong
FROM clean_food_recipes;

-- VALIDASI DUPLIKASI ID

SELECT
    COUNT(*) AS total_data,
    COUNT(DISTINCT recipe_id) AS total_recipe_unik,
    COUNT(*) - COUNT(DISTINCT recipe_id) AS jumlah_duplikat
FROM clean_food_recipes;