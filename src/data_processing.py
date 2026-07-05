# src/data_processing.py
import pandas as pd
import ast

import os

# raiz do projeto = uma pasta acima de src/
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW = os.path.join(PROJECT_ROOT, 'data', 'raw')

def safe_literal_eval(x):
    try:
        return ast.literal_eval(x)
    except (ValueError, SyntaxError):
        return []

def get_top_cast(cast_list, n=5):
    return [d['name'] for d in sorted(cast_list, key=lambda x: x['order'])[:n]]

def get_director(crew_list):

    for d in crew_list:
        if d['job'] == 'Director':
            return d['name']
    return None


def load_movies_metadata(path=None):
    path = path or os.path.join(DATA_RAW, 'movies_metadata.csv')
    movies = pd.read_csv(path, low_memory=False)
    
    movies['id'] = pd.to_numeric(movies['id'], errors='coerce')
    movies = movies.dropna(subset=['id'])
    movies['id'] = movies['id'].astype(int)
    
    # trata genres igual fizemos com keywords
    movies['genres'] = movies['genres'].apply(safe_literal_eval)
    movies['genre_names'] = movies['genres'].apply(lambda x: [d['name'] for d in x])
    
    return movies

def load_and_process_credits(path=None):
    path = path or os.path.join(DATA_RAW, 'credits.csv')
    """Carrega credits.csv e extrai cast/crew tratados."""
    credits = pd.read_csv(path)
    credits['cast'] = credits['cast'].apply(safe_literal_eval)
    credits['crew'] = credits['crew'].apply(safe_literal_eval)
    credits['top_cast'] = credits['cast'].apply(get_top_cast)
    credits['director'] = credits['crew'].apply(get_director)
    return credits[['id', 'top_cast', 'director']]  # já descarta o resto, economiza memória

# src/data_processing.py (continuação)

def load_keywords(path=None):
    path = path or os.path.join(DATA_RAW, 'keywords.csv')
    kw = pd.read_csv(path)
    kw['keywords'] = kw['keywords'].apply(safe_literal_eval)
    kw['keyword_names'] = kw['keywords'].apply(lambda x: [d['name'] for d in x])
    return kw[['id', 'keyword_names']]

def build_full_dataset():
    movies = load_movies_metadata()
    credits = load_and_process_credits()
    keywords = load_keywords()

    df = movies.merge(credits, on='id', how='left')
    df = df.merge(keywords, on='id', how='left')
    return df

def clean_list_column(items, lower=True):
    """Remove espaços e deixa em minúsculo pra evitar 'Tom Hanks' != 'tom hanks'"""
    if not isinstance(items, list):
        return []
    cleaned = [str(i).replace(" ", "").lower() if lower else str(i) for i in items]
    return cleaned


def create_text_soup(row):   # <- a que você mandou agora
    genres = clean_list_column(row.get('genre_names', []))
    cast = clean_list_column(row.get('top_cast', []))
    director = [str(row.get('director', '')).replace(" ", "").lower()] * 3
    keywords = clean_list_column(row.get('keyword_names', []))
    overview = str(row.get('overview', ''))
    return ' '.join(genres + cast + director + keywords) + ' ' + overview

def build_recommender_dataset():
    df = build_full_dataset()
    df['soup'] = df.apply(create_text_soup, axis=1)
    return df



# Pra ligar com ratings (se você for fazer collaborative filtering depois):

def load_links(path='data/raw/links.csv'):
    links = pd.read_csv(path)
    return links.dropna(subset=['tmdbId'])  # alguns filmes não têm tmdbId

def load_ratings_small(path='data/raw/ratings_small.csv'):
    return pd.read_csv(path)  # colunas: userId, movieId, rating, timestamp

# pra cruzar: ratings (movieId) -> links (movieId->tmdbId) -> movies_metadata (id)

def save_eda_dataset(output_dir=None):
    """Processa e salva o dataset completo pronto pra EDA (evita reprocessar toda vez)."""
    df = build_full_dataset()

    df['budget'] = pd.to_numeric(df['budget'], errors='coerce')
    df['revenue'] = pd.to_numeric(df['revenue'], errors='coerce')
    df['runtime'] = pd.to_numeric(df['runtime'], errors='coerce')
    df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
    df['release_year'] = df['release_date'].dt.year

    output_dir = output_dir or os.path.join(PROJECT_ROOT, 'data', 'processed')
    os.makedirs(output_dir, exist_ok=True)
    df.to_pickle(os.path.join(output_dir, 'eda_dataset.pkl'))
    print(f"Dataset de EDA salvo em {output_dir}")


def load_eda_dataset(input_dir=None):
    input_dir = input_dir or os.path.join(PROJECT_ROOT, 'data', 'processed')
    return pd.read_pickle(os.path.join(input_dir, 'eda_dataset.pkl'))