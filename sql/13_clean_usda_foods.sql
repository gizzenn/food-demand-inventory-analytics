-- CLEAN USDA FOODS

DROP TABLE IF EXISTS clean_usda_foods;

CREATE TABLE clean_usda_foods AS
SELECT
    fdc_id::BIGINT AS fdc_id,
    TRIM(description) AS description,
    TRIM(data_type) AS data_type,
    NULLIF(TRIM(publication_date), '')::DATE AS publication_date
FROM stg_usda_foods
WHERE fdc_id IS NOT NULL
  AND TRIM(fdc_id) <> ''
  AND description IS NOT NULL
  AND TRIM(description) <> '';

-- VALIDASI JUMLAH DATA

SELECT COUNT(*) AS total_data
FROM clean_usda_foods;

-- VALIDASI MISSING VALUES

SELECT
    COUNT(*) FILTER (WHERE fdc_id IS NULL) AS fdc_id_kosong,
    COUNT(*) FILTER (WHERE description IS NULL) AS description_kosong,
    COUNT(*) FILTER (WHERE data_type IS NULL) AS data_type_kosong,
    COUNT(*) FILTER (WHERE publication_date IS NULL) AS publication_date_kosong
FROM clean_usda_foods;

-- VALIDASI DUPLIKASI FDC ID

SELECT
    COUNT(*) AS total_data,
    COUNT(DISTINCT fdc_id) AS total_fdc_id_unik,
    COUNT(*) - COUNT(DISTINCT fdc_id) AS jumlah_duplikat
FROM clean_usda_foods;