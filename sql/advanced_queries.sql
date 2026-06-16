-- Advanced SQL queries (40) with comments — use against `netflix_titles` table

-- 1. Total titles
SELECT COUNT(*) AS total_titles FROM netflix_titles;

-- 2. Movies vs TV Shows counts
SELECT type, COUNT(*) AS cnt FROM netflix_titles GROUP BY type;

-- 3. Titles per country (top 10)
SELECT country, COUNT(*) AS cnt FROM netflix_titles GROUP BY country ORDER BY cnt DESC LIMIT 10;

-- 4. Titles added per year
SELECT year_added, COUNT(*) FROM netflix_titles GROUP BY year_added ORDER BY year_added;

-- 5. Top genres (unnest listed_in)
WITH genres AS (
  SELECT show_id, trim(unnest(string_to_array(listed_in, ','))) AS genre FROM netflix_titles
)
SELECT genre, COUNT(DISTINCT show_id) AS cnt FROM genres GROUP BY genre ORDER BY cnt DESC LIMIT 20;

-- 6. Average movie duration
SELECT AVG(duration_value) AS avg_minutes FROM netflix_titles WHERE lower(duration_unit) LIKE '%min%' AND lower(type)='movie';

-- 7. Top directors
SELECT director, COUNT(*) AS cnt FROM netflix_titles GROUP BY director ORDER BY cnt DESC LIMIT 20;

-- 8. Titles with missing country
SELECT COUNT(*) FROM netflix_titles WHERE country IS NULL OR country='';

-- 9. Titles added by month (seasonality)
SELECT to_char(date_added,'YYYY-MM') as month, COUNT(*) FROM netflix_titles GROUP BY month ORDER BY month;

-- 10. Titles per rating
SELECT rating, COUNT(*) FROM netflix_titles GROUP BY rating ORDER BY COUNT DESC;

-- 11. Top titles per country using ROW_NUMBER
SELECT country, title, cnt FROM (
  SELECT country, title, COUNT(*) OVER (PARTITION BY country, title) as cnt, ROW_NUMBER() OVER (PARTITION BY country ORDER BY COUNT(*) DESC) rn FROM netflix_titles
) s WHERE rn=1;

-- 12. CTE: growth and cumulative
WITH yearly AS (
  SELECT year_added, COUNT(*) as cnt FROM netflix_titles GROUP BY year_added
)
SELECT year_added, cnt, SUM(cnt) OVER (ORDER BY year_added) AS cumulative FROM yearly ORDER BY year_added;

-- 13. Top genres per year
WITH g AS (
  SELECT show_id, year_added, trim(unnest(string_to_array(listed_in, ','))) AS genre FROM netflix_titles
)
SELECT year_added, genre, COUNT(*) as cnt FROM g GROUP BY year_added, genre ORDER BY year_added, cnt DESC LIMIT 200;

-- 14. Titles with longest duration (movies)
SELECT title, duration_value FROM netflix_titles WHERE lower(duration_unit) LIKE '%min%' ORDER BY duration_value DESC LIMIT 20;

-- 15. TV shows with most seasons
SELECT title, duration_value FROM netflix_titles WHERE lower(duration_unit) LIKE '%season%' ORDER BY duration_value DESC LIMIT 20;

-- 16. Percentage movies vs tv
SELECT type, COUNT(*)*100.0/(SELECT COUNT(*) FROM netflix_titles) AS pct FROM netflix_titles GROUP BY type;

-- 17. Titles per country and type pivot (top 10 countries)
SELECT country, SUM(CASE WHEN type='Movie' THEN 1 ELSE 0 END) AS movies, SUM(CASE WHEN type='TV Show' THEN 1 ELSE 0 END) AS tv_shows FROM netflix_titles GROUP BY country ORDER BY (movies+tv_shows) DESC LIMIT 10;

-- 18. Search titles by actor (ILIKE)
SELECT * FROM netflix_titles WHERE cast ILIKE '%Tom%' LIMIT 50;

-- 19. Lag/lead example: previous year's count change
WITH yearly AS (SELECT year_added, COUNT(*) as cnt FROM netflix_titles GROUP BY year_added)
SELECT year_added, cnt, LAG(cnt) OVER (ORDER BY year_added) as prev_cnt, cnt - LAG(cnt) OVER (ORDER BY year_added) as diff FROM yearly ORDER BY year_added;

-- 20. Find duplicate titles across different show_id
SELECT title, COUNT(DISTINCT show_id) as cnt FROM netflix_titles GROUP BY title HAVING COUNT(DISTINCT show_id) > 1 ORDER BY cnt DESC LIMIT 50;

-- 21. Average time between release and platform (days)
SELECT AVG((date_added - make_date(release_year,1,1))) AS avg_days FROM netflix_titles WHERE date_added IS NOT NULL AND release_year IS NOT NULL;

-- 22. Directors with highest average movie duration
SELECT director, AVG(duration_value) as avg_dur FROM netflix_titles WHERE lower(type)='movie' GROUP BY director ORDER BY avg_dur DESC LIMIT 20;

-- 23. Titles added recently (last 2 years)
SELECT * FROM netflix_titles WHERE year_added >= extract(year from now())-2 ORDER BY year_added DESC LIMIT 100;

-- 24. Cohort analysis example: titles by year and rating
SELECT year_added, rating, COUNT(*) as cnt FROM netflix_titles GROUP BY year_added, rating ORDER BY year_added;

-- 25. Identify records failing business rule: movies without minutes
SELECT * FROM netflix_titles WHERE lower(type)='movie' AND (duration_value IS NULL OR lower(duration_unit) NOT LIKE '%min%');

-- 26. Use of jsonb for cast split (if imported as JSON) — example only
-- SELECT jsonb_array_length(cast_json) as cast_count, title FROM netflix_titles_json;

-- 27. Use EXPLAIN to inspect slow queries (example comment):
-- EXPLAIN ANALYZE SELECT country, COUNT(*) FROM netflix_titles GROUP BY country;

-- 28. Subquery: top country per genre
WITH genre_exp AS (
  SELECT show_id, trim(unnest(string_to_array(listed_in, ','))) AS genre, country FROM netflix_titles
)
SELECT genre, country, COUNT(*) as cnt FROM genre_exp GROUP BY genre, country ORDER BY genre, cnt DESC LIMIT 200;

-- 29. Find top N titles per year (using ROW_NUMBER)
SELECT year_added, title, rn FROM (
  SELECT year_added, title, ROW_NUMBER() OVER (PARTITION BY year_added ORDER BY release_year DESC) as rn FROM netflix_titles
) s WHERE rn<=5 ORDER BY year_added, rn;

-- 30. Correlation-like check: average runtime by rating
SELECT rating, AVG(duration_value) as avg_dur FROM netflix_titles WHERE duration_value IS NOT NULL GROUP BY rating ORDER BY avg_dur DESC;

-- 31. Fast count estimate using pg_stat — comment for teaching
-- SELECT relname, n_tup_ins, n_tup_del FROM pg_stat_user_tables WHERE relname='netflix_titles';

-- 32. Use partial index suggestion: create index on (year_added) WHERE type='Movie'
-- CREATE INDEX idx_movie_year_added ON netflix_titles (year_added) WHERE lower(type)='movie';

-- 33. Titles by country normalized per capita (hypothetical using country_population table)
-- SELECT n.country, COUNT(*)/p.population as per_capita FROM netflix_titles n JOIN country_population p ON n.country=p.country GROUP BY n.country, p.population ORDER BY per_capita DESC;

-- 34. Window function with partition: ranking titles by duration within genre
WITH genre_exp AS (
  SELECT show_id, trim(unnest(string_to_array(listed_in, ','))) AS genre, title, duration_value FROM netflix_titles
)
SELECT genre, title, duration_value, RANK() OVER (PARTITION BY genre ORDER BY duration_value DESC) AS rk FROM genre_exp WHERE duration_value IS NOT NULL ORDER BY genre, rk LIMIT 200;

-- 35. Titles added per country per year (matrix)
SELECT country, year_added, COUNT(*) FROM netflix_titles GROUP BY country, year_added ORDER BY country, year_added;

-- 36. Titles with highest delay between release and platform (extreme cases)
SELECT title, release_year, date_added, (date_added - make_date(release_year,1,1)) as days FROM netflix_titles ORDER BY days DESC NULLS LAST LIMIT 50;

-- 37. Titles with inconsistent casing in title (quality check)
SELECT title, COUNT(*) FROM netflix_titles GROUP BY title HAVING title <> initcap(title) LIMIT 50;

-- 38. Aggregate with FILTER: rating distribution for movies
SELECT COUNT(*) FILTER (WHERE type='Movie') as movies, COUNT(*) FILTER (WHERE type='TV Show') as tv_shows FROM netflix_titles;

-- 39. Detect probable remakes (same title different release_year)
SELECT title, ARRAY_AGG(DISTINCT release_year) as years FROM netflix_titles GROUP BY title HAVING COUNT(DISTINCT release_year)>1 LIMIT 50;

-- 40. Final KPI: titles added in last 30 days
SELECT COUNT(*) as recent_titles FROM netflix_titles WHERE date_added >= now() - INTERVAL '30 days';
