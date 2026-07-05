# 🎬 CineMatch — Sistema de Recomendação de Filmes

Dashboard interativo de recomendação e análise exploratória de filmes, construído com Python, scikit-learn e Streamlit. Projeto de portfólio para vagas de Ciência de Dados / Machine Learning.

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikit-learn)

![Dashboard](imagens/tela1.png)
![Dashboard](imagens/tela2.png)
![Dashboard](imagens/tela3.png)

## 🧠 Sobre o projeto

O CineMatch é um sistema completo de recomendação de filmes construído a partir do dataset [The Movies Dataset](https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset) (Kaggle), cobrindo todo o pipeline de um projeto de dados: tratamento de dados brutos, engenharia de features com NLP, modelagem de similaridade e um dashboard interativo para consumo do modelo.

O projeto foi pensado para demonstrar, na prática, habilidades usadas no dia a dia de Ciência de Dados:

- Limpeza e tratamento de dados reais e "sujos" (JSON malformado, tipos inconsistentes, dados ausentes)
- Engenharia de features para NLP (TF-IDF)
- Sistema de recomendação por conteúdo (content-based filtering)
- Análise exploratória de dados com storytelling (gráficos + insights)
- Consumo de API externa (TMDB) com fallback
- Construção de dashboard interativo com Streamlit

## ✨ Funcionalidades

### 🎯 Recomendador de filmes
- Recomenda filmes similares com base em gênero, elenco, diretor, palavras-chave e sinopse
- Motor: TF-IDF + similaridade de cosseno, calculada sob demanda (sem carregar matriz completa em memória — roda bem até com 6GB de RAM)
- Busca automática de pôster via API do TMDB, com cache de 24h

### 📊 Painel de análise exploratória
- 4 seções: Visão Geral, Financeiro, Avaliações e Elenco & Equipe
- Filtros interativos: período, gênero, idioma, duração, nota mínima, volume de votos, diretor
- Insights automáticos e dinâmicos, recalculados conforme os filtros aplicados
- Cards de curiosidades (maior bilheteria, diretor mais prolífico, filme mais longo, etc.)

### 📈 Modelo preditivo (notebook)
- Modelo de regressão (Random Forest) para prever receita de bilheteria a partir de orçamento, gênero, duração e sazonalidade
- Disponível em `notebooks/03_modeling.ipynb` — ainda não integrado ao dashboard (ver Melhorias Futuras)

## 🛠️ Stack técnica

| Categoria | Ferramentas |
|---|---|
| Linguagem | Python 3.11 |
| Dados | pandas, NumPy |
| Machine Learning | scikit-learn (TF-IDF, cosine similarity, Random Forest) |
| Visualização | Plotly |
| Dashboard | Streamlit |
| API externa | TMDB API |
| Ambiente | Jupyter Notebook |

## 📂 Estrutura do projeto

```
movie-project/
├── app/
│   ├── streamlit_app.py              # Página principal (recomendador)
│   └── pages/
│       └── 1_📊_Analise_Exploratoria.py
├── data/
│   ├── raw/                          # CSVs originais (não versionado)
│   └── processed/                    # Dados/pickles processados (não versionado)
├── notebooks/
│   ├── 01_eda.ipynb
│   ├── 02_feature_engineering.ipynb
│   ├── 03_recommender.ipynb
│   └── 03_modeling.ipynb
├── src/
│   ├── data_processing.py            # Carga, limpeza e merge dos dados
│   ├── recommender.py                # Motor de recomendação (TF-IDF)
│   ├── model.py                      # Modelo preditivo de receita
│   └── ui_theme.py                   # Tema visual do dashboard
├── .env                               # TMDB_API_KEY (não versionado)
├── .gitignore
├── requirements.txt
└── README.md
```

## 🚀 Como rodar localmente

### 1. Clone o repositório
```bash
git clone https://github.com/[seu-usuario]/movie-project.git
cd movie-project
```

### 2. Crie um ambiente virtual e instale as dependências
```bash
python -m venv venv
venv\Scripts\activate      # Windows
pip install -r requirements.txt
```
> Se ainda não tiver o `requirements.txt`, gere um com `pip freeze > requirements.txt`.

### 3. Baixe o dataset
Baixe o [The Movies Dataset](https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset) no Kaggle e coloque os arquivos `movies_metadata.csv`, `credits.csv`, `keywords.csv` e `links.csv` em `data/raw/`.

### 4. Configure a API do TMDB
Crie uma conta gratuita em [themoviedb.org](https://www.themoviedb.org/), gere uma API Key e crie um arquivo `.env` na raiz do projeto:
```
TMDB_API_KEY=sua_chave_aqui
```

### 5. Gere os dados processados
Rode os notebooks `02_feature_engineering.ipynb` e `03_recommender.ipynb` (nessa ordem) para gerar os arquivos em `data/processed/`.

### 6. Rode o app
```bash
streamlit run app/streamlit_app.py
```

## 🔮 Melhorias futuras

- [ ] Integrar o modelo preditivo de receita ao dashboard
- [ ] Collaborative filtering com `ratings.csv` (MovieLens)
- [ ] Testar Gradient Boosting (XGBoost/LightGBM) no modelo preditivo
- [ ] Deploy no Streamlit Community Cloud
- [ ] Testes automatizados para as funções em `src/`

## 📊 Fonte dos dados

Dataset: [The Movies Dataset](https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset) por Rounak Banik (Kaggle), com metadados originalmente do [TMDB](https://www.themoviedb.org/).

> This product uses the TMDB API but is not endorsed or certified by TMDB.

## 👤 Autor

**[Seu Nome]**
[LinkedIn](https://linkedin.com/in/seu-perfil) · [GitHub](https://github.com/seu-usuario)

## 📝 Licença

Este projeto está sob a licença MIT — veja o arquivo [LICENSE](LICENSE) para mais detalhes.
