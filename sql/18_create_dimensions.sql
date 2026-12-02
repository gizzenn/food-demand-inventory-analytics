-- =========================================
-- 1. DIMENSION WEEK
-- =========================================

DROP TABLE IF EXISTS dim_week CASCADE;

CREATE TABLE dim_week AS
SELECT DISTINCT
    week AS week_key
FROM clean_food_demand;

ALTER TABLE dim_week
ADD PRIMARY KEY (week_key);


-- =========================================
-- 2. DIMENSION CENTER
-- =========================================

DROP TABLE IF EXISTS dim_center CASCADE;

CREATE TABLE dim_center AS
SELECT DISTINCT
    center_id AS center_key,
    city_code,
    region_code,
    center_type,
    op_area
FROM clean_food_demand;

ALTER TABLE dim_center
ADD PRIMARY KEY (center_key);


-- =========================================
-- 3. DIMENSION MEAL
-- =========================================

DROP TABLE IF EXISTS dim_meal CASCADE;

CREATE TABLE dim_meal AS
SELECT DISTINCT
    meal_id AS meal_key,
    category,
    cuisine
FROM clean_food_demand;

ALTER TABLE dim_meal
ADD PRIMARY KEY (meal_key);


-- =========================================
-- VALIDASI DIMENSION TABLES
-- =========================================

SELECT 'dim_week' AS nama_tabel, COUNT(*) AS jumlah_data
FROM dim_week

UNION ALL

SELECT 'dim_center', COUNT(*)
FROM dim_center

UNION ALL

SELECT 'dim_meal', COUNT(*)
FROM dim_meal;