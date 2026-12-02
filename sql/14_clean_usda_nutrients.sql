-- CLEAN USDA NUTRIENTS

DROP TABLE IF EXISTS clean_usda_nutrients;

CREATE TABLE clean_usda_nutrients AS
SELECT
    fdc_id::BIGINT AS fdc_id,
    TRIM(food_description) AS food_description,
    NULLIF(TRIM(nutrient_number), '') AS nutrient_number,
    TRIM(nutrient_name) AS nutrient_name,
    TRIM(unit_name) AS unit_name,
    amount::NUMERIC(18,6) AS amount
FROM stg_usda_nutrients
WHERE fdc_id IS NOT NULL
  AND TRIM(fdc_id) <> ''
  AND food_description IS NOT NULL
  AND TRIM(food_description) <> ''
  AND nutrient_name IS NOT NULL
  AND TRIM(nutrient_name) <> ''
  AND amount IS NOT NULL
  AND TRIM(amount) <> '';

-- VALIDASI JUMLAH DATA

SELECT COUNT(*) AS total_data
FROM clean_usda_nutrients;

-- VALIDASI MISSING VALUES

SELECT
    COUNT(*) FILTER (WHERE fdc_id IS NULL) AS fdc_id_kosong,
    COUNT(*) FILTER (WHERE food_description IS NULL) AS description_kosong,
    COUNT(*) FILTER (WHERE nutrient_name IS NULL) AS nutrient_name_kosong,
    COUNT(*) FILTER (WHERE unit_name IS NULL) AS unit_name_kosong,
    COUNT(*) FILTER (WHERE amount IS NULL) AS amount_kosong
FROM clean_usda_nutrients;

-- VALIDASI DUPLIKASI DATA NUTRISI

SELECT
    COUNT(*) AS total_data,
    COUNT(DISTINCT (fdc_id, nutrient_name, unit_name))
        AS total_nutrient_unik,
    COUNT(*) - COUNT(DISTINCT (fdc_id, nutrient_name, unit_name))
        AS jumlah_duplikat
FROM clean_usda_nutrients;

-- CEK NUTRIENT NUMBER YANG NULL

SELECT COUNT(*) AS nutrient_number_null
FROM clean_usda_nutrients
WHERE nutrient_number IS NULL;