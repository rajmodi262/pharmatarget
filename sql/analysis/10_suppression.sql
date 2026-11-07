-- Q: How much of the data is hidden by CMS small-cell suppression, and for whom?
-- Skills: NTILE banding, data-quality profiling before any modelling.
-- Finding: Suppression hides most of a small prescriber's claim rows but little of a large one's, so raw small-prescriber shares are unreliable. That is the case for shrinkage.
WITH b AS (
    SELECT *, ntile(5) OVER (ORDER BY all_drug_clms) AS size_quintile
    FROM hcp
    WHERE year = 2024 AND all_drug_clms > 0
)
SELECT size_quintile,
       round(min(all_drug_clms))                                                  AS min_claims,
       round(max(all_drug_clms))                                                  AS max_claims,
       round(100.0 * sum(suppressed_clms) / sum(all_drug_clms), 1)                AS pct_claims_suppressed,
       round(100.0 * (1 - sum(class_fills_observed) / nullif(sum(class_fills), 0)), 1)      AS pct_class_fills_imputed
FROM b
GROUP BY size_quintile
ORDER BY size_quintile;
