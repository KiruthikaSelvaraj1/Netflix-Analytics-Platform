# Power BI Dashboard: End-to-End Netflix Data Engineering Pipeline

This guide walks through building a professional Power BI report using the PostgreSQL table `netflix_titles`.

Prerequisites:
- Power BI Desktop
- Access to PostgreSQL (install Npgsql provider)
- `netflix_titles` table loaded in PostgreSQL

Data import:
1. In Power BI Desktop, choose `Get data` → `PostgreSQL database`.
2. Enter server and database, select `DirectQuery` or `Import` (Import recommended for performance for small datasets).
3. Select the `public.netflix_titles` table. Load.

Modeling:
- Create calculated columns:
  - `Year = YEAR([date_added])`
  - `IsMovie = IF([type] = "Movie", 1, 0)`
  - `GenreList` use `Split Column by Delimiter` on `listed_in` if you want to create a genre table.

Dashboard visuals (step-by-step):

KPI Cards:
- Total Titles: Create a Card visual → Value = `COUNTROWS(netflix_titles)`.
- Total Movies: Card → Value = `CALCULATE(COUNTROWS(netflix_titles), netflix_titles[type] = "Movie")`.
- Total TV Shows: similar using type = "TV Show".
- Number of Countries: Card → `DISTINCTCOUNT(netflix_titles[country])`.
- Number of Genres: Create a genre table by splitting `listed_in` then `DISTINCTCOUNT(genre_table[genre])`.

Charts:
- Content by Country: Bar chart → Axis = `country`, Value = `COUNTROWS` → sort desc → Top N filter to show top 10.
- Content by Year: Line chart → Axis = `year_added`, Value = `COUNTROWS`.
- Rating Distribution: Donut chart → Legend = `rating`, Value = `COUNTROWS`.
- Top Genres: After splitting genres into a separate table, Bar chart → Axis=genre, Value=COUNT.
- Movies vs TV Shows: Stacked bar or 100% stacked bar → Axis=year_added, Legend=type, Value=COUNT.

Detailed Dashboard Layout (exact):

- Page: Overview
  - KPI Card: `Total Titles` → Value: `COUNTROWS(netflix_titles)`  (top-left)
  - KPI Card: `Total Movies` → Value: `CALCULATE(COUNTROWS(netflix_titles), netflix_titles[type] = "Movie")` (top center)
  - KPI Card: `Total TV Shows` → Value: `CALCULATE(COUNTROWS(netflix_titles), netflix_titles[type] = "TV Show")` (top-right)
  - KPI Card: `Number of Countries` → Value: `DISTINCTCOUNT(netflix_titles[country])` (below KPIs)
  - KPI Card: `Number of Genres` → Value: `DISTINCTCOUNT(GenreTable[genre])` (below KPIs)
  - Visual: `Content by Country` (Bar chart) (left, medium)
  - Visual: `Content by Year` (Line chart) (right, medium)
  - Visual: `Movies vs TV Shows by Year` (Stacked column) (full width below)
  - Slicers: `Country`, `Rating`, `Year Added`, `Type` (right-hand pane)

  Visual names (for documentation/example):
  - `KPI_TotalTitles`, `KPI_TotalMovies`, `KPI_TotalTVShows`, `KPI_NumCountries`, `KPI_NumGenres`
  - `Chart_ContentByCountry`, `Chart_ContentByYear`, `Chart_MoviesVsTVByYear`, `Chart_RatingDistribution`, `Chart_TopGenres`, `Chart_TopDirectors`


- Page: Genres & Directors
  - Visual: `Top Genres` (Bar chart)
  - Visual: `Top Directors` (Bar chart)
  - Table: `Detailed Titles` (shows title, type, year_added, country, rating)
  - Slicers: `Genre`, `Country`, `Year Added`

Expected insights (what each visual shows):
- Total Titles: dataset size and quick capacity measure.
- Movies vs TV Shows: format preference in the catalogue and trend over time.
- Content by Country: where content originates; helps regional strategy.
- Content by Year: growth and seasonality in additions.
- Rating Distribution: content maturity and audience segmentation.
- Top Genres: genre concentration and diversification.
- Top Directors: repeat creators and prolific contributors.


Interactive Filters:
- Add slicers for `country`, `rating`, `year_added`, `type`. Make sure `Edit interactions` are set so slicers filter all visuals.

Design tips:
- Use a clean theme, align KPI cards, use bookmarks for storytelling (e.g., Trends, Genre deep-dive).
- Add tooltip pages for context and drill-through to detailed title rows.

Export & Publish:
- Export to PDF or publish to Power BI Service if you have Pro license.
