SELECT
    COUNT(*) AS total_data,
    COUNT(*) FILTER (WHERE num_orders IS NULL) AS num_orders_kosong,
    COUNT(*) FILTER (WHERE checkout_price IS NULL) AS checkout_price_kosong,
    COUNT(*) FILTER (WHERE base_price IS NULL) AS base_price_kosong,
    COUNT(*) FILTER (WHERE center_id IS NULL) AS center_id_kosong,
    COUNT(*) FILTER (WHERE meal_id IS NULL) AS meal_id_kosong
FROM stg_food_demand;