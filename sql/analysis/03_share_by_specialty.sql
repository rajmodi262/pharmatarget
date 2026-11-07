-- Q: Which specialties carry the brand, and where is share moving?
-- Skills: conditional aggregation, pivoting years into columns, window share of total.
-- Finding: Cardiology writes the most and has the highest share, but gains slowest of the big four; primary care and internal medicine start lower and gain fastest. The headroom is outside cardiology.
WITH s AS (
    SELECT specialty_group,
           sum(class_fills) FILTER (WHERE year = 2022) AS c22,
           sum(brand_fills) FILTER (WHERE year = 2022) AS b22,
           sum(class_fills) FILTER (WHERE year = 2024) AS c24,
           sum(brand_fills) FILTER (WHERE year = 2024) AS b24
    FROM hcp
    GROUP BY specialty_group
    HAVING sum(class_fills) FILTER (WHERE year = 2024) > 0
)
SELECT specialty_group,
       round(c24)                                   AS class_fills_2024,
       round(100.0 * c24 / sum(c24) OVER (), 1)     AS pct_of_class,
       round(100.0 * b22 / c22, 1)                  AS share_2022,
       round(100.0 * b24 / c24, 1)                  AS share_2024,
       round(100.0 * (b24 / c24 - b22 / c22), 1)    AS change_pts
FROM s
ORDER BY class_fills_2024 DESC;
