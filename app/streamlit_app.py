# app/streamlit_app.py
import streamlit as st
import pandas as pd
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
from recommender import load_recommender_artifacts, get_recommendations, fetch_poster_from_tmdb
from ui_theme import inject_custom_css, section_header

st.set_page_config(page_title="Recomendador de Filmes", page_icon="🎬", layout="wide")
inject_custom_css()


@st.cache_resource
def load_data():
    return load_recommender_artifacts()


df, tfidf_matrix = load_data()

st.title("🎬 CINEMATCH")
st.caption("Sistema de recomendação por conteúdo — combina gênero, elenco, diretor e sinopse.")

section_header("Encontre seu próximo filme", "Escolha um título que você gosta e receba recomendações parecidas")

col_a, col_b = st.columns([3, 1])
with col_a:
    movie_list = sorted(df['title'].dropna().unique())
    selected_movie = st.selectbox("Escolha um filme:", movie_list)
with col_b:
    n_recs = st.slider("Quantas recomendações?", min_value=3, max_value=15, value=5)

if st.button("🎯 Recomendar", type="primary"):
    results = get_recommendations(selected_movie, df, tfidf_matrix, n=n_recs)

    if isinstance(results, str):
        st.error(results)
    else:
        st.markdown(f"### Filmes parecidos com **{selected_movie}**")

        for _, row in results.iterrows():
            with st.container(border=True):
                col1, col2 = st.columns([1, 4])
                with col1:
                    with st.spinner("Buscando pôster..."):
                        poster_url = fetch_poster_from_tmdb(row['title'])

                    if not poster_url:
                        poster_path = row.get('poster_path')
                        if pd.notna(poster_path) and str(poster_path).strip().lower() not in ('', 'nan', 'none'):
                            poster_url = f"https://image.tmdb.org/t/p/w200{poster_path}"

                    if poster_url:
                        st.image(poster_url)
                    else:
                        st.write("🎬 *(sem pôster)*")
                with col2:
                    st.markdown(f"**{row['title']}**")
                    st.write(f"Gênero: {', '.join(row['genre_names']) if row['genre_names'] else 'N/A'}")
                    st.write(f"Diretor: {row['director'] if pd.notna(row['director']) else 'N/A'}")
                    if pd.notna(row.get('vote_average')):
                        st.write(f"⭐ Nota: {row['vote_average']:.1f}/10")