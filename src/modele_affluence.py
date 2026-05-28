import os
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib

# =====================================================
# 1) Modèle baseline : Régression linéaire
# =====================================================

# 1) Chargement des données
path = "data/model_input_validations.csv"
print(f"Chargement du fichier : {path}")

df = pd.read_csv(path)

print("Aperçu des données :")
print(df.head())
print("\nColonnes disponibles :")
print(df.columns)

# 2) Définition features / cible
target_col = "pourcentage_validations"

if target_col not in df.columns:
    raise ValueError(f"La colonne cible '{target_col}' n'existe pas dans le CSV.")

y = df[target_col]
X = df.drop(columns=[target_col])

print("\nTaille X :", X.shape)
print("Taille y :", y.shape)

# 3) Séparation des types de variables
categorical_cols = ["code_ligne", "libelle_ligne", "cat_jour", "tranche_horaire"]
numeric_cols = ["heure_debut"]

for col in categorical_cols + numeric_cols:
    if col not in X.columns:
        raise ValueError(f"Colonne manquante dans X : {col}")

# 4) Split train/test temporel
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    shuffle=False,
)

print("\nTaille X_train :", X_train.shape)
print("Taille X_test  :", X_test.shape)

# 5) Préprocessing
categorical_transformer = OneHotEncoder(handle_unknown="ignore")

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", categorical_transformer, categorical_cols),
        ("num", "passthrough", numeric_cols),
    ]
)

# ----- Modèle baseline : LinearRegression -----
lin_model = LinearRegression()

lin_pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", lin_model),
    ]
)

print("\nEntraînement du modèle de régression linéaire (baseline)...")
lin_pipeline.fit(X_train, y_train)

# 6) Évaluation baseline
y_pred_train_lin = lin_pipeline.predict(X_train)
y_pred_test_lin = lin_pipeline.predict(X_test)

mae_train_lin = mean_absolute_error(y_train, y_pred_train_lin)
rmse_train_lin = np.sqrt(mean_squared_error(y_train, y_pred_train_lin))

mae_test_lin = mean_absolute_error(y_test, y_pred_test_lin)
rmse_test_lin = np.sqrt(mean_squared_error(y_test, y_pred_test_lin))

print("\n=== Résultats régression linéaire (baseline) ===")
print(f"MAE train : {mae_train_lin:.3f}")
print(f"RMSE train : {rmse_train_lin:.3f}")
print(f"MAE test  : {mae_test_lin:.3f}")
print(f"RMSE test : {rmse_test_lin:.3f}")

# =====================================================
# 2) Modèle non linéaire : Arbre de décision
# =====================================================

print("\n\n=== Entraînement du modèle Arbre de décision ===")

tree_model = DecisionTreeRegressor(
    max_depth=10,        # profondeur limitée pour éviter trop d'overfitting
    min_samples_leaf=50,
    random_state=42,
)

tree_pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", tree_model),
    ]
)

tree_pipeline.fit(X_train, y_train)

y_pred_train_tree = tree_pipeline.predict(X_train)
y_pred_test_tree = tree_pipeline.predict(X_test)

mae_train_tree = mean_absolute_error(y_train, y_pred_train_tree)
rmse_train_tree = np.sqrt(mean_squared_error(y_train, y_pred_train_tree))

mae_test_tree = mean_absolute_error(y_test, y_pred_test_tree)
rmse_test_tree = np.sqrt(mean_squared_error(y_test, y_pred_test_tree))

print("\n=== Résultats Arbre de décision ===")
print(f"MAE train : {mae_train_tree:.3f}")
print(f"RMSE train : {rmse_train_tree:.3f}")
print(f"MAE test  : {mae_test_tree:.3f}")
print(f"RMSE test : {rmse_test_tree:.3f}")

# =====================================================
# 3) Modèle réseau de neurones : MLPRegressor
# =====================================================

print("\n\n=== Entraînement du modèle Réseau de neurones (MLP) ===")

mlp_model = MLPRegressor(
    hidden_layer_sizes=(64, 32),
    activation="relu",
    solver="adam",
    learning_rate_init=0.001,
    max_iter=300,
    random_state=42,
)

mlp_pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", mlp_model),
    ]
)

mlp_pipeline.fit(X_train, y_train)

y_pred_train_mlp = mlp_pipeline.predict(X_train)
y_pred_test_mlp = mlp_pipeline.predict(X_test)

mae_train_mlp = mean_absolute_error(y_train, y_pred_train_mlp)
rmse_train_mlp = np.sqrt(mean_squared_error(y_train, y_pred_train_mlp))
mae_test_mlp = mean_absolute_error(y_test, y_pred_test_mlp)
rmse_test_mlp = np.sqrt(mean_squared_error(y_test, y_pred_test_mlp))

r2_train_mlp = r2_score(y_train, y_pred_train_mlp)
r2_test_mlp = r2_score(y_test, y_pred_test_mlp)

print("\n=== Résultats Réseau de neurones (MLP) ===")
print(f"MAE train : {mae_train_mlp:.3f}")
print(f"RMSE train : {rmse_train_mlp:.3f}")
print(f"R² train  : {r2_train_mlp:.3f}")
print(f"MAE test  : {mae_test_mlp:.3f}")
print(f"RMSE test : {rmse_test_mlp:.3f}")
print(f"R² test   : {r2_test_mlp:.3f}")

# =====================================================
# 4) Sauvegarde des modèles + fonctions de prédiction
# =====================================================

os.makedirs("models", exist_ok=True)

joblib.dump(lin_pipeline,  "models/modele_affluence_lin.joblib")
joblib.dump(tree_pipeline, "models/modele_affluence_tree.joblib")
joblib.dump(mlp_pipeline,  "models/modele_affluence_mlp.joblib")

print("\nModèles sauvegardés dans le dossier 'models/'")

# On garde l'arbre comme modèle par défaut (comme avant)
best_model = tree_pipeline

def predire_affluence(code_ligne, libelle_ligne, cat_jour, tranche_horaire, heure_debut):
    """
    Fonction de prédiction simple pour un seul point (modèle par défaut : arbre).
    """
    data = {
        "code_ligne": [code_ligne],
        "libelle_ligne": [libelle_ligne],
        "cat_jour": [cat_jour],
        "tranche_horaire": [tranche_horaire],
        "heure_debut": [heure_debut],
    }
    df_input = pd.DataFrame(data)
    prediction = best_model.predict(df_input)[0]
    return prediction

# Variante : prédiction avec le réseau de neurones (MLP)
def predire_affluence_mlp(code_ligne, libelle_ligne, cat_jour, tranche_horaire, heure_debut):
    data = {
        "code_ligne": [code_ligne],
        "libelle_ligne": [libelle_ligne],
        "cat_jour": [cat_jour],
        "tranche_horaire": [tranche_horaire],
        "heure_debut": [heure_debut],
    }
    df_input = pd.DataFrame(data)
    prediction = mlp_pipeline.predict(df_input)[0]
    return prediction

# Petit test de la fonction de prédiction avec la première ligne du dataset
exemple = df.iloc[0]
y_true = exemple["pourcentage_validations"]

y_pred_exemple = predire_affluence(
    code_ligne=exemple["code_ligne"],
    libelle_ligne=exemple["libelle_ligne"],
    cat_jour=exemple["cat_jour"],
    tranche_horaire=exemple["tranche_horaire"],
    heure_debut=exemple["heure_debut"],
)

y_pred_exemple_mlp = predire_affluence_mlp(
    code_ligne=exemple["code_ligne"],
    libelle_ligne=exemple["libelle_ligne"],
    cat_jour=exemple["cat_jour"],
    tranche_horaire=exemple["tranche_horaire"],
    heure_debut=exemple["heure_debut"],
)

print("\n=== Test des fonctions de prédiction ===")
print("Valeur réelle           :", y_true)
print("Valeur prédite (arbre)  :", y_pred_exemple)
print("Valeur prédite (MLP NN) :", y_pred_exemple_mlp)