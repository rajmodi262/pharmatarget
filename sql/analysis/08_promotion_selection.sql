-- Q: Do prescribers who get brand meals gain share -- or were they already gaining before the meal?
-- Skills: joins, a naive comparison checked against the pre-period. This is the trap the causal module exists for.
-- Finding: Meal recipients gained LESS share than non-recipients in both years, before and after the meal. Reps call on high-share prescribers with less room to grow, and return to ones they are losing. This raw comparison is confounded either way, which is why the causal module controls for prior trend.
WITH p AS (
    SELECT npi, coalesce(pay_food_count_focus, 0) > 0 AS got_brand_meal_2023
    FROM pay
    WHERE year = 2023
)
SELECT coalesce(p.got_brand_meal_2023, false)                                    AS got_brand_meal_2023,
       count(DISTINCT h.npi)                                                     AS prescribers,
       round(100.0 * avg(h.brand_share_delta) FILTER (WHERE h.year = 2023), 2)   AS share_change_2022_23_pts,
       round(100.0 * avg(h.brand_share_delta) FILTER (WHERE h.year = 2024), 2)   AS share_change_2023_24_pts
FROM hcp h LEFT JOIN p USING (npi)
WHERE h.year IN (2023, 2024) AND h.class_fills >= 20 AND h.class_fills_prior >= 20
GROUP BY 1
ORDER BY 1;
