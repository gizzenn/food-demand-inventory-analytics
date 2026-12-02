SELECT
    week,
    center_id,
    meal_id,
    COUNT(*) AS jumlah_duplikat
FROM stg_food_demand
GROUP BY
    week,
    center_id,
    meal_id
HAVING COUNT(*) > 1
ORDER BY jumlah_duplikat DESC;