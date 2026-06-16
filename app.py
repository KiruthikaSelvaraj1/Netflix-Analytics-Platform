"""Simple Streamlit demo for the Netflix ETL project.

Usage:
    streamlit run app.py

The app reads the cleaned CSV (default) or reads from PostgreSQL if configured via environment
variables (DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD). It runs the existing `transform`
function to normalize the dataset before visualization.
"""
import os
from typing import Optional

import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import create_engine

from src.config import config
from src.transform import transform


def load_from_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def load_from_postgres(table: str = 'netflix_titles') -> pd.DataFrame:
    user = os.getenv('DB_USER', config.DB_USER)
    pw = os.getenv('DB_PASSWORD', config.DB_PASSWORD)
    host = os.getenv('DB_HOST', config.DB_HOST)
    port = os.getenv('DB_PORT', config.DB_PORT)
    db = os.getenv('DB_NAME', config.DB_NAME)
    conn = f'postgresql+psycopg2://{user}:{pw}@{host}:{port}/{db}'
    engine = create_engine(conn, future=True)
    return pd.read_sql_table(table, con=engine)


def main():
    st.set_page_config(page_title='Netflix ETL Demo', layout='wide')
    st.title('Netflix Data Engineering — Visual Demo')

    # Source selection
    source = st.sidebar.selectbox('Data source', ['CSV (default)', 'PostgreSQL'])
    type_filter = st.sidebar.multiselect('Type', options=['Movie', 'TV Show'], default=None)

    # Load data
    try:
        if source == 'PostgreSQL':
            df = load_from_postgres()
        else:
            df = load_from_csv(config.CSV_PATH)
    except Exception as e:
        st.error(f'Could not load data: {e}')
        return

    # Normalize via existing transform logic
    try:
        df = transform(df)
    except Exception as e:
        st.warning('Transform step raised an error; continuing with raw data: %s' % e)

    # Prepare filter options dynamically (populate sidebar once)
    country_options = sorted(df['country'].dropna().unique().tolist()) if 'country' in df.columns else []
    country_filter = st.sidebar.multiselect('Country', options=country_options, default=None)
    rating_options = sorted(df['rating'].dropna().unique().tolist()) if 'rating' in df.columns else []
    rating_filter = st.sidebar.multiselect('Rating', options=rating_options, default=None)

    # Apply filters
    if country_filter:
        df = df[df['country'].isin(country_filter)]
    if rating_filter and 'rating' in df.columns:
        df = df[df['rating'].isin(rating_filter)]
    if type_filter:
        df = df[df['type'].isin(type_filter)]

    # KPI cards
    total_titles = len(df)
    movies = int(df['is_movie'].sum()) if 'is_movie' in df.columns else int((df['type'].str.lower() == 'movie').sum())
    tv_shows = total_titles - movies

    k1, k2, k3 = st.columns(3)
    k1.metric('Total Titles', f'{total_titles}')
    k2.metric('Movies', f'{movies}')
    k3.metric('TV Shows', f'{tv_shows}')

    # Charts
    st.markdown('### Top 10 Countries')
    if 'country' in df.columns:
        top_countries = df['country'].value_counts().nlargest(10).reset_index()
        top_countries.columns = ['country', 'count']
        fig1 = px.bar(top_countries, x='country', y='count', title='Top 10 Countries')
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info('No country column available')

    st.markdown('### Movies vs TV Shows')
    if 'type' in df.columns:
        type_counts = df['type'].value_counts().reset_index()
        type_counts.columns = ['type', 'count']
        fig2 = px.pie(type_counts, names='type', values='count', title='Movies vs TV Shows')
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info('No type column available')

    st.markdown('### Ratings Distribution')
    if 'rating' in df.columns:
        rating_counts = df['rating'].value_counts().reset_index()
        rating_counts.columns = ['rating', 'count']
        fig3 = px.bar(rating_counts, x='rating', y='count', title='Ratings Distribution')
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info('No rating column available')

    st.markdown('### Top Genres')
    if 'listed_in' in df.columns:
        # explode comma-separated genres
        genres = df['listed_in'].dropna().str.split(',').explode().str.strip()
        top_genres = genres.value_counts().nlargest(10).reset_index()
        top_genres.columns = ['genre', 'count']
        fig4 = px.bar(top_genres, x='genre', y='count', title='Top Genres')
        st.plotly_chart(fig4, use_container_width=True)
    else:
        st.info('No listed_in column available')

    st.markdown('### Content Added by Year')
    if 'date_added' in df.columns:
        df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
        by_year = df['date_added'].dt.year.value_counts().sort_index().reset_index()
        by_year.columns = ['year', 'count']
        fig5 = px.line(by_year, x='year', y='count', title='Content Added by Year')
        st.plotly_chart(fig5, use_container_width=True)
    else:
        st.info('No date_added column available')


if __name__ == '__main__':
    main()
