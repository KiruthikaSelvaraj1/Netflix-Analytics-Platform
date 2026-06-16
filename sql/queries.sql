-- 1. Top countries producing content
SELECT country, COUNT(*) AS titles_count
FROM netflix_titles
GROUP BY country
ORDER BY titles_count DESC
LIMIT 20;

-- 2. Movies vs TV Shows
SELECT type, COUNT(*) AS cnt FROM netflix_titles GROUP BY type;

-- 3. Most common ratings
SELECT rating, COUNT(*) FROM netflix_titles GROUP BY rating ORDER BY COUNT(*) DESC LIMIT 20;

-- 4. Content growth by year_added
SELECT year_added, COUNT(*) FROM netflix_titles GROUP BY year_added ORDER BY year_added;

-- 5. Genre analysis (listed_in contains comma-separated genres)
WITH gen AS (
  SELECT show_id, unnest(string_to_array(listed_in, ','))::text AS genre FROM netflix_titles
)
SELECT trim(genre) AS genre, COUNT(DISTINCT show_id) AS cnt FROM gen GROUP BY genre ORDER BY cnt DESC LIMIT 20;

-- 6. Average content duration for movies (minutes)
SELECT AVG(duration_value) AS avg_minutes FROM netflix_titles WHERE lower(duration_unit)='min' AND type='Movie';

-- 7. Top directors by number of titles
SELECT director, COUNT(*) as cnt FROM netflix_titles GROUP BY director ORDER BY cnt DESC LIMIT 20;

-- 8. Recent top titles (by year_added)
SELECT title, type, year_added FROM netflix_titles WHERE year_added >= 2020 ORDER BY year_added DESC LIMIT 50;

-- 9. Ranking using window functions: titles per country rank
SELECT country, title, cnt, RANK() OVER (PARTITION BY country ORDER BY cnt DESC) rk
FROM (
  SELECT country, title, COUNT(*) OVER (PARTITION BY country, title) as cnt FROM netflix_titles
) s
WHERE rk = 1;

-- 10. CTE example: top genres per year
WITH genre_expanded AS (
  SELECT show_id, year_added, trim(unnest(string_to_array(listed_in, ','))) AS genre FROM netflix_titles
)
SELECT year_added, genre, COUNT(*) as cnt
FROM genre_expanded
GROUP BY year_added, genre
ORDER BY year_added, cnt DESC
LIMIT 100;

-- 11. Aggregate: titles per rating per year
SELECT year_added, rating, COUNT(*) FROM netflix_titles GROUP BY year_added, rating ORDER BY year_added;

-- 12. Movies with longest duration
SELECT title, duration_value FROM netflix_titles WHERE lower(duration_unit)='min' ORDER BY duration_value DESC LIMIT 20;

-- 13. TV shows with most seasons
SELECT title, duration_value FROM netflix_titles WHERE lower(duration_unit) LIKE '%season%' ORDER BY duration_value DESC LIMIT 20;

-- 14. Percentage of movies vs TV shows
SELECT type, COUNT(*)*100.0/(SELECT COUNT(*) FROM netflix_titles) AS pct FROM netflix_titles GROUP BY type;

-- 15. Titles added by month
SELECT date_trunc('month', date_added) AS month, COUNT(*) FROM netflix_titles GROUP BY month ORDER BY month;

-- 16. Titles per country and type pivot-style (top 10 countries)
SELECT country, SUM(CASE WHEN type='Movie' THEN 1 ELSE 0 END) AS movies, SUM(CASE WHEN type='TV Show' THEN 1 ELSE 0 END) AS tv_shows
FROM netflix_titles
WHERE country IS NOT NULL
GROUP BY country
ORDER BY (movies+tv_shows) DESC
LIMIT 10;

-- 17. Titles containing specific actor (ILIKE)
SELECT * FROM netflix_titles WHERE cast ILIKE '%Tom Hanks%';

-- 18. Latest release year vs date_added lag example
SELECT show_id, title, release_year, date_added,
       date_added - make_date(release_year,1,1) AS days_since_release
FROM netflix_titles
ORDER BY date_added DESC LIMIT 50;

-- 19. Use of window function to find cumulative count by year
SELECT year_added, COUNT(*) as cnt, SUM(COUNT(*)) OVER (ORDER BY year_added) as cumulative FROM netflix_titles GROUP BY year_added ORDER BY year_added;

-- 20. Identify missing critical metadata
SELECT COUNT(*) FILTER (WHERE country IS NULL OR country='') as missing_country,
       COUNT(*) FILTER (WHERE date_added IS NULL) as missing_date_added,
       COUNT(*) FILTER (WHERE listed_in IS NULL OR listed_in='') as missing_genre
FROM netflix_titles;

-- 21. Titles by rating and country (top combinations)
SELECT country, rating, COUNT(*) as cnt FROM netflix_titles GROUP BY country, rating ORDER BY cnt DESC LIMIT 50;

-- 22. Titles with the longest time between release_year and date_added
SELECT title, release_year, date_added, (date_added - make_date(release_year,1,1)) AS days_since_release FROM netflix_titles ORDER BY days_since_release DESC NULLS LAST LIMIT 20;

-- 23. Genre pairs (titles that have two top genres) - simple approach (first two genres)
WITH g AS (
  SELECT show_id, split_part(listed_in, ',', 1) AS g1, split_part(listed_in, ',', 2) AS g2 FROM netflix_titles
)
SELECT g1, g2, COUNT(*) AS cnt FROM g WHERE g1<>'' AND g2<>'' GROUP BY g1,g2 ORDER BY cnt DESC LIMIT 20;

-- 24. Average release year by country (where available)
SELECT country, AVG(release_year) as avg_release_year FROM netflix_titles WHERE release_year IS NOT NULL GROUP BY country ORDER BY avg_release_year DESC LIMIT 20;

-- 25. Titles per director (top 30)
SELECT director, COUNT(*) as cnt FROM netflix_titles GROUP BY director ORDER BY cnt DESC LIMIT 30;
