-- =========================================
-- 1. DIMENSION RECIPE
-- =========================================

DROP TABLE IF EXISTS dim_recipe CASCADE;

CREATE TABLE dim_recipe AS
SELECT
    recipe_id AS recipe_key,
    name,
    description,
    ingredients,
    steps
FROM clean_food_recipes;

ALTER TABLE dim_recipe
ADD PRIMARY KEY (recipe_key);


-- =========================================
-- 2. DIMENSION USDA FOOD
-- =========================================

DROP TABLE IF EXISTS dim_usda_food CASCADE;

CREATE TABLE dim_usda_food AS
SELECT
    fdc_id AS food_key,
    description,
    data_type,
    publication_date
FROM clean_usda_foods;

ALTER TABLE dim_usda_food
ADD PRIMARY KEY (food_key);


-- =========================================
-- 3. FACT USDA NUTRIENT
-- =========================================

DROP TABLE IF EXISTS fact_usda_nutrient;

CREATE TABLE fact_usda_nutrient AS
SELECT
    ROW_NUMBER() OVER (
        ORDER BY fdc_id, nutrient_name, unit_name
    ) AS nutrient_key,

    fdc_id AS food_key,
    nutrient_number,
    nutrient_name,
    unit_name,
    amount

FROM clean_usda_nutrients;

ALTER TABLE fact_usda_nutrient
ADD PRIMARY KEY (nutrient_key);

ALTER TABLE fact_usda_nutrient
ADD CONSTRAINT fk_nutrient_food
FOREIGN KEY (food_key)
REFERENCES dim_usda_food(food_key);


-- =========================================
-- VALIDASI JUMLAH DATA
-- =========================================

SELECT 'dim_recipe' AS nama_tabel, COUNT(*) AS jumlah_data
FROM dim_recipe

UNION ALL

SELECT 'dim_usda_food', COUNT(*)
FROM dim_usda_food

UNION ALL

SELECT 'fact_usda_nutrient', COUNT(*)
FROM fact_usda_nutrient;


-- =========================================
-- VALIDASI RELASI USDA
-- =========================================

SELECT COUNT(*) AS food_id_tidak_ditemukan
FROM fact_usda_nutrient n
LEFT JOIN dim_usda_food f
    ON n.food_key = f.food_key
WHERE f.food_key IS NULL;