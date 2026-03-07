import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# ─────────────────────────────────────────────
# CONFIG PAGE
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Affluence Transports IDFM",
    page_icon="🚌",
    layout="wide",
)

st.markdown("""
    <style>
        .main { background-color: #0f1117; }
        h1, h2, h3 { color: #00c6ff; }
        .stMetric label { color: #aaaaaa; }
        .stMetric value { color: #ffffff; }
    </style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CHARGEMENT DONNÉES
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    path_clean = "data/profils_horaires_clean.csv"
    path_raw   = "data/model_input_validations.csv"

    if os.path.exists(path_clean):
        df = pd.read_csv(path_clean)
    elif os.path.exists(path_raw):
        df = pd.read_csv(path_raw)
    else:
        st.error("❌ Aucun fichier de données trouvé dans /data")
        st.stop()

    # S'assurer que heure_debut existe
    if "heure_debut" not in df.columns:
        df["heure_debut"] = df["tranche_horaire"].str.extract(r"^(\d+)H").astype(int)

    return df

df = load_data()

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.title("🚌 Dashboard — Affluence Transports Publics IDFM")
st.markdown("**Réseau de surface (Bus / Tram) — 1er trimestre**")
st.markdown("---")

# ─────────────────────────────────────────────
# MÉTRIQUES GLOBALES
# ─────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)
col1.metric("📊 Lignes disponibles", df["libelle_ligne"].nunique())
col2.metric("📅 Types de jours",     df["cat_jour"].nunique())
col3.metric("🕐 Tranches horaires",  df["tranche_horaire"].nunique())
col4.metric("🔢 Observations",       f"{len(df):,}")

st.markdown("---")

# ─────────────────────────────────────────────
# FILTRES SIDEBAR
# ─────────────────────────────────────────────
st.sidebar.header("🎛️ Filtres")

lignes_dispo = sorted(df["libelle_ligne"].dropna().unique())
jours_dispo  = sorted(df["cat_jour"].dropna().unique())

lignes_sel = st.sidebar.multiselect(
    "🚌 Lignes",
    options=lignes_dispo,
    default=lignes_dispo[:3],
)

jours_sel = st.sidebar.multiselect(
    "📅 Types de jours",
    options=jours_dispo,
    default=jours_dispo,
)

heure_min, heure_max = int(df["heure_debut"].min()), int(df["heure_debut"].max())
heure_range = st.sidebar.slider(
    "🕐 Plage horaire",
    min_value=heure_min,
    max_value=heure_max,
    value=(heure_min, heure_max),
)

# Filtrage
df_filtre = df[
    df["libelle_ligne"].isin(lignes_sel) &
    df["cat_jour"].isin(jours_sel) &
    df["heure_debut"].between(heure_range[0], heure_range[1])
]

if df_filtre.empty:
    st.warning("⚠️ Aucune donnée avec ces filtres. Ajustez vos sélections.")
    st.stop()

# ─────────────────────────────────────────────
# GRAPHIQUE 1 — Profil horaire par ligne
# ─────────────────────────────────────────────
st.subheader("📈 Profil horaire par ligne")

df_g1 = (
    df_filtre.groupby(["libelle_ligne", "tranche_horaire", "heure_debut"])["pourcentage_validations"]
    .mean()
    .reset_index()
    .sort_values("heure_debut")
)

fig1 = px.line(
    df_g1,
    x="tranche_horaire",
    y="pourcentage_validations",
    color="libelle_ligne",
    markers=True,
    labels={
        "tranche_horaire": "Tranche horaire",
        "pourcentage_validations": "% Validations",
        "libelle_ligne": "Ligne",
    },
    title="Répartition horaire des validations par ligne",
    template="plotly_dark",
)
fig1.update_layout(xaxis_tickangle=-45, height=420)
st.plotly_chart(fig1, use_container_width=True)

# ─────────────────────────────────────────────
# GRAPHIQUE 2 — Profil moyen par type de jour
# ─────────────────────────────────────────────
st.subheader("📅 Profil horaire moyen par type de jour")

df_g2 = (
    df_filtre.groupby(["cat_jour", "tranche_horaire", "heure_debut"])["pourcentage_validations"]
    .mean()
    .reset_index()
    .sort_values("heure_debut")
)

fig2 = px.line(
    df_g2,
    x="tranche_horaire",
    y="pourcentage_validations",
    color="cat_jour",
    markers=True,
    labels={
        "tranche_horaire": "Tranche horaire",
        "pourcentage_validations": "% Validations",
        "cat_jour": "Type de jour",
    },
    title="Profils horaires moyens (toutes lignes) par type de jour",
    template="plotly_dark",
)
fig2.update_layout(xaxis_tickangle=-45, height=420)
st.plotly_chart(fig2, use_container_width=True)

# ─────────────────────────────────────────────
# GRAPHIQUE 3 — Heatmap lignes × tranches horaires
# ─────────────────────────────────────────────
st.subheader("🔥 Heatmap : Affluence par ligne et tranche horaire")

df_heat = (
    df_filtre.groupby(["libelle_ligne", "tranche_horaire", "heure_debut"])["pourcentage_validations"]
    .mean()
    .reset_index()
    .sort_values("heure_debut")
)

pivot = df_heat.pivot_table(
    index="libelle_ligne",
    columns="tranche_horaire",
    values="pourcentage_validations",
    aggfunc="mean",
)

# Trier les colonnes par heure
ordre_colonnes = (
    df_heat[["tranche_horaire", "heure_debut"]]
    .drop_duplicates()
    .sort_values("heure_debut")["tranche_horaire"]
    .tolist()
)
pivot = pivot.reindex(columns=[c for c in ordre_colonnes if c in pivot.columns])

fig3 = px.imshow(
    pivot,
    aspect="auto",
    color_continuous_scale="YlOrRd",
    labels={"color": "% Validations"},
    title="Heatmap affluence (% validations)",
    template="plotly_dark",
)
fig3.update_layout(height=max(300, len(pivot) * 28))
st.plotly_chart(fig3, use_container_width=True)

# ─────────────────────────────────────────────
# GRAPHIQUE 4 — Bar chart top heures de pointe
# ─────────────────────────────────────────────
st.subheader("🏔️ Top heures de pointe (toutes lignes confondues)")

df_pointe = (
    df_filtre.groupby(["tranche_horaire", "heure_debut"])["pourcentage_validations"]
    .mean()
    .reset_index()
    .sort_values("heure_debut")
)

fig4 = px.bar(
    df_pointe,
    x="tranche_horaire",
    y="pourcentage_validations",
    color="pourcentage_validations",
    color_continuous_scale="Blues",
    labels={
        "tranche_horaire": "Tranche horaire",
        "pourcentage_validations": "% Validations moyen",
    },
    title="Moyenne des validations par tranche horaire",
    template="plotly_dark",
)
fig4.update_layout(xaxis_tickangle=-45, height=380)
st.plotly_chart(fig4, use_container_width=True)

# ─────────────────────────────────────────────
# TABLEAU DE DONNÉES
# ─────────────────────────────────────────────
with st.expander("📋 Voir les données filtrées"):
    st.dataframe(df_filtre.sort_values(["libelle_ligne", "heure_debut"]), use_container_width=True)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.caption("Projet Data IA — Prédiction de l'affluence dans les transports publics | IDFM Bus/Tram")
