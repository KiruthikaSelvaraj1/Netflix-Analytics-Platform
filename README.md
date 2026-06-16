# End-to-End Netflix Data Engineering Pipeline

Project: End-to-End Netflix Data Engineering Pipeline using Python, PostgreSQL, SQL, and Power BI

## Project Overview

This repo demonstrates a production-style ETL pipeline for the `netflix_titles.csv` dataset. It includes extraction, transformation, data quality checks, loading to PostgreSQL, analytical SQL queries, and guidance to build a Power BI dashboard.

## Tech Stack
- Python (pandas, SQLAlchemy)
- PostgreSQL
- Power BI
- Docker (optional)

## Folder Structure
- csv_files/ - place `netflix_titles.csv` here
- src/ - ETL scripts (`extract.py`, `transform.py`, `load.py`, `main.py`)
- sql/ - database init & queries (`create_tables.sql`, `queries.sql`)
- docs/ - architecture, Power BI guide
- requirements.txt
- README.md

## Setup & Run (quick)

1. Clone the repository and place the dataset at `csv_files/netflix_titles.csv` (or use the sample provided).

2. Create a Python virtual environment and install dependencies:

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Configure database (optional):

- Create a Postgres database if you plan to load into Postgres. Alternatively the project runs with SQLite for local demos.
- Copy `.env.example` to `.env` and update `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` if using Postgres.

4. Run the ETL pipeline:

```powershell
python -m src.main
```

5. Run the test suite:

```powershell
$env:PYTHONPATH = '.'
pytest -q
```

6. Run the Streamlit demo (visualization):

```powershell
streamlit run app.py
```

## SQL Analysis
See `sql/queries.sql` for example analytical queries (CTEs, window functions, aggregates) useful for exploring the loaded dataset.

## Power BI
Step-by-step guide in `docs/power_bi.md` to build visuals and KPI cards.

## Architecture Diagram

Mermaid diagram is in `docs/architecture.md`. High-level pipeline:

- CSV (source) → Python ETL (extract, transform, load) → PostgreSQL (analytics) → Power BI (dashboard)

## Folder Structure
- `csv_files/` - place `netflix_titles.csv` here
- `src/` - ETL scripts (`extract.py`, `transform.py`, `load.py`, `main.py`, `logging_config.py`)
- `sql/` - DB scripts (`create_tables.sql`, `queries.sql`, `init_db.sql`)
- `docs/` - documentation and dashboard guide
- `docs/samples/` - sample previews and data quality report placeholders
- `requirements.txt`, `.env.example`, `.gitignore`

## Results
- Placeholders in `docs/samples/` show expected raw, cleaned, and loaded previews. After running ETL, add actual outputs or screenshots into `docs/samples/` for project documentation.

## Screenshots
Below are placeholders included in `docs/samples/` to show where to place screenshots after running the pipeline or the Streamlit demo:

- KPI cards: [docs/samples/kpi_cards.svg](docs/samples/kpi_cards.svg)
- Top 10 Countries: [docs/samples/top10_countries.svg](docs/samples/top10_countries.svg)
- Movies vs TV Shows: [docs/samples/movies_vs_tv.svg](docs/samples/movies_vs_tv.svg)
- Ratings Distribution: [docs/samples/ratings_distribution.svg](docs/samples/ratings_distribution.svg)
- Top Genres: [docs/samples/top_genres.svg](docs/samples/top_genres.svg)
- Content Added by Year: [docs/samples/content_by_year.svg](docs/samples/content_by_year.svg)

## Next steps
- Run the ETL end-to-end and capture outputs in `docs/samples/`.
- Keep tests passing and add more edge-case unit tests where useful.
- Add concise screenshots (ETL run, Streamlit dashboard) to the repo to show visible output.



## Future Enhancements
- Add CI pipeline for running unit tests and data quality checks
- Add incremental load support
- Normalize multi-valued fields (e.g., genres) to relational tables for analytics

## Business Insights (examples)
- Identify countries producing the most content to prioritize localization
- Understand growth trends by year to support content acquisition
- Analyze genres to guide recommendation and marketing
