# src/model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.preprocessing import MultiLabelBinarizer

def prepare_modeling_data(df):
    """Filtra e prepara dados pra modelo de previsão de receita."""
    data = df.copy()
    
    # converte budget e revenue pra numérico (vêm como string, com possível lixo)
    data['budget'] = pd.to_numeric(data['budget'], errors='coerce')
    data['revenue'] = pd.to_numeric(data['revenue'], errors='coerce')
    data['runtime'] = pd.to_numeric(data['runtime'], errors='coerce')
    
    # remove linhas onde a conversão falhou (viraram NaN)
    data = data.dropna(subset=['budget', 'revenue', 'runtime'])
    
    # remove filmes sem budget/revenue real (são a maioria dos zeros = dado faltante, não filme gratuito)
    data = data[(data['budget'] > 1000) & (data['revenue'] > 1000)]
    
    # remove duração inválida
    data = data[data['runtime'] > 0]
    
    # extrai mês de lançamento (sazonalidade importa: verão/fim de ano vendem mais)
    data['release_date'] = pd.to_datetime(data['release_date'], errors='coerce')
    data = data.dropna(subset=['release_date'])
    data['release_month'] = data['release_date'].dt.month
    data['release_year'] = data['release_date'].dt.year
    
    # log transform pra reduzir assimetria
    data['log_budget'] = np.log1p(data['budget'])
    data['log_revenue'] = np.log1p(data['revenue'])
    
    return data

def build_features(data):
    """Monta a matriz de features (X) e target (y)."""
    # one-hot encoding pra gêneros (multi-label, um filme pode ter vários)
    mlb = MultiLabelBinarizer()
    genre_dummies = pd.DataFrame(
        mlb.fit_transform(data['genre_names']),
        columns=mlb.classes_,
        index=data.index
    )
    
    features = pd.concat([
        data[['log_budget', 'runtime', 'release_month', 'release_year', 'popularity']],
        genre_dummies
    ], axis=1)
    
    target = data['log_revenue']
    
    return features, target, mlb

def train_model(X, y, test_size=0.2, random_state=42):
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    
    model = RandomForestRegressor(n_estimators=200, max_depth=15, random_state=random_state, n_jobs=-1)
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"MAE (log scale): {mae:.3f}")
    print(f"R²: {r2:.3f}")
    
    return model, X_test, y_test, y_pred


