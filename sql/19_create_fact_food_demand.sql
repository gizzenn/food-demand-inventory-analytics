-- =========================================
-- CREATE FACT FOOD DEMAND
-- =========================================

DROP TABLE IF EXISTS fact_food_demand;

CREATE TABLE fact_food_demand AS
SELECT
    d.id AS demand_key,
    w.week_key,
    c.center_key,
    m.meal_key,

    d.checkout_price,
    d.base_price,
    d.emailer_for_promotion,
    d.homepage_featured,
    d.num_orders,
    d.data_split

FROM clean_food_demand d

JOIN dim_week w
    ON d.week = w.week_key

JOIN dim_center c
    ON d.center_id = c.center_key

JOIN dim_meal m
    ON d.meal_id = m.meal_key;


-- PRIMARY KEY

ALTER TABLE fact_food_demand
ADD PRIMARY KEY (demand_key);


-- FOREIGN KEY

ALTER TABLE fact_food_demand
ADD CONSTRAINT fk_fact_week
FOREIGN KEY (week_key)
REFERENCES dim_week(week_key);

ALTER TABLE fact_food_demand
ADD CONSTRAINT fk_fact_center
FOREIGN KEY (center_key)
REFERENCES dim_center(center_key);

ALTER TABLE fact_food_demand
ADD CONSTRAINT fk_fact_meal
FOREIGN KEY (meal_key)
REFERENCES dim_meal(meal_key);


-- =========================================
-- VALIDASI FACT TABLE
-- =========================================

SELECT COUNT(*) AS total_fact_data
FROM fact_food_demand;


-- DISTRIBUSI TRAIN DAN TEST

SELECT
    data_split,
    COUNT(*) AS jumlah_data,
    COUNT(num_orders) AS orders_terisi
FROM fact_food_demand
GROUP BY data_split
ORDER BY data_split;


-- CEK MISSING FOREIGN KEY

SELECT
    COUNT(*) FILTER (WHERE week_key IS NULL) AS week_kosong,
    COUNT(*) FILTER (WHERE center_key IS NULL) AS center_kosong,
    COUNT(*) FILTER (WHERE meal_key IS NULL) AS meal_kosong
FROM fact_food_demand;