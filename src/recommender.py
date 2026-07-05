# src/recommender.py
import os
import pickle
import pandas as pd
import requests
import streamlit as st
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
from dotenv import load_dotenv

# PROJECT_ROOT precisa ser definido ANTES de qualquer uso
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# carrega variáveis do .env (TMDB_API_KEY)
load_dotenv(os.path.join(PROJECT_ROOT, '.env'))
TMDB_API_KEY = os.getenv('TMDB_API_KEY')


def build_tfidf_matrix(df, text_column='soup', max_features=10000):
    tfidf = TfidfVectorizer(stop_words='english', max_features=max_features)
    tfidf_matrix = tfidf.fit_transform(df[text_column])
    return tfidf, tfidf_matrix


def get_recommendations(title, df, tfidf_matrix, n=10):
    """Calcula similaridade on-demand, só pro filme buscado (economiza memória)."""
    indices = pd.Series(df.index, index=df['title']).drop_duplicates()

    if title not in indices:
        return f"Filme '{title}' não encontrado no dataset."

    idx = indices[title]

    sim_scores = linear_kernel(tfidf_matrix[idx], tfidf_matrix).flatten()
    sim_scores = list(enumerate(sim_scores))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[1:n+1]

    movie_indices = [i[0] for i in sim_scores]
    return df[['title', 'genre_names', 'director', 'overview', 'vote_average', 'poster_path']].iloc[movie_indices]


def save_recommender_artifacts(df, tfidf, tfidf_matrix, output_dir=None):
    """Salva os artefatos do recomendador pra uso no Streamlit."""
    output_dir = output_dir or os.path.join(PROJECT_ROOT, 'data', 'processed')
    os.makedirs(output_dir, exist_ok=True)

    df_slim = df[['title', 'genre_names', 'director', 'overview',
                  'vote_average', 'release_date', 'poster_path']].reset_index(drop=True)

    df_slim.to_pickle(os.path.join(output_dir, 'movies_slim.pkl'))

    with open(os.path.join(output_dir, 'tfidf_matrix.pkl'), 'wb') as f:
        pickle.dump(tfidf_matrix, f)

    print(f"Artefatos salvos em {output_dir}")


def load_recommender_artifacts(input_dir=None):
    """Carrega os artefatos salvos, pronto pra uso no app."""
    input_dir = input_dir or os.path.join(PROJECT_ROOT, 'data', 'processed')

    df = pd.read_pickle(os.path.join(input_dir, 'movies_slim.pkl'))

    with open(os.path.join(input_dir, 'tfidf_matrix.pkl'), 'rb') as f:
        tfidf_matrix = pickle.load(f)

    return df, tfidf_matrix


@st.cache_data(ttl=86400)  # cacheia por 24h, evita rebuscar o mesmo filme toda hora
def fetch_poster_from_tmdb(title):
    """Busca o pôster atual na API do TMDB (mais confiável que o poster_path estático do CSV)."""
    if not TMDB_API_KEY:
        return None

    try:
        url = "https://api.themoviedb.org/3/search/movie"
        params = {"api_key": TMDB_API_KEY, "query": title}
        response = requests.get(url, params=params, timeout=5)
        response.raise_for_status()
        results = response.json().get('results', [])

        if results and results[0].get('poster_path'):
            return f"https://image.tmdb.org/t/p/w200{results[0]['poster_path']}"
    except requests.RequestException as e:
        print(f"Erro ao buscar pôster: {e}")
    except Exception as e:
        print(f"Erro inesperado: {e}")

    return None