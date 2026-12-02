SELECT
    COUNT(*) FILTER (
        WHERE week !~ '^[0-9]+$'
    ) AS week_tidak_valid,

    COUNT(*) FILTER (
        WHERE center_id !~ '^[0-9]+$'
    ) AS center_id_tidak_valid,

    COUNT(*) FILTER (
        WHERE meal_id !~ '^[0-9]+$'
    ) AS meal_id_tidak_valid,

    COUNT(*) FILTER (
        WHERE checkout_price !~ '^[0-9]+(\.[0-9]+)?$'
    ) AS checkout_price_tidak_valid,

    COUNT(*) FILTER (
        WHERE base_price !~ '^[0-9]+(\.[0-9]+)?$'
    ) AS base_price_tidak_valid,

    COUNT(*) FILTER (
        WHERE num_orders IS NOT NULL
        AND num_orders !~ '^[0-9]+(\.0+)?$'
    ) AS num_orders_tidak_valid

FROM stg_food_demand;