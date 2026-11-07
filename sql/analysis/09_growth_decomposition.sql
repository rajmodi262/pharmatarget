-- Q: Is brand growth coming from the class growing, or from winning share?
-- Skills: splitting a change into a volume effect and a share effect (the standard analyst bridge).
-- Finding: Brand growth splits roughly evenly between the class growing and share gains; share's part fell from about 60% in 2023 to about half in 2024.
WITH y AS (
    SELECT year, sum(class_fills) AS c, sum(brand_fills) AS b
    FROM hcp
    GROUP BY year
)
SELECT cur.year,
       round(cur.b - prev.b)                          AS brand_fill_change,
       round((cur.c - prev.c) * prev.b / prev.c)      AS from_class_growth,
       round(cur.c * (cur.b / cur.c - prev.b / prev.c)) AS from_share_change
FROM y cur JOIN y prev ON prev.year = cur.year - 1
ORDER BY cur.year;
