import joblib
import pandas as pd

model_path = "models/modele_affluence_tree.joblib"
print(f"Chargement du modèle depuis : {model_path}")
model = joblib.load(model_path)

def predire_affluence(code_ligne, libelle_ligne, cat_jour, tranche_horaire, heure_debut):
    data = {
        "code_ligne": [code_ligne],
        "libelle_ligne": [libelle_ligne],
        "cat_jour": [cat_jour],
        "tranche_horaire": [tranche_horaire],
        "heure_debut": [heure_debut],
    }
    df_input = pd.DataFrame(data)
    y_pred = model.predict(df_input)[0]
    return y_pred

# Exemple : on réutilise la première ligne du dataset
df = pd.read_csv("data/model_input_validations.csv")
exemple = df.iloc[0]

y_true = exemple["pourcentage_validations"]
y_pred = predire_affluence(
    code_ligne=exemple["code_ligne"],
    libelle_ligne=exemple["libelle_ligne"],
    cat_jour=exemple["cat_jour"],
    tranche_horaire=exemple["tranche_horaire"],
    heure_debut=exemple["heure_debut"],
)

print("\n=== Démo prédiction (script séparé) ===")
print("Valeur réelle  :", y_true)
print("Valeur prédite :", y_pred)
