-- ============================================
-- CLEAN FOOD DEMAND
-- ============================================

DROP TABLE IF EXISTS clean_food_demand;

CREATE TABLE clean_food_demand AS
SELECT
    id::INTEGER AS id,
    week::INTEGER AS week,
    center_id::INTEGER AS center_id,
    meal_id::INTEGER AS meal_id,

    checkout_price::NUMERIC(12,4) AS checkout_price,
    base_price::NUMERIC(12,4) AS base_price,

    emailer_for_promotion::INTEGER AS emailer_for_promotion,
    homepage_featured::INTEGER AS homepage_featured,

    NULLIF(TRIM(num_orders), '')::NUMERIC::INTEGER AS num_orders,

    TRIM(category)::VARCHAR(100) AS category,
    TRIM(cuisine)::VARCHAR(50) AS cuisine,

    city_code::INTEGER AS city_code,
    region_code::INTEGER AS region_code,

    TRIM(center_type)::VARCHAR(20) AS center_type,
    op_area::NUMERIC(8,2) AS op_area,

    TRIM(data_split)::VARCHAR(10) AS data_split

FROM stg_food_demand;

-- ============================================
-- VERIFIKASI HASIL
-- ============================================

SELECT COUNT(*) AS total_data
FROM clean_food_demand;

SELECT
    data_split,
    COUNT(*) AS jumlah_data,
    COUNT(num_orders) AS jumlah_num_orders_terisi
FROM clean_food_demand
GROUP BY data_split
ORDER BY data_split;

SELECT
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name = 'clean_food_demand'
ORDER BY ordinal_position;