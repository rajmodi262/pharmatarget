-- Q: How big is the DOAC class in Medicare Part D, and is the brand gaining or losing share?
-- Skills: aggregation, ratio of sums (not average of ratios), LAG over years.
-- Finding: The class grows 5-8% a year and the modelled molecule gains about 4 share points a year on top of it. The charter's 'flat share' client is fictional; in the real data the question that survives is where the next points come from at the same cost.
WITH yearly AS (
    SELECT year,
           count(*) FILTER (WHERE class_fills > 0) AS class_writers,
           sum(class_fills)                        AS class_fills,
           sum(brand_fills)                        AS brand_fills
    FROM hcp
    GROUP BY year
)
SELECT year,
       class_writers,
       round(class_fills / 1e6, 2)                                   AS class_fills_m,
       round(100.0 * brand_fills / class_fills, 2)                   AS brand_share_pct,
       round(100.0 * (class_fills / lag(class_fills) OVER w - 1), 1) AS class_growth_pct,
       round(100.0 * (brand_fills / class_fills
             - lag(brand_fills / class_fills) OVER w), 2)            AS share_change_pts
FROM yearly
WINDOW w AS (ORDER BY year)
ORDER BY year;
