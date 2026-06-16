"""
Streamlit demo for the Netflix Data Engineering project.

Run:
    streamlit run streamlit_app.py

Notes:
- The app will attempt to connect to PostgreSQL using environment variables
  (DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD). If the connection fails
  it will load the cleaned CSV indicated by `src.config.config.CSV_PATH`.
- This file is intentionally standalone and does not modify the ETL pipeline.
"""
import os
from typing import Optional
from pathlib import Path

import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv

from src.config import config
from src.transform import transform

load_dotenv()


def get_postgres_engine() -> Optional[object]:
    user = os.getenv('DB_USER', config.DB_USER)
    pw = os.getenv('DB_PASSWORD', config.DB_PASSWORD)
    host = os.getenv('DB_HOST', config.DB_HOST)
    port = os.getenv('DB_PORT', config.DB_PORT)
    db = os.getenv('DB_NAME', config.DB_NAME)
    if not host or not db:
        return None
    try:
        conn = f'postgresql+psycopg2://{user}:{pw}@{host}:{port}/{db}'
        engine = create_engine(conn, future=True)
        # quick test connect
        with engine.connect() as conn_test:
            conn_test.execute("SELECT 1")
        return engine
    except Exception:
        return None


@st.cache_data
def load_data(source: str = 'auto') -> pd.DataFrame:
    # Try PostgreSQL when requested or auto
    engine = None
    if source in ('auto', 'postgres'):
        engine = get_postgres_engine()
    if engine is not None and source != 'csv':
        try:
            df = pd.read_sql_table('netflix_titles', con=engine)
        except Exception:
            df = None
        if df is not None:
            return transform(df)

    # Fallback to CSV
    # Prefer a full dataset location when present (csv_files/netflix_titles.csv or root netflix_titles.csv)
    csv_path = config.CSV_PATH
    try:
        # check common full-dataset locations relative to project base
        base = Path(config.BASE_DIR)
        candidates = [base / 'csv_files' / 'netflix_titles.csv', base / 'netflix_titles.csv']
        for c in candidates:
            if c.exists():
                csv_path = str(c)
                break
    except Exception:
        # fallback to whatever config provides
        csv_path = config.CSV_PATH
    df = pd.read_csv(csv_path)
    return transform(df)


def netflix_theme():
    st.set_page_config(page_title='Netflix ETL Demo', layout='wide')
    st.markdown(
        """
        <style>
        .stApp { background: linear-gradient(180deg,#141414,#000000); color: #fff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; }
        .big-title { color: #E50914; font-weight:700; font-size:32px; margin-bottom:4px; }
        .subtitle { color: #ddd; margin-bottom:18px; }
        .card { background:#0f0f0f; padding:14px; border-radius:10px; }
        .kpi-card { text-align:center; padding:18px; border-radius:10px; background:linear-gradient(180deg,#151515,#0d0d0d); }
        .kpi-value { color:#fff; font-size:26px; font-weight:700; }
        .kpi-label { color:#bbbbbb; font-size:13px; margin-top:6px; }
        .section-gap { margin-top:20px; margin-bottom:18px; }
        .small-caption { color:#999; font-size:12px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main():
    netflix_theme()

    st.markdown('<div class="big-title">Netflix Data Engineering Dashboard</div>', unsafe_allow_html=True)
    st.markdown('**End-to-End ETL Pipeline using Python, PostgreSQL, SQL & Power BI**')
    st.markdown(
        """
        This dashboard demonstrates how raw Netflix catalog data was transformed into actionable business insights.
        It highlights key KPIs and interactive visualizations that support content strategy and analytics decisions.
        """
    )

    # Sidebar: polished data status and filters (hide internal implementation details)
    st.sidebar.markdown('### ✅ Data Status')
    st.sidebar.success('Netflix Analytics Demo Ready')
    st.sidebar.markdown('**Data Source:** Netflix Content Dataset')
    st.sidebar.markdown('---')
    st.sidebar.markdown('Filters')

    try:
        with st.spinner('Loading data...'):
            # Use automatic mode internally; UI does not expose CSV/Postgres details
            df = load_data('auto')
    except FileNotFoundError:
        st.error('Data could not be loaded. Please ensure the dataset is present in the project.')
        st.stop()
    except Exception:
        st.error('An unexpected error occurred while loading data.')
        st.stop()

    # Display a friendly, non-technical data source label
    st.markdown('**Data Source:** Netflix Content Dataset')

    # Validate loaded dataframe
    if df is None or df.empty:
        st.warning('No data available after loading. Please check ETL output or CSV path.')
        st.stop()

    # Ensure columns exist
    df_columns = df.columns.tolist()

    # Sidebar filters: build options
    country_opts = sorted(df['country'].dropna().unique().tolist()) if 'country' in df_columns else []
    rating_opts = sorted(df['rating'].dropna().unique().tolist()) if 'rating' in df_columns else []
    type_opts = sorted(df['type'].dropna().unique().tolist()) if 'type' in df_columns else []

    selected_countries = st.sidebar.multiselect('Country', options=country_opts, default=None)
    selected_ratings = st.sidebar.multiselect('Rating', options=rating_opts, default=None)
    selected_types = st.sidebar.multiselect('Type', options=type_opts, default=None)

    # Apply filters
    if selected_countries:
        df = df[df['country'].isin(selected_countries)]
    if selected_ratings and 'rating' in df_columns:
        df = df[df['rating'].isin(selected_ratings)]
    if selected_types:
        df = df[df['type'].isin(selected_types)]

    # KPI cards
    total_titles = len(df)
    movies = int(df['is_movie'].sum()) if 'is_movie' in df_columns else int((df['type'].str.lower() == 'movie').sum())
    tv_shows = total_titles - movies
    avg_release_year = None
    if 'release_year' in df_columns:
        try:
            avg_release_year = int(df['release_year'].dropna().astype(int).mean())
        except Exception:
            avg_release_year = None
    elif 'date_added' in df_columns:
        try:
            avg_release_year = int(pd.to_datetime(df['date_added'], errors='coerce').dt.year.dropna().astype(int).mean())
        except Exception:
            avg_release_year = None

    k1, k2, k3, k4 = st.columns([1,1,1,1])
    def _card(md_col, label, value):
        md_col.markdown(
            f"<div class='kpi-card'><div class='kpi-value'>{value}</div><div class='kpi-label'>{label}</div></div>",
            unsafe_allow_html=True,
        )

    _card(k1, 'Total Titles', f'{total_titles:,}')
    _card(k2, 'Movies', f'{movies:,}')
    _card(k3, 'TV Shows', f'{tv_shows:,}')
    _card(k4, 'Average Release Year', f'{avg_release_year if avg_release_year else "N/A"}')

    st.markdown('---')

    # Charts area
    col1, col2 = st.columns(2)

    with col1:
        st.subheader('Top 10 Countries')
        if 'country' in df_columns:
            top_countries = df['country'].value_counts().nlargest(10).reset_index()
            top_countries.columns = ['country', 'count']
            fig = px.bar(top_countries, x='country', y='count', color='count', color_continuous_scale='Reds')
            fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info('No country column available')

    with col2:
        st.subheader('Movies vs TV Shows')
        if 'type' in df_columns:
            type_counts = df['type'].value_counts().reset_index()
            type_counts.columns = ['type', 'count']
            fig3 = px.pie(type_counts, names='type', values='count', color_discrete_sequence=['#E50914', '#111'])
            fig3.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig3, use_container_width=True)
        else:
            st.info('No type column available')

        st.subheader('Top Genres')
        if 'listed_in' in df_columns:
            genres = df['listed_in'].dropna().str.split(',').explode().str.strip()
            top_genres = genres.value_counts().nlargest(10).reset_index()
            top_genres.columns = ['genre', 'count']
            fig4 = px.bar(top_genres, x='genre', y='count', color='count', color_continuous_scale='Blues')
            fig4.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig4, use_container_width=True)
        else:
            st.info('No listed_in column available')

    st.markdown('---')

    # Content added by year
    st.subheader('Content Added by Year')
    if 'date_added' in df_columns:
        df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
        by_year = df['date_added'].dt.year.value_counts().sort_index().reset_index()
        by_year.columns = ['year', 'count']
        fig5 = px.line(by_year, x='year', y='count', markers=True)
        fig5.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig5, use_container_width=True)
    else:
        st.info('No date_added column available')

    st.markdown('---')

    # Data preview (searchable)
    st.subheader('Data preview (first 50 cleaned records)')
    preview = df.head(50).copy()
    search = st.text_input('Search preview (matches any column, case-insensitive)')
    if search:
        mask = preview.apply(lambda row: row.astype(str).str.contains(search, case=False, na=False)).any(axis=1)
        preview = preview[mask]
    st.dataframe(preview)

    st.markdown('---')
    # Business insights
    st.subheader('Business insights')
    insights = []
    if 'country' in df_columns and len(df) > 0:
        top_country = df['country'].value_counts().idxmax()
        insights.append(f'Most content originates from: {top_country}')
    if 'listed_in' in df_columns and len(df) > 0:
        top_gen = df['listed_in'].dropna().str.split(',').explode().str.strip().value_counts().idxmax()
        insights.append(f'Top genre: {top_gen}')
    if 'date_added' in df_columns and len(df) > 1:
        df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
        yearly = df['date_added'].dt.year.value_counts().sort_index()
        if len(yearly) > 1:
            trend = 'increasing' if yearly.iloc[-1] >= yearly.iloc[0] else 'decreasing'
            insights.append(f'Content additions appear {trend} over the observed period')

    if not insights:
        st.write('Not enough data to generate automated insights.')
    else:
        for i in insights:
            st.write('- ' + i)

    st.markdown('---')
    st.subheader('Project Architecture')
    st.markdown(
        """
        Netflix CSV  ➜  Python ETL  ➜  Validation  ➜  PostgreSQL  ➜  SQL Analytics  ➜  Power BI Dashboard  ➜  Streamlit Showcase
        """
    )

    st.markdown('---')
    st.subheader('Why This Project Matters')
    st.markdown(
        """
        - Business problem: Consolidates noisy catalog data into a validated analytical store enabling data-driven content strategy.
        - Technologies: Python (pandas), PostgreSQL, SQLAlchemy, Power BI, Streamlit, Plotly.
        - Learnings: Data cleaning, validation, database loading, and building reproducible pipelines.
        - Outcome: Demonstrates core data engineering skills suitable for productionizing analytics.
        """
    )

    st.caption('Design: Netflix-inspired theme for a modern, recruiter-friendly visual showcase')


if __name__ == '__main__':
    main()
