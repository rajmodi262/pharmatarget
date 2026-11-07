-- Q: How often do the volume ranking and the opportunity ranking disagree about a prescriber?
-- Skills: comparing two deciles, conditional averages of booleans.
-- Finding: The rankings agree only at the top: from the 7th volume decile down, most prescribers move two or more deciles when ranked on opportunity.
SELECT volume_decile,
       count(*)                                                          AS prescribers,
       round(100.0 * avg((opportunity_decile = volume_decile)::INT), 1)  AS pct_same_decile,
       round(100.0 * avg((abs(decile_shift) >= 2)::INT), 1)              AS pct_moves_2plus,
       round(avg(opportunity_decile), 1)                                 AS mean_opportunity_decile
FROM scored
WHERE in_market
GROUP BY volume_decile
ORDER BY volume_decile DESC;
