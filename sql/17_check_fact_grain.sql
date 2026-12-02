-- CEK DUPLIKASI GRAIN FOOD DEMAND

SELECT
    COUNT(*) AS total_data,
    COUNT(DISTINCT (week, center_id, meal_id))
        AS total_kombinasi_unik,
    COUNT(*) -
    COUNT(DISTINCT (week, center_id, meal_id))
        AS jumlah_duplikat
FROM clean_food_demand;

-- CEK ID YANG DUPLIKAT

SELECT
    id,
    COUNT(*) AS jumlah
FROM clean_food_demand
GROUP BY id
HAVING COUNT(*) > 1
ORDER BY jumlah DESC
LIMIT 20;

-- CEK DISTRIBUSI TRAIN DAN TEST

SELECT
    data_split,
    COUNT(*) AS jumlah_data,
    COUNT(num_orders) AS jumlah_orders_terisi
FROM clean_food_demand
GROUP BY data_split
ORDER BY data_split;