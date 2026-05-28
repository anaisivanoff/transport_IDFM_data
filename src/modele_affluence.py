import os
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib


# =====================================================
# 1) Chargement des donnees
# =====================================================
path = "data/model_input_validations.csv"
print(f"Chargement du fichier : {path}")
df = pd.read_csv(path)

print("Apercu des donnees :")
print(df.head())

target_col = "pourcentage_validations"
y = df[target_col]
X = df.drop(columns=[target_col])

categorical_cols = ["code_ligne", "libelle_ligne", "cat_jour", "tranche_horaire"]
numeric_cols = ["heure_debut"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

print(f"\nTaille X_train : {X_train.shape}")
print(f"Taille X_test  : {X_test.shape}")

# =====================================================
# 2) Preprocessing
# =====================================================
categorical_transformer = OneHotEncoder(handle_unknown="ignore")

preprocessor = ColumnTransformer(
    transformers=[
        ("cat", categorical_transformer, categorical_cols),
        ("num", "passthrough", numeric_cols),
    ]
)

# =====================================================
# 3) Modele baseline : Regression lineaire
# =====================================================
print("\n=== Entrainement Regression lineaire (baseline) ===")

lin_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("model", LinearRegression()),
])

lin_pipeline.fit(X_train, y_train)

mae_test_lin  = mean_absolute_error(y_test, lin_pipeline.predict(X_test))
rmse_test_lin = np.sqrt(mean_squared_error(y_test, lin_pipeline.predict(X_test)))

print(f"MAE test  : {mae_test_lin:.3f}")
print(f"RMSE test : {rmse_test_lin:.3f}")

# =====================================================
# 4) Modele Arbre de decision (sans optimisation)
# =====================================================

print("\n\n=== Entraînement du modèle Arbre de décision ===")

tree_model = DecisionTreeRegressor(
    max_depth=10,       # profondeur limitée pour éviter trop d'overfitting
    min_samples_leaf=50,
    random_state=42,
)

tree_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("model", DecisionTreeRegressor(max_depth=10, min_samples_leaf=50, random_state=42)),
])

tree_pipeline.fit(X_train, y_train)

mae_test_tree  = mean_absolute_error(y_test, tree_pipeline.predict(X_test))
rmse_test_tree = np.sqrt(mean_squared_error(y_test, tree_pipeline.predict(X_test)))

print(f"MAE test  : {mae_test_tree:.3f}")
print(f"RMSE test : {rmse_test_tree:.3f}")


# =====================================================
# 3) Sauvegarde du meilleur modèle + fonction de prédiction
# =====================================================

# On choisit l'arbre comme modèle final (meilleur MAE test dans ton exécution)
best_model = tree_pipeline

model_path = "models/modele_affluence_tree.joblib"
import os
os.makedirs("models", exist_ok=True)
joblib.dump(best_model, model_path)

print(f"\nModèle sauvegardé dans : {model_path}")


def predire_affluence(code_ligne, libelle_ligne, cat_jour, tranche_horaire, heure_debut):
    """
    Fonction de prédiction simple pour un seul point.
    Les paramètres doivent correspondre aux colonnes du CSV.
    """
    # Création d'un DataFrame avec une seule ligne
    data = {
        "code_ligne":      [code_ligne],
        "libelle_ligne":   [libelle_ligne],
        "cat_jour":        [cat_jour],
        "tranche_horaire": [tranche_horaire],
        "heure_debut":     [heure_debut],
    }
    df_input = pd.DataFrame(data)

    # Utilisation du même pipeline (préprocessing + modèle)
    prediction = best_model.predict(df_input)[0]
    return prediction


# Test
exemple = df.iloc[0]
y_pred = predire_affluence(
    exemple["code_ligne"], exemple["libelle_ligne"],
    exemple["cat_jour"], exemple["tranche_horaire"], exemple["heure_debut"]
)

print("\n=== Test de la fonction predire_affluence ===")
print("Valeur réelle  :", y_true)
print("Valeur prédite :", y_pred_exemple)
