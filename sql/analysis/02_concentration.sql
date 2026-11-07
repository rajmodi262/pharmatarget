-- Q: How concentrated is the class? What share of fills do the top 1%, 5%, 10%, 20%, 50% of writers hold?
-- Skills: running sum window, PERCENT_RANK, Pareto analysis.
-- Finding: Moderately concentrated: the top 10% of writers hold under half the class, so a top-decile volume list leaves most of the market uncalled -- one reason headroom matters.
WITH ranked AS (
    SELECT percent_rank() OVER (ORDER BY class_fills DESC) AS pr,
           sum(class_fills) OVER (ORDER BY class_fills DESC
                                  ROWS UNBOUNDED PRECEDING) AS running,
           sum(class_fills) OVER ()                         AS total
    FROM hcp
    WHERE year = 2024 AND class_fills > 0
)
SELECT cut AS top_pct_of_writers,
       round(100.0 * max(running / total) FILTER (WHERE pr < cut / 100.0), 1) AS pct_of_class_fills
FROM ranked, (VALUES (1), (5), (10), (20), (50)) t(cut)
GROUP BY cut
ORDER BY cut;
