-- Q: Which regions under-index on brand share against the national average?
-- Skills: RANK, an index against a weighted national average (100 = national).
-- Finding: The West (index ~91) and Midwest (~94) under-index the national share; the South and Northeast over-index. Regional headroom is real but smaller than prescriber-level headroom.
WITH r AS (
    SELECT region,
           sum(class_fills)                    AS class_fills,
           sum(brand_fills)                    AS brand_fills
    FROM hcp
    WHERE year = 2024 AND region IS NOT NULL
    GROUP BY region
)
SELECT region,
       round(class_fills / 1e6, 2)                                        AS class_fills_m,
       round(100.0 * brand_fills / class_fills, 1)                        AS brand_share_pct,
       round(100.0 * (brand_fills / class_fills)
             / (sum(brand_fills) OVER () / sum(class_fills) OVER ()))     AS share_index,
       rank() OVER (ORDER BY brand_fills / class_fills DESC)              AS share_rank
FROM r
ORDER BY share_index;
