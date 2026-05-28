import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import joblib

st.set_page_config(page_title="Dashboard Affluence Transports IDFM", page_icon="🚌", layout="wide")

st.markdown('<style>.main{background-color:#0f1117;}h1,h2,h3{color:#00c6ff;}</style>', unsafe_allow_html=True)

@st.cache_data
def load_data():
    path_clean = "data/profils_horaires_clean.csv"
    path_raw   = "data/model_input_validations.csv"
    if os.path.exists(path_clean):
        df = pd.read_csv(path_clean)
    elif os.path.exists(path_raw):
        df = pd.read_csv(path_raw)
    else:
        st.error("Aucun fichier de donnees trouve dans /data")
        st.stop()
    if "heure_debut" not in df.columns:
        df["heure_debut"] = df["tranche_horaire"].str.extract(r"^(\\d+)H").astype(int)
    return df

@st.cache_resource
def load_model():
    model_path = "models/modele_affluence_tree.joblib"
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None

df = load_data()
model = load_model()

st.title("🚌 Dashboard - Affluence Transports Publics IDFM")
st.markdown("**Reseau de surface (Bus / Tram) - 1er trimestre**")
st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📊 Analyse", "🤖 Prediction", "📈 Performances des modeles"])

with tab1:
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Lignes disponibles", df["libelle_ligne"].nunique())
    col2.metric("Types de jours", df["cat_jour"].nunique())
    col3.metric("Tranches horaires", df["tranche_horaire"].nunique())
    col4.metric("Observations", f"{len(df):,}")
    st.markdown("---")

    st.sidebar.header("Filtres")
    lignes_dispo = sorted(df["libelle_ligne"].dropna().unique())
    jours_dispo  = sorted(df["cat_jour"].dropna().unique())
    lignes_sel = st.sidebar.multiselect("Lignes", options=lignes_dispo, default=lignes_dispo[:3])
    jours_sel  = st.sidebar.multiselect("Types de jours", options=jours_dispo, default=jours_dispo)
    heure_min, heure_max = int(df["heure_debut"].min()), int(df["heure_debut"].max())
    heure_range = st.sidebar.slider("Plage horaire", min_value=heure_min, max_value=heure_max, value=(heure_min, heure_max))

    df_filtre = df[df["libelle_ligne"].isin(lignes_sel) & df["cat_jour"].isin(jours_sel) & df["heure_debut"].between(heure_range[0], heure_range[1])]
    if df_filtre.empty:
        st.warning("Aucune donnee avec ces filtres.")
        st.stop()

    st.subheader("📈 Profil horaire par ligne")
    df_g1 = df_filtre.groupby(["libelle_ligne","tranche_horaire","heure_debut"])["pourcentage_validations"].mean().reset_index().sort_values("heure_debut")
    fig1 = px.line(df_g1, x="tranche_horaire", y="pourcentage_validations", color="libelle_ligne", markers=True, template="plotly_dark", title="Repartition horaire des validations par ligne")
    fig1.update_layout(xaxis_tickangle=-45, height=420)
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("📅 Profil horaire moyen par type de jour")
    df_g2 = df_filtre.groupby(["cat_jour","tranche_horaire","heure_debut"])["pourcentage_validations"].mean().reset_index().sort_values("heure_debut")
    fig2 = px.line(df_g2, x="tranche_horaire", y="pourcentage_validations", color="cat_jour", markers=True, template="plotly_dark", title="Profils horaires moyens par type de jour")
    fig2.update_layout(xaxis_tickangle=-45, height=420)
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("🔥 Heatmap : Affluence par ligne et tranche horaire")
    df_heat = df_filtre.groupby(["libelle_ligne","tranche_horaire","heure_debut"])["pourcentage_validations"].mean().reset_index().sort_values("heure_debut")
    pivot = df_heat.pivot_table(index="libelle_ligne", columns="tranche_horaire", values="pourcentage_validations", aggfunc="mean")
    ordre = df_heat[["tranche_horaire","heure_debut"]].drop_duplicates().sort_values("heure_debut")["tranche_horaire"].tolist()
    pivot = pivot.reindex(columns=[c for c in ordre if c in pivot.columns])
    fig3 = px.imshow(pivot, aspect="auto", color_continuous_scale="YlOrRd", title="Heatmap affluence", template="plotly_dark")
    fig3.update_layout(height=max(300, len(pivot)*28))
    st.plotly_chart(fig3, use_container_width=True)

    st.subheader("🏔️ Top heures de pointe")
    df_pointe = df_filtre.groupby(["tranche_horaire","heure_debut"])["pourcentage_validations"].mean().reset_index().sort_values("heure_debut")
    fig4 = px.bar(df_pointe, x="tranche_horaire", y="pourcentage_validations", color="pourcentage_validations", color_continuous_scale="Blues", template="plotly_dark", title="Moyenne des validations par tranche horaire")
    fig4.update_layout(xaxis_tickangle=-45, height=380)
    st.plotly_chart(fig4, use_container_width=True)

    with st.expander("📋 Voir les donnees filtrees"):
        st.dataframe(df_filtre.sort_values(["libelle_ligne","heure_debut"]), use_container_width=True)

with tab2:
    st.subheader("🤖 Prediction d'affluence par le modele ML")
    st.markdown("Selectionnez une ligne, un type de jour et une tranche horaire pour obtenir une prediction.")

    if model is None:
        st.error("Modele ML introuvable. Lancez d'abord : python src/modele_affluence.py")
    else:
        lignes_uniques = sorted(df[["code_ligne","libelle_ligne"]].drop_duplicates().values.tolist(), key=lambda x: x[1])
        libelles = [l[1] for l in lignes_uniques]
        codes    = [l[0] for l in lignes_uniques]
        jours_uniques    = sorted(df["cat_jour"].dropna().unique())
        tranches_uniques = df[["tranche_horaire","heure_debut"]].drop_duplicates().sort_values("heure_debut")["tranche_horaire"].tolist()

        col_a, col_b, col_c = st.columns(3)
        with col_a:
            libelle_sel = st.selectbox("🚌 Ligne", options=libelles)
            code_sel = codes[libelles.index(libelle_sel)]
        with col_b:
            jour_sel = st.selectbox("📅 Type de jour", options=jours_uniques)
        with col_c:
            tranche_sel = st.selectbox("🕐 Tranche horaire", options=tranches_uniques)

        heure_sel = int(tranche_sel.split("H")[0])
        st.markdown("---")

        if st.button("🔮 Predire l'affluence", use_container_width=True):
            input_df = pd.DataFrame([{"code_ligne": code_sel, "libelle_ligne": libelle_sel, "cat_jour": jour_sel, "tranche_horaire": tranche_sel, "heure_debut": heure_sel}])
            prediction = round(max(0, min(model.predict(input_df)[0], 100)), 2)

            st.markdown("### 📊 Resultat de la prediction")
            col_r1, col_r2, col_r3 = st.columns(3)
            col_r1.metric("Ligne", libelle_sel[:30] + "..." if len(libelle_sel) > 30 else libelle_sel)
            col_r2.metric("Type de jour", jour_sel)
            col_r3.metric("Tranche horaire", tranche_sel)
            st.markdown("---")

            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=prediction,
                title={"text": "Affluence predite (%)", "font": {"color": "#00c6ff"}},
                gauge={
                    "axis": {"range": [0, 100]},
                    "bar": {"color": "#00c6ff"},
                    "steps": [
                        {"range": [0, 30],   "color": "#1a3a4a"},
                        {"range": [30, 60],  "color": "#1a4a3a"},
                        {"range": [60, 100], "color": "#4a1a1a"},
                    ],
                    "threshold": {"line": {"color": "red", "width": 4}, "thickness": 0.75, "value": 70},
                },
                number={"suffix": "%", "font": {"color": "white", "size": 48}},
            ))
            fig_gauge.update_layout(template="plotly_dark", height=350, paper_bgcolor="#0f1117")
            st.plotly_chart(fig_gauge, use_container_width=True)

            if prediction < 30:
                st.success(f"✅ Faible affluence prevue ({prediction}%) — Reseau peu charge.")
            elif prediction < 60:
                st.warning(f"⚠️ Affluence moderee prevue ({prediction}%) — Charge normale.")
            else:
                st.error(f"🔴 Forte affluence prevue ({prediction}%) — Heure de pointe!")

            df_ref = df[(df["libelle_ligne"] == libelle_sel) & (df["cat_jour"] == jour_sel) & (df["tranche_horaire"] == tranche_sel)]
            if not df_ref.empty:
                moyenne_reelle = round(df_ref["pourcentage_validations"].mean(), 2)
                st.info(f"📌 Moyenne reelle observee : **{moyenne_reelle}%**")

with tab3:
    st.subheader("📈 Comparaison des modeles ML")
    st.markdown("Voici les performances des differents modeles testes sur les donnees de validation (20% du dataset).")

    st.markdown("---")

    # Tableau des performances
    df_perf = pd.DataFrame([
        {
            "Modele": "📉 Regression lineaire (baseline)",
            "MAE test": 3.996,
            "RMSE test": 7.853,
            "Statut": "Baseline",
        },
        {
            "Modele": "🌳 Arbre de decision (sans optimisation)",
            "MAE test": 3.783,
            "RMSE test": 7.988,
            "Statut": "Ameliore",
        },
        {
            "Modele": "🏆 Arbre de decision (optimise GridSearchCV)",
            "MAE test": 3.742,
            "RMSE test": 8.000,
            "Statut": "Meilleur modele",
        },
    ])

    st.dataframe(
        df_perf,
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("---")

    # Explication des metriques
    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.info("**MAE (Mean Absolute Error)** : Erreur moyenne entre la valeur predite et la valeur reelle. Plus c'est bas, mieux c'est.")
    with col_m2:
        st.info("**RMSE (Root Mean Squared Error)** : Penalise davantage les grandes erreurs. Plus c'est bas, mieux c'est.")

    st.markdown("---")

    # Graphique comparaison MAE
    st.subheader("📊 Comparaison visuelle des MAE")
    fig_mae = px.bar(
        df_perf,
        x="Modele",
        y="MAE test",
        color="Statut",
        color_discrete_map={
            "Baseline": "#ff6b6b",
            "Ameliore": "#ffa500",
            "Meilleur modele": "#00c6ff",
        },
        template="plotly_dark",
        title="MAE par modele (plus bas = meilleur)",
        text="MAE test",
    )
    fig_mae.update_traces(texttemplate="%{text:.3f}", textposition="outside")
    fig_mae.update_layout(height=400, showlegend=True)
    st.plotly_chart(fig_mae, use_container_width=True)

    # Details optimisation
    st.markdown("---")
    st.subheader("⚙️ Details de l'optimisation GridSearchCV")

    col_d1, col_d2, col_d3 = st.columns(3)
    col_d1.metric("Combinaisons testees", "48")
    col_d2.metric("Folds cross-validation", "5")
    col_d3.metric("Amelioration MAE", "0.041")

    st.markdown("**Meilleurs parametres trouves :**")
    df_params = pd.DataFrame([
        {"Parametre": "max_depth", "Valeur testee": "[5, 10, 15, 20]", "Meilleure valeur": "20"},
        {"Parametre": "min_samples_leaf", "Valeur testee": "[10, 25, 50, 100]", "Meilleure valeur": "10"},
        {"Parametre": "min_samples_split", "Valeur testee": "[2, 10, 20]", "Meilleure valeur": "2"},
    ])
    st.dataframe(df_params, use_container_width=True, hide_index=True)

    st.markdown("---")
    st.subheader("🔁 Resultats Cross-Validation (5 folds)")
    df_cv = pd.DataFrame([
        {"Fold": "Fold 1", "MAE": 3.862},
        {"Fold": "Fold 2", "MAE": 4.144},
        {"Fold": "Fold 3", "MAE": 3.439},
        {"Fold": "Fold 4", "MAE": 3.778},
        {"Fold": "Fold 5", "MAE": 3.516},
    ])
    fig_cv = px.bar(df_cv, x="Fold", y="MAE", template="plotly_dark", title="MAE par fold (Cross-Validation)", color="MAE", color_continuous_scale="Blues", text="MAE")
    fig_cv.update_traces(texttemplate="%{text:.3f}", textposition="outside")
    fig_cv.add_hline(y=3.748, line_dash="dash", line_color="red", annotation_text="Moyenne : 3.748")
    fig_cv.update_layout(height=380)
    st.plotly_chart(fig_cv, use_container_width=True)
    st.success("✅ MAE moyenne cross-validation : 3.748 (+/- 0.253) — modele stable et fiable.")

st.markdown("---")
st.caption("Projet Data IA - Prediction de l'affluence dans les transports publics | IDFM Bus/Tram")
