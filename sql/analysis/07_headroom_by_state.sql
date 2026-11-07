-- Q: Where is the headroom? The twelve states with the most unrealised brand opportunity.
-- Skills: aggregation, window share of total, top-N with QUALIFY.
-- Finding: California and Washington combine large opportunity with below-average share: the clearest geographic headroom.
SELECT state,
       count(*)                                                           AS in_market_prescribers,
       round(sum(opportunity))                                            AS opportunity_fills,
       round(100.0 * sum(opportunity) / sum(sum(opportunity)) OVER (), 1) AS pct_of_national,
       round(100.0 * sum(brand_fills) / sum(class_fills), 1)              AS brand_share_pct,
       round(sum(opportunity) / count(*), 1)                              AS opportunity_per_prescriber
FROM scored
WHERE in_market
GROUP BY state
QUALIFY row_number() OVER (ORDER BY sum(opportunity) DESC) <= 12
ORDER BY opportunity_fills DESC;
