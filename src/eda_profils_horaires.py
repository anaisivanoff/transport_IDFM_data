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

ligne = df["libelle_ligne"].unique()[0]
jour_type = df["cat_jour"].unique()[0]

df_ligne = df[(df["libelle_ligne"] == ligne) & (df["cat_jour"] == jour_type)]
df_ligne = df_ligne.sort_values("tranche_horaire")

total_ligne_jour = df_ligne["pourcentage_validations"].sum()
print("Somme des pourcentages pour la ligne et le jour-type sélectionnés :", total_ligne_jour)

plt.figure(figsize=(10, 4))
sns.lineplot(
    data=df_ligne,
    x="tranche_horaire",
    y="pourcentage_validations",
    marker="o"
)
plt.xticks(rotation=45)
plt.ylabel("Part des validations de la journée (%)")
plt.title(
    f"Répartition horaire des validations\n"
    f"Ligne '{ligne}' – jour-type {jour_type}\n"
    f"(somme sur la journée ≈ {total_ligne_jour:.1f} %)"
)

plt.tight_layout()
plt.show()
