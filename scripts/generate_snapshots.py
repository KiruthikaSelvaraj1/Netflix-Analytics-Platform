import os
from pathlib import Path
import pandas as pd
import plotly.express as px
from src.config import config
from src.transform import transform


OUT_DIR = Path(__file__).resolve().parents[1] / 'docs' / 'samples'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def load_df():
    # Try config path first
    csv_path = Path(config.CSV_PATH)
    if csv_path.exists():
        return pd.read_csv(csv_path)

    # Fallback: look for sample in repo csv_files/
    project_root = Path(__file__).resolve().parents[1]
    sample = project_root / 'csv_files' / 'netflix_titles_sample.csv'
    if sample.exists():
        return pd.read_csv(sample)

    # As a last resort, search repo for a netflix_titles*.csv file
    for p in project_root.rglob('netflix_titles*.csv'):
        return pd.read_csv(p)

    raise FileNotFoundError('Could not find a netflix_titles CSV in the repository')


def save_kpis(df):
    total = len(df)
    movies = int(df['is_movie'].sum()) if 'is_movie' in df.columns else int((df['type'].str.lower() == 'movie').sum())
    tv = total - movies
    html = f"""
    <html><body>
    <h2>KPI Cards</h2>
    <ul>
      <li>Total Titles: {total}</li>
      <li>Movies: {movies}</li>
      <li>TV Shows: {tv}</li>
    </ul>
    </body></html>
    """
    (OUT_DIR / 'kpi_cards.html').write_text(html, encoding='utf-8')


def top_countries(df):
    if 'country' not in df.columns:
        return
    top = df['country'].value_counts().nlargest(10).reset_index()
    top.columns = ['country', 'count']
    fig = px.bar(top, x='country', y='count', title='Top 10 Countries')
    fig.write_html(OUT_DIR / 'top10_countries.html')
    try:
        fig.write_image(str(OUT_DIR / 'top10_countries.png'), scale=2)
    except Exception:
        pass


def movies_vs_tv(df):
    if 'type' not in df.columns:
        return
    counts = df['type'].value_counts().reset_index()
    counts.columns = ['type', 'count']
    fig = px.pie(counts, names='type', values='count', title='Movies vs TV Shows')
    fig.write_html(OUT_DIR / 'movies_vs_tv.html')
    try:
        fig.write_image(str(OUT_DIR / 'movies_vs_tv.png'), scale=2)
    except Exception:
        pass


def ratings_dist(df):
    if 'rating' not in df.columns:
        return
    counts = df['rating'].value_counts().reset_index()
    counts.columns = ['rating', 'count']
    fig = px.bar(counts, x='rating', y='count', title='Ratings Distribution')
    fig.write_html(OUT_DIR / 'ratings_distribution.html')
    try:
        fig.write_image(str(OUT_DIR / 'ratings_distribution.png'), scale=2)
    except Exception:
        pass


def top_genres(df):
    if 'listed_in' not in df.columns:
        return
    genres = df['listed_in'].dropna().str.split(',').explode().str.strip()
    top = genres.value_counts().nlargest(10).reset_index()
    top.columns = ['genre', 'count']
    fig = px.bar(top, x='genre', y='count', title='Top Genres')
    fig.write_html(OUT_DIR / 'top_genres.html')
    try:
        fig.write_image(str(OUT_DIR / 'top_genres.png'), scale=2)
    except Exception:
        pass


def content_by_year(df):
    if 'date_added' not in df.columns:
        return
    df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
    by_year = df['date_added'].dt.year.value_counts().sort_index().reset_index()
    by_year.columns = ['year', 'count']
    fig = px.line(by_year, x='year', y='count', title='Content Added by Year')
    fig.write_html(OUT_DIR / 'content_by_year.html')
    try:
        fig.write_image(str(OUT_DIR / 'content_by_year.png'), scale=2)
    except Exception:
        pass


def main():
    df = load_df()
    df = transform(df)
    save_kpis(df)
    top_countries(df)
    movies_vs_tv(df)
    ratings_dist(df)
    top_genres(df)
    content_by_year(df)
    print('Snapshots written to', OUT_DIR)


if __name__ == '__main__':
    main()
