import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

plt.style.use("seaborn-v0_8")

path = "data/validation-reseau-surface-profils-horaires-par-jour-type-1er-trimestre (1).csv"
print("Chemin utilisé :", path)

df = pd.read_csv(path, sep=";", encoding="utf-8")
colonnes = list(df.columns)

if len(colonnes) >= 8:
    df = df.rename(columns={
        "CODE_STIF_TRNS": "code_reseau",
        "CODE_STIF_RES": "code_res",
        "CODE_STIF_LIGNE": "code_ligne",
        "LIBELLE_LIGNE": "libelle_ligne",
        "ID_GROUPOFLIGNE": "id_groupe_ligne",
        "CAT_JOUR": "cat_jour",
        "TRNC_HORR_60": "tranche_horaire",
        "Pourcentage_validations": "pourcentage_validations",
    })

df["pourcentage_validations"] = pd.to_numeric(
    df["pourcentage_validations"],
    errors="coerce"
)

print("Aperçu des premières lignes :")
print(df.head())
print("\nInfos générales :")
print(df.info())
print("\nNoms de colonnes :")
print(df.columns)

print("\nValeurs manquantes :")
print(df.isna().sum())

print("\nStatistiques sur le pourcentage de validations :")
print(df["pourcentage_validations"].describe())

print("\nExemples de valeurs uniques :")
print("cat_jour :", df["cat_jour"].unique()[:10])
print("libelle_ligne :", df["libelle_ligne"].unique()[:10])

# Mise en ordre des tranches horaires de 00h à 23h
# On extrait l'heure de début de la tranche (ex: "7H-8H" -> 7) pour trier correctement
df["heure_debut"] = df["tranche_horaire"].str.extract(r"^(\d+)H").astype(int)

ligne = df["libelle_ligne"].unique()[0]
jour_type = df["cat_jour"].unique()[0]

df_ligne = df[(df["libelle_ligne"] == ligne) & (df["cat_jour"] == jour_type)]
df_ligne = df_ligne.sort_values("heure_debut")

plt.figure(figsize=(10, 4))
sns.lineplot(
    data=df_ligne,
    x="tranche_horaire",
    y="pourcentage_validations",
    marker="o"
)
plt.xticks(rotation=45)
plt.ylabel("Validations journalières (%)")
plt.title(
    f"Répartition horaire des validations (réseau de surface bus/tram IDFM)\n"
    f"Ligne : {ligne}\n"
    f"Type de jour : {jour_type}"
)
plt.tight_layout()
plt.show()

df_mean = (
    df.groupby(["cat_jour", "tranche_horaire", "heure_debut"])["pourcentage_validations"]
      .mean()
      .reset_index()
)

df_mean = df_mean.sort_values("heure_debut")

plt.figure(figsize=(10, 5))
sns.lineplot(
    data=df_mean,
    x="tranche_horaire",
    y="pourcentage_validations",
    hue="cat_jour",
    marker="o"
)
plt.xticks(rotation=45)
plt.ylabel("Validations journalières (%)")
plt.title("Profils horaires moyens par jour-type")
plt.tight_layout()
plt.show()

# Nettoyage : suppression des lignes avec pourcentage manquant ou négatif
df_clean = df.dropna(subset=["pourcentage_validations"])
df_clean = df_clean[df_clean["pourcentage_validations"] >= 0]

print("\nLignes avant nettoyage :", len(df))
print("Lignes après nettoyage :", len(df_clean))
print("\nNaN restants dans pourcentage_validations :", df_clean["pourcentage_validations"].isna().sum())
print("Valeurs négatives dans pourcentage_validations :", (df_clean["pourcentage_validations"] < 0).sum())

# On ne garde que les colonnes utiles pour la suite (profil + modèle)
df_clean = df_clean[[
    "code_ligne",
    "libelle_ligne",
    "cat_jour",
    "tranche_horaire",
    "heure_debut",
    "pourcentage_validations"
]]

# Dataset nettoyé global
df_clean.to_csv("data/profils_horaires_clean.csv", index=False)
print("\nDataset nettoyé sauvegardé dans data/profils_horaires_clean.csv")

# Dataset d'entrée pour le modèle (Personne 2)
model_input = df_clean.copy()
model_input.to_csv("data/model_input_validations.csv", index=False)
print("Dataset d'entrée modèle sauvegardé dans data/model_input_validations.csv")



# Différence entre les deux :

# Premier graphique
# Filtre sur une seule ligne (libelle_ligne choisi) et un seul type de jour (cat_jour).
# Affiche le profil horaire de cette ligne uniquement.




# Deuxième graphique
# Utilise toutes les lignes de ta base.
# Pour chaque type de jour et chaque tranche horaire, calcule la moyenne de pourcentage_validations sur toutes ces lignes.
# Résultat : un profil horaire moyen du réseau de surface (bus/tram) par type de jour, toujours basé sur ton CSV.



# profil horaire d’une ligne pour un type de jour,
# profils horaires moyens par type de jour.


df_pointe = df[(df["cat_jour"] == "JOHV") & (df["tranche_horaire"] == "7H-8H")]

df_top10 = (
    df_pointe.groupby(["code_ligne", "libelle_ligne"])["pourcentage_validations"]
    .sum()
    .reset_index()
    .sort_values("pourcentage_validations", ascending=False)
    .head(10)
)

df_top10["pourcentage_affiche"] = df_top10["pourcentage_validations"].clip(upper=100)

plt.figure(figsize=(10, 6))
sns.barplot(
    data=df_top10,
    x="pourcentage_affiche",
    y="libelle_ligne",
    orient="h"
)
plt.xlabel("Indicateur de validations (0–100)")
plt.ylabel("Ligne")
plt.title("Top 10 lignes en heure de pointe (7H-8H, jours ouvrés JOHV)")
plt.xlim(0, 100)
plt.tight_layout()
plt.show()


df_heat = (
    df.groupby(["cat_jour", "heure_debut"])["pourcentage_validations"]
      .mean()
      .reset_index()
)

df_heat = df_heat.sort_values("heure_debut")
df_pivot = df_heat.pivot(index="cat_jour", columns="heure_debut", values="pourcentage_validations")

plt.figure(figsize=(14, 4))
sns.heatmap(
    df_pivot,
    cmap="magma",
    cbar_kws={"label": "Validations journalières moyennes (%)"}
)
plt.xlabel("Heure de début de tranche")
plt.ylabel("Type de jour")
plt.title("Heatmap des validations moyennes par type de jour et par heure")

heures = df_pivot.columns.tolist()
plt.xticks(
    ticks=range(len(heures)),
    labels=[f"{h:02d}h" for h in heures],
    rotation=0
)

plt.tight_layout()
plt.show()
