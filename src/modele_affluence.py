import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
import joblib
import os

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
print("\n=== Entrainement Arbre de decision (sans optimisation) ===")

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
# 5) OPTIMISATION : GridSearchCV sur l'arbre
# =====================================================
print("\n=== OPTIMISATION du modele avec GridSearchCV ===")
print("Recherche des meilleurs parametres en cours... (patience ~1-2 min)")

param_grid = {
    "model__max_depth":        [5, 10, 15, 20],
    "model__min_samples_leaf": [10, 25, 50, 100],
    "model__min_samples_split":[2, 10, 20],
}

grid_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("model", DecisionTreeRegressor(random_state=42)),
])

grid_search = GridSearchCV(
    grid_pipeline,
    param_grid,
    cv=5,
    scoring="neg_mean_absolute_error",
    n_jobs=-1,
    verbose=1,
)

grid_search.fit(X_train, y_train)

print("\n>>> Meilleurs parametres trouves :")
print(grid_search.best_params_)

best_model = grid_search.best_estimator_

mae_test_opt  = mean_absolute_error(y_test, best_model.predict(X_test))
rmse_test_opt = np.sqrt(mean_squared_error(y_test, best_model.predict(X_test)))

print(f"\nMAE test (optimise)  : {mae_test_opt:.3f}")
print(f"RMSE test (optimise) : {rmse_test_opt:.3f}")

# =====================================================
# 6) Comparaison des modeles
# =====================================================
print("\n=== COMPARAISON DES MODELES ===")
print(f"{'Modele':<35} {'MAE test':>10} {'RMSE test':>10}")
print("-" * 57)
print(f"{'Regression lineaire (baseline)':<35} {mae_test_lin:>10.3f} {rmse_test_lin:>10.3f}")
print(f"{'Arbre de decision (sans optim)':<35} {mae_test_tree:>10.3f} {rmse_test_tree:>10.3f}")
print(f"{'Arbre de decision (optimise)':<35} {mae_test_opt:>10.3f} {rmse_test_opt:>10.3f}")

amelioration = mae_test_tree - mae_test_opt
print(f"\nAmelioration grace a l'optimisation : {amelioration:.3f} MAE")

# =====================================================
# 7) Cross-validation sur le meilleur modele
# =====================================================
print("\n=== CROSS-VALIDATION (5 folds) sur le modele optimise ===")
cv_scores = cross_val_score(best_model, X_train, y_train, cv=5, scoring="neg_mean_absolute_error", n_jobs=-1)
cv_mae = -cv_scores
print(f"MAE par fold : {cv_mae.round(3)}")
print(f"MAE moyenne  : {cv_mae.mean():.3f} (+/- {cv_mae.std():.3f})")

# =====================================================
# 8) Sauvegarde du meilleur modele
# =====================================================
os.makedirs("models", exist_ok=True)
model_path = "models/modele_affluence_tree.joblib"
joblib.dump(best_model, model_path)
print(f"\nModele optimise sauvegarde dans : {model_path}")

# =====================================================
# 9) Fonction de prediction
# =====================================================
def predire_affluence(code_ligne, libelle_ligne, cat_jour, tranche_horaire, heure_debut):
    data = {
        "code_ligne":      [code_ligne],
        "libelle_ligne":   [libelle_ligne],
        "cat_jour":        [cat_jour],
        "tranche_horaire": [tranche_horaire],
        "heure_debut":     [heure_debut],
    }
    df_input = pd.DataFrame(data)
    return best_model.predict(df_input)[0]

# Test
exemple = df.iloc[0]
y_pred = predire_affluence(
    exemple["code_ligne"], exemple["libelle_ligne"],
    exemple["cat_jour"], exemple["tranche_horaire"], exemple["heure_debut"]
)
print(f"\n=== Test de prediction ===")
print(f"Valeur reelle  : {exemple['pourcentage_validations']}")
print(f"Valeur predite : {y_pred:.3f}")
