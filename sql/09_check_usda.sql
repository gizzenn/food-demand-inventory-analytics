-- ============================================
-- 1. VALIDASI USDA FOODS
-- ============================================

-- Pemeriksaan data kosong
SELECT
    COUNT(*) AS total_data,
    COUNT(*) FILTER (WHERE fdc_id IS NULL) AS fdc_id_kosong,
    COUNT(*) FILTER (WHERE description IS NULL) AS description_kosong,
    COUNT(*) FILTER (WHERE data_type IS NULL) AS data_type_kosong,
    COUNT(*) FILTER (WHERE publication_date IS NULL) AS publication_date_kosong
FROM stg_usda_foods;

-- Pemeriksaan duplikasi FDC ID
SELECT
    COUNT(*) AS total_data,
    COUNT(DISTINCT fdc_id) AS total_fdc_id_unik,
    COUNT(*) - COUNT(DISTINCT fdc_id) AS jumlah_duplikat
FROM stg_usda_foods;


-- ============================================
-- 2. VALIDASI USDA NUTRIENTS
-- ============================================

-- Pemeriksaan data kosong
SELECT
    COUNT(*) AS total_data,
    COUNT(*) FILTER (WHERE fdc_id IS NULL) AS fdc_id_kosong,
    COUNT(*) FILTER (WHERE food_description IS NULL) AS food_description_kosong,
    COUNT(*) FILTER (WHERE nutrient_number IS NULL) AS nutrient_number_kosong,
    COUNT(*) FILTER (WHERE nutrient_name IS NULL) AS nutrient_name_kosong,
    COUNT(*) FILTER (WHERE unit_name IS NULL) AS unit_name_kosong,
    COUNT(*) FILTER (WHERE amount IS NULL) AS amount_kosong
FROM stg_usda_nutrients;

-- Pemeriksaan string kosong
SELECT
    COUNT(*) FILTER (
        WHERE NULLIF(TRIM(unit_name), '') IS NULL
    ) AS unit_name_kosong_total
FROM stg_usda_nutrients;

-- Pemeriksaan duplikasi berdasarkan FDC ID dan nomor nutrien
SELECT
    fdc_id,
    nutrient_number,
    COUNT(*) AS jumlah
FROM stg_usda_nutrients
WHERE nutrient_number IS NOT NULL
GROUP BY fdc_id, nutrient_number
HAVING COUNT(*) > 1
ORDER BY jumlah DESC
LIMIT 20;

-- Pemeriksaan duplikasi berdasarkan nama dan satuan nutrien
SELECT
    fdc_id,
    nutrient_name,
    unit_name,
    COUNT(*) AS jumlah
FROM stg_usda_nutrients
GROUP BY fdc_id, nutrient_name, unit_name
HAVING COUNT(*) > 1
ORDER BY jumlah DESC
LIMIT 20;

-- Pemeriksaan nutrien tanpa nomor nutrien
SELECT
    fdc_id,
    food_description,
    nutrient_name,
    unit_name,
    amount
FROM stg_usda_nutrients
WHERE nutrient_number IS NULL
LIMIT 15;

-- Pemeriksaan data tanpa unit
SELECT
    fdc_id,
    food_description,
    nutrient_name,
    nutrient_number,
    unit_name,
    amount
FROM stg_usda_nutrients
WHERE NULLIF(TRIM(unit_name), '') IS NULL
LIMIT 35;

SELECT
    COUNT(*) FILTER (
        WHERE unit_name IS NULL
    ) AS unit_null,

    COUNT(*) FILTER (
        WHERE TRIM(unit_name) = ''
    ) AS unit_string_kosong,

    COUNT(*) FILTER (
        WHERE NULLIF(TRIM(unit_name), '') IS NULL
    ) AS total_unit_kosong
FROM stg_usda_nutrients;

SELECT
    COUNT(*) AS total_data,
    COUNT(unit_name) AS unit_terisi
FROM stg_usda_nutrients;