-- Q: Where do 2022's prescribers end up in 2024? Retention, growth and churn by cohort.
-- Skills: self-join across years, CASE segmentation, a transition matrix.
-- Finding: Over two years, brand-majority prescribers mostly stay; brand-minority prescribers split almost evenly between staying and converting to majority -- that conversion pool is the targeting prize. About one in six leave the class (retire, move, or stop writing DOACs).
WITH seg AS (
    SELECT npi, year,
           CASE WHEN coalesce(class_fills, 0) = 0     THEN 'out of class'
                WHEN brand_fills = 0                  THEN 'class only'
                WHEN brand_fills / class_fills < 0.5  THEN 'brand minority'
                ELSE                                       'brand majority' END AS seg
    FROM hcp
    WHERE year IN (2022, 2024)
),
t AS (
    SELECT a.seg AS seg_2022, coalesce(b.seg, 'not in 2024 file') AS seg_2024
    FROM seg a LEFT JOIN seg b ON a.npi = b.npi AND b.year = 2024
    WHERE a.year = 2022 AND a.seg <> 'out of class'
)
SELECT seg_2022, seg_2024, count(*) AS prescribers,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY seg_2022), 1) AS pct_of_cohort
FROM t
GROUP BY seg_2022, seg_2024
ORDER BY seg_2022, prescribers DESC;
