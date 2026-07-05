# app/pages/1_📊_Analise_Exploratoria.py
import streamlit as st
import pandas as pd
import plotly.express as px
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'src'))
from data_processing import load_eda_dataset
from ui_theme import inject_custom_css, section_header, insight_box, fact_card_html, style_fig, format_currency

st.set_page_config(page_title="Análise Exploratória", page_icon="📊", layout="wide")
inject_custom_css()

st.title("📊 PAINEL DE DADOS")
st.caption("Explore tendências de gênero, bilheteria, avaliações e elenco no dataset de filmes.")


@st.cache_data
def load_eda_data():
    df = load_eda_dataset()
    df['vote_count'] = pd.to_numeric(df['vote_count'], errors='coerce')
    return df


df = load_eda_data()


def sample_for_plot(data, max_points=4000):
    if len(data) > max_points:
        return data.sample(max_points, random_state=42)
    return data


# ============ FILTROS ============
st.sidebar.header("🔍 Filtros")

min_year = int(df['release_year'].min(skipna=True))
max_year = int(df['release_year'].max(skipna=True))
year_range = st.sidebar.slider("Período de lançamento", min_year, max_year, (1990, max_year))

all_genres = sorted(df['genre_names'].explode().dropna().unique())
selected_genres = st.sidebar.multiselect("Gênero", all_genres, default=[])

all_languages = sorted(df['original_language'].dropna().unique())
selected_languages = st.sidebar.multiselect("Idioma original", all_languages, default=[])

min_runtime, max_runtime = st.sidebar.slider("Duração (minutos)", 0, 240, (0, 240))

min_votes = st.sidebar.slider("Mínimo de votos", 0, 1000, 50)
min_rating = st.sidebar.slider("Nota mínima", 0.0, 10.0, 0.0, step=0.5)

director_counts = df['director'].value_counts()
frequent_directors = sorted(director_counts[director_counts >= 5].index.tolist())
selected_directors = st.sidebar.multiselect("Diretor (com 5+ filmes)", frequent_directors, default=[])

# aplica filtros
df_filtered = df[
    (df['release_year'] >= year_range[0]) & (df['release_year'] <= year_range[1]) &
    (df['runtime'].between(min_runtime, max_runtime)) &
    (df['vote_count'].fillna(0) >= min_votes) &
    (df['vote_average'].fillna(0) >= min_rating)
]

if selected_genres:
    df_filtered = df_filtered[df_filtered['genre_names'].apply(
        lambda genres: any(g in genres for g in selected_genres) if isinstance(genres, list) else False
    )]

if selected_languages:
    df_filtered = df_filtered[df_filtered['original_language'].isin(selected_languages)]

if selected_directors:
    df_filtered = df_filtered[df_filtered['director'].isin(selected_directors)]

st.write(f"Mostrando **{len(df_filtered):,}** filmes (de {len(df):,} totais)")

if len(df_filtered) == 0:
    st.warning("Nenhum filme corresponde aos filtros selecionados. Tente ajustar os critérios.")
    st.stop()

# ============ KPIs ============
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total de filmes", f"{len(df_filtered):,}")
col2.metric("Nota média", f"{df_filtered['vote_average'].mean():.1f}")
col3.metric("Orçamento médio", format_currency(df_filtered['budget'].mean()))
col4.metric("Receita média", format_currency(df_filtered['revenue'].mean()))
col5.metric("Duração média", f"{df_filtered['runtime'].mean():.0f} min")

# ============ CURIOSIDADES ============
section_header("🍿 Curiosidades do recorte selecionado")

df_fin = df_filtered[(df_filtered['budget'] > 1000) & (df_filtered['revenue'] > 1000)]
df_voted = df_filtered[df_filtered['vote_count'].fillna(0) >= 100]

top_grossing = df_fin.nlargest(1, 'revenue').iloc[0] if len(df_fin) else None
top_rated = df_voted.nlargest(1, 'vote_average').iloc[0] if len(df_voted) else None
top_director = df_filtered['director'].value_counts().idxmax() if df_filtered['director'].notna().any() else "N/A"
top_director_count = df_filtered['director'].value_counts().max() if df_filtered['director'].notna().any() else 0
longest_movie = df_filtered.nlargest(1, 'runtime').iloc[0] if df_filtered['runtime'].notna().any() else None
top_genre_overall = df_filtered['genre_names'].explode().value_counts().idxmax() if len(df_filtered) else "N/A"

fc1, fc2, fc3, fc4, fc5, fc6 = st.columns(6)
with fc1:
    st.markdown(fact_card_html("Maior bilheteria",
                f"{top_grossing['title'][:20]}..." if top_grossing is not None else "N/A"), unsafe_allow_html=True)
with fc2:
    st.markdown(fact_card_html("Nota mais alta (100+ votos)",
                f"{top_rated['title'][:20]}..." if top_rated is not None else "N/A"), unsafe_allow_html=True)
with fc3:
    st.markdown(fact_card_html("Diretor mais prolífico", f"{top_director} ({top_director_count})"), unsafe_allow_html=True)
with fc4:
    st.markdown(fact_card_html("Filme mais longo",
                f"{longest_movie['title'][:20]}..." if longest_movie is not None else "N/A"), unsafe_allow_html=True)
with fc5:
    st.markdown(fact_card_html("Gênero predominante", top_genre_overall), unsafe_allow_html=True)
with fc6:
    st.markdown(fact_card_html("Receita total (com dados)", format_currency(df_fin['revenue'].sum())), unsafe_allow_html=True)

st.write("")

# ============ ABAS ============
tab1, tab2, tab3, tab4 = st.tabs(["🎬 Visão Geral", "💰 Financeiro", "⭐ Avaliações", "🎭 Elenco & Equipe"])

# --- TAB 1: VISÃO GERAL ---
with tab1:
    section_header("Filmes lançados por ano")
    movies_per_year = df_filtered.groupby('release_year').size().reset_index(name='count')
    fig1 = px.line(movies_per_year, x='release_year', y='count',
                    labels={'release_year': 'Ano', 'count': 'Quantidade de filmes'})
    st.plotly_chart(style_fig(fig1), use_container_width=True)

    peak_year = movies_per_year.loc[movies_per_year['count'].idxmax(), 'release_year']
    peak_count = movies_per_year['count'].max()
    insight_box(f"o ano com mais lançamentos no recorte foi <b>{int(peak_year)}</b>, com "
                f"<b>{peak_count}</b> filmes. A produção cinematográfica cresceu de forma consistente "
                f"ao longo das décadas, refletindo a expansão e barateamento da produção audiovisual.")

    section_header("Gêneros mais comuns")
    genre_counts = df_filtered['genre_names'].explode().value_counts().head(15).reset_index()
    genre_counts.columns = ['genre', 'count']
    fig2 = px.bar(genre_counts, x='count', y='genre', orientation='h',
                   labels={'count': 'Quantidade de filmes', 'genre': 'Gênero'})
    fig2.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(style_fig(fig2), use_container_width=True)

    top_genre = genre_counts.iloc[0]['genre']
    top_genre_pct = genre_counts.iloc[0]['count'] / len(df_filtered) * 100
    insight_box(f"<b>{top_genre}</b> é o gênero mais frequente, presente em ~{top_genre_pct:.0f}% "
                f"dos filmes do recorte. Filmes costumam ter múltiplos gêneros simultâneos "
                f"(ex: Ação + Aventura), então a soma das barras passa de 100%.")

    section_header("Idiomas mais comuns")
    lang_counts = df_filtered['original_language'].value_counts().head(8).reset_index()
    lang_counts.columns = ['language', 'count']
    fig3 = px.pie(lang_counts, names='language', values='count', hole=0.5)
    st.plotly_chart(style_fig(fig3), use_container_width=True)

    top_lang = lang_counts.iloc[0]['language']
    top_lang_pct = lang_counts.iloc[0]['count'] / len(df_filtered) * 100
    insight_box(f"o idioma original <b>'{top_lang}'</b> domina ~{top_lang_pct:.0f}% do recorte — "
                f"esperado, já que o TMDB tem forte viés de catalogação para produções em inglês.")

    section_header("Sazonalidade de lançamentos")
    month_counts = df_filtered['release_date'].dt.month.value_counts().sort_index().reset_index()
    month_counts.columns = ['month', 'count']
    month_names = ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez']
    month_counts['month_name'] = month_counts['month'].apply(lambda m: month_names[m-1])
    fig4 = px.bar(month_counts, x='month_name', y='count', labels={'month_name': 'Mês', 'count': 'Lançamentos'})
    st.plotly_chart(style_fig(fig4), use_container_width=True)

    peak_month = month_counts.loc[month_counts['count'].idxmax(), 'month_name']
    insight_box(f"<b>{peak_month}</b> é o mês com mais lançamentos no recorte. Estúdios costumam "
                f"concentrar lançamentos em janeiro (temporada de prêmios) e no meio do ano "
                f"(temporada de verão no hemisfério norte), meses de maior bilheteria potencial.")

# --- TAB 2: FINANCEIRO ---
with tab2:
    if len(df_fin) == 0:
        st.warning("Sem dados suficientes de orçamento/receita para esse filtro.")
    else:
        section_header("Orçamento vs Receita")
        fig5 = px.scatter(sample_for_plot(df_fin), x='budget', y='revenue', opacity=0.4,
                           hover_data=['title'],
                           labels={'budget': 'Orçamento ($)', 'revenue': 'Receita ($)'},
                           log_x=True, log_y=True)
        st.plotly_chart(style_fig(fig5), use_container_width=True)

        df_fin_roi = df_fin.copy()
        df_fin_roi['roi'] = df_fin_roi['revenue'] / df_fin_roi['budget']
        median_roi = df_fin_roi['roi'].median()
        profitable_pct = (df_fin_roi['roi'] > 1).mean() * 100
        insight_box(f"o ROI mediano é de <b>{median_roi:.1f}x</b> (cada $1 investido retorna "
                    f"~${median_roi:.1f}). ~{profitable_pct:.0f}% dos filmes com dados financeiros "
                    f"disponíveis tiveram receita maior que o orçamento. A maioria dos filmes no "
                    f"dataset tem budget/revenue zerados (dado ausente, não filme sem orçamento) — "
                    f"por isso esse gráfico usa só os {len(df_fin):,} filmes com valores reais.")

        section_header("Receita total por década")
        df_decade = df_fin.copy()
        df_decade['decade'] = (df_decade['release_year'] // 10 * 10).astype(int)
        revenue_by_decade = df_decade.groupby('decade')['revenue'].sum().reset_index()
        revenue_by_decade['decade_label'] = revenue_by_decade['decade'].astype(str) + "s"
        fig6 = px.bar(revenue_by_decade, x='decade_label', y='revenue',
                       labels={'decade_label': 'Década', 'revenue': 'Receita total ($)'})
        st.plotly_chart(style_fig(fig6), use_container_width=True)

        best_decade = revenue_by_decade.loc[revenue_by_decade['revenue'].idxmax(), 'decade_label']
        insight_box(f"a década de <b>{best_decade}</b> concentra a maior receita total no recorte — "
                    f"combinação de mais filmes produzidos e bilheterias infladas por inflação e "
                    f"mercados internacionais mais recentes.")

        section_header("Distribuição de orçamento")
        fig7 = px.histogram(df_fin, x='budget', nbins=30, log_x=True,
                             labels={'budget': 'Orçamento ($, escala log)'})
        st.plotly_chart(style_fig(fig7), use_container_width=True)
        insight_box(f"a distribuição de orçamento é bastante assimétrica: a mediana é "
                    f"{format_currency(df_fin['budget'].median())}, bem abaixo da média de "
                    f"{format_currency(df_fin['budget'].mean())} — sinal de que poucos blockbusters "
                    f"de orçamento altíssimo puxam a média para cima.")

        section_header("Top 10 maiores bilheterias")
        top_revenue_table = df_fin.nlargest(10, 'revenue')[['title', 'revenue', 'budget', 'release_year']]
        st.dataframe(
            top_revenue_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "title": "Filme",
                "revenue": st.column_config.NumberColumn("Receita", format="$%d"),
                "budget": st.column_config.NumberColumn("Orçamento", format="$%d"),
                "release_year": st.column_config.NumberColumn("Ano", format="%d"),
            }
        )

# --- TAB 3: AVALIAÇÕES ---
with tab3:
    section_header("Distribuição de notas")
    df_votes = df_filtered[df_filtered['vote_average'] > 0]
    fig8 = px.histogram(df_votes, x='vote_average', nbins=20, labels={'vote_average': 'Nota média'})
    st.plotly_chart(style_fig(fig8), use_container_width=True)

    if len(df_votes) > 0:
        mean_vote = df_votes['vote_average'].mean()
        std_vote = df_votes['vote_average'].std()
        insight_box(f"a nota média é <b>{mean_vote:.1f}</b> com desvio padrão de <b>{std_vote:.1f}</b> — "
                    f"a maioria dos filmes recebe avaliações moderadas; notas muito baixas ou muito "
                    f"altas são exceção, comportamento típico de distribuição com tendência central.")

    section_header("Duração vs Nota")
    df_runtime = df_filtered[(df_filtered['runtime'] > 0) & (df_filtered['vote_average'] > 0)]
    if len(df_runtime) > 0:
        fig9 = px.scatter(sample_for_plot(df_runtime), x='runtime', y='vote_average', opacity=0.3,
                           hover_data=['title'], trendline="lowess",
                           labels={'runtime': 'Duração (min)', 'vote_average': 'Nota média'})
        st.plotly_chart(style_fig(fig9), use_container_width=True)

        corr = df_runtime['runtime'].corr(df_runtime['vote_average'])
        direction = "positiva" if corr > 0 else "negativa"
        if corr > 0.1:
            explicacao = ("Filmes mais longos tendem a receber notas levemente melhores, "
                          "possivelmente porque duração maior costuma indicar dramas/épicos "
                          "mais elaborados e bem avaliados.")
        else:
            explicacao = ("A relação é fraca — duração isolada não parece ser um bom preditor "
                          "de qualidade percebida.")
        insight_box(f"a correlação entre duração e nota é <b>{corr:.2f}</b> ({direction}). {explicacao}")

    section_header("Popularidade vs Nota")
    df_pop = df_filtered[(df_filtered['vote_count'] > 0) & (df_filtered['vote_average'] > 0)]
    if len(df_pop) > 0:
        fig10 = px.scatter(sample_for_plot(df_pop), x='vote_count', y='vote_average', opacity=0.3,
                            hover_data=['title'], log_x=True,
                            labels={'vote_count': 'Número de votos (escala log)', 'vote_average': 'Nota média'})
        st.plotly_chart(style_fig(fig10), use_container_width=True)

        corr_pop = df_pop['vote_count'].corr(df_pop['vote_average'])
        insight_box(f"a correlação entre número de votos (popularidade) e nota é <b>{corr_pop:.2f}</b>. "
                    f"Filmes muito votados tendem a ter nota ligeiramente mais alta e estável — "
                    f"filmes pouco votados têm notas mais dispersas (poucos votos = mais ruído "
                    f"estatístico, um único voto extremo pesa muito).")

    section_header("Top 10 filmes mais bem avaliados (100+ votos)")
    top_rated_table = df_filtered[df_filtered['vote_count'].fillna(0) >= 100].nlargest(10, 'vote_average')[
        ['title', 'vote_average', 'vote_count', 'release_year', 'director']]
    st.dataframe(
        top_rated_table,
        use_container_width=True,
        hide_index=True,
        column_config={
            "title": "Filme",
            "vote_average": st.column_config.NumberColumn("Nota", format="%.1f"),
            "vote_count": st.column_config.NumberColumn("Votos", format="%d"),
            "release_year": st.column_config.NumberColumn("Ano", format="%d"),
            "director": "Diretor",
        }
    )

# --- TAB 4: ELENCO & EQUIPE ---
with tab4:
    section_header("Diretores mais bem avaliados (5+ filmes)")
    dir_stats = df_filtered.dropna(subset=['director']).groupby('director').agg(
        n_filmes=('title', 'count'),
        nota_media=('vote_average', 'mean')
    ).reset_index()
    dir_stats = dir_stats[dir_stats['n_filmes'] >= 5].sort_values('nota_media', ascending=False).head(10)

    if len(dir_stats) > 0:
        fig11 = px.bar(dir_stats, x='nota_media', y='director', orientation='h',
                        hover_data=['n_filmes'],
                        labels={'nota_media': 'Nota média', 'director': 'Diretor'})
        fig11.update_layout(yaxis={'categoryorder': 'total ascending'})
        st.plotly_chart(style_fig(fig11), use_container_width=True)

        best_dir = dir_stats.iloc[0]
        insight_box(f"<b>{best_dir['director']}</b> lidera com nota média de "
                    f"<b>{best_dir['nota_media']:.1f}</b> em {int(best_dir['n_filmes'])} filmes "
                    f"no recorte. O filtro de 5+ filmes evita que diretores com 1 filme aclamado "
                    f"apareçam artificialmente no topo.")
    else:
        st.info("Nenhum diretor com 5+ filmes nesse recorte de filtros.")

    section_header("Atores mais frequentes")
    actor_counts = df_filtered['top_cast'].explode().dropna().value_counts().head(15).reset_index()
    actor_counts.columns = ['actor', 'count']
    fig12 = px.bar(actor_counts, x='count', y='actor', orientation='h',
                    labels={'count': 'Aparições em elenco principal', 'actor': 'Ator/Atriz'})
    fig12.update_layout(yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(style_fig(fig12), use_container_width=True)

    if len(actor_counts) > 0:
        top_actor = actor_counts.iloc[0]
        insight_box(f"<b>{top_actor['actor']}</b> aparece no elenco principal (top 5 créditos) de "
                    f"<b>{top_actor['count']}</b> filmes do recorte — indicativo de carreira longa "
                    f"ou papéis recorrentes em franquias.")

    section_header("Diretores mais prolíficos")
    prolific_directors = df_filtered['director'].value_counts().head(10).reset_index()
    prolific_directors.columns = ['director', 'n_filmes']
    st.dataframe(prolific_directors, use_container_width=True, hide_index=True,
                 column_config={"director": "Diretor", "n_filmes": "Filmes no recorte"})