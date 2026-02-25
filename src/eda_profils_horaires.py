import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

plt.style.use("seaborn-v0_8")

path = "data/validation-reseau-surface-profils-horaires-par-jour-type-1er-trimestre.csv"
df = pd.read_csv(path, sep=";", encoding="utf-8")

print("Aperçu des premières lignes :")
print(df.head())
print("\nInfos générales :")
print(df.info())
print("\nNoms de colonnes :")
print(df.columns)

colonnes = list(df.columns)
print("\nColonnes avant renommage :", colonnes)

if len(colonnes) >= 7:
    df = df.rename(columns={
        colonnes[0]: "code_reseau",
        colonnes[1]: "code_ligne",
        colonnes[2]: "code_arret",
        colonnes[3]: "libelle_ligne",
        colonnes[4]: "cat_jour",
        colonnes[5]: "tranche_horaire",
        colonnes[6]: "pourcentage_validations",
    })

print("\nColonnes après renommage :")
print(df.columns)
print(df.head())

print("\nValeurs manquantes :")
print(df.isna().sum())

print("\nStatistiques sur le pourcentage de validations :")
print(df["pourcentage_validations"].describe())

print("\nExemples de valeurs uniques :")
print("cat_jour :", df["cat_jour"].unique()[:10])
print("libelle_ligne :", df["libelle_ligne"].unique()[:10])

ligne = df["libelle_ligne"].unique()[0]
jour_type = df["cat_jour"].unique()[0]

df_ligne = df[(df["libelle_ligne"] == ligne) & (df["cat_jour"] == jour_type)]
df_ligne = df_ligne.sort_values("tranche_horaire")

plt.figure(figsize=(10, 4))
sns.lineplot(
    data=df_ligne,
    x="tranche_horaire",
    y="pourcentage_validations",
    marker="o"
)
plt.xticks(rotation=45)
plt.title(f"Profil horaire de la ligne '{ligne}' - jour type {jour_type}")
plt.tight_layout()
plt.show()

df_mean = (
    df.groupby(["cat_jour", "tranche_horaire"])["pourcentage_validations"]
      .mean()
      .reset_index()
)

df_mean = df_mean.sort_values("tranche_horaire")

plt.figure(figsize=(10, 5))
sns.lineplot(
    data=df_mean,
    x="tranche_horaire",
    y="pourcentage_validations",
    hue="cat_jour",
    marker="o"
)
plt.xticks(rotation=45)
plt.title("Profils horaires moyens par jour-type")
plt.tight_layout()
plt.show()

df.to_csv("data/profils_horaires_clean.csv", index=False)
print("\nDataset nettoyé sauvegardé dans data/profils_horaires_clean.csv")
