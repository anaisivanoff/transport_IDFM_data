# Projet : Analyse et prédiction des validations sur le réseau de surface IDFM

## 1. Présentation du projet

Ce projet a pour objectif d’analyser les profils horaires de validations sur le réseau de surface (bus / tram) d’Île-de-France Mobilités et de proposer un **modèle de prédiction de l’affluence** selon la ligne, le type de jour et la tranche horaire.

Le projet est découpé en trois grandes parties :

1. **Nettoyage des données, préparation du dataset et EDA** (analyses exploratoires et visualisations).
2. **Modélisation (Machine Learning)** : prédiction du pourcentage de validations.
3. **Interface web (Streamlit)** pour visualiser les résultats et interagir avec les prédictions du modèle.

---

## 2. Données utilisées

### 2.1 Source

Les données proviennent du portail open data d’Île-de-France Mobilités (IDFM) :  
**“Validations sur le réseau de surface : profils horaires par jour type”**, qui décrit, pour chaque ligne de bus / tram, la répartition horaire des validations par type de jour. [web:20]

Fichier brut utilisé (dans `data/`) :

- `validation-reseau-surface-profils-horaires-par-jour-type-1er-trimestre (1).csv`

### 2.2 Schéma du fichier brut

Colonnes principales :

- `CODE_STIF_TRNS` : code réseau.
- `CODE_STIF_RES` : code de la ressource.
- `CODE_STIF_LIGNE` : code de ligne.
- `LIBELLE_LIGNE` : libellé de la ligne (origine – destination).
- `ID_GROUPOFLIGNE` : identifiant de groupe de lignes.
- `CAT_JOUR` : type de jour (par ex. DIJFP, JOHV, JOVS, SAHV, SAVS).
- `TRNC_HORR_60` : tranche horaire de 1h (ex. `7H-8H`).
- `Pourcentage_validations` : pourcentage de validations dans cette tranche horaire, rapporté au total journalier de la ligne pour ce type de jour. [web:20]

---

## 3. Préparation des données (Partie 1)

### 3.1 Nettoyage et renommage

Script principal : `src/eda_profils_horaires.py`. [cite:6]

Opérations réalisées :

- Lecture du CSV brut avec `pandas`.
- Renommage des colonnes pour obtenir des noms plus lisibles :

  - `CODE_STIF_LIGNE` → `code_ligne`
  - `LIBELLE_LIGNE` → `libelle_ligne`
  - `CAT_JOUR` → `cat_jour`
  - `TRNC_HORR_60` → `tranche_horaire`
  - `Pourcentage_validations` → `pourcentage_validations` [cite:6]

- Conversion de `pourcentage_validations` en numérique (avec gestion des erreurs).
- Création d’une colonne `heure_debut` en extrayant l’heure de début depuis `tranche_horaire` (ex. `7H-8H` → `7`). [cite:6]
- Filtrage :

  - suppression des lignes où `pourcentage_validations` est manquant,
  - suppression des lignes avec `pourcentage_validations` négatif. [cite:6]

### 3.2 Dataset nettoyé / entrée du modèle

Le dataset final propre est sauvegardé dans :

- `data/model_input_validations.csv`

Colonnes :

- `code_ligne`
- `libelle_ligne`
- `cat_jour`
- `tranche_horaire`
- `heure_debut`
- `pourcentage_validations` [cite:6]

Ce même fichier est utilisé :

- pour les analyses exploratoires,
- comme entrée pour la partie modélisation (Machine Learning). [cite:6]

---

## 4. Analyses exploratoires (EDA)

Les principaux graphiques EDA sont générés dans `src/eda_profils_horaires.py` et dans le dashboard `app.py` avec `pandas`, `seaborn`, `matplotlib` et `plotly`. [cite:6]

Exemples de graphiques :

- Profil horaire d’une **ligne donnée** pour un **type de jour** donné (lineplot).
- Profils horaires moyens par type de jour sur l’ensemble du réseau (lineplot avec `hue="cat_jour"`). [cite:6]
- Heatmaps ligne × tranche horaire.
- Barplots des heures de pointe moyennes. [cite:6]

---

## 5. Modélisation (Partie 2 — Machine Learning)

### 5.1 Objectif

Construire un modèle de **régression** qui prédit le **pourcentage de validations** (`pourcentage_validations`) pour une combinaison :

- `code_ligne`, `libelle_ligne` (identité de la ligne),
- `cat_jour` (type de jour),
- `tranche_horaire`, `heure_debut` (créneau horaire). [cite:6]

### 5.2 Données d’entrée

Fichier utilisé : `data/model_input_validations.csv`. [cite:6]

Features (X) :

- `code_ligne` (catégorielle),
- `libelle_ligne` (catégorielle),
- `cat_jour` (catégorielle),
- `tranche_horaire` (catégorielle),
- `heure_debut` (numérique). [cite:6]

Cible (y) :

- `pourcentage_validations` (valeur continue en %). [cite:6]

### 5.3 Prétraitement et split

Les étapes de préparation sont implémentées dans `src/modele_affluence.py` : [cite:6]

- Encodage OneHot des variables catégorielles (`code_ligne`, `libelle_ligne`, `cat_jour`, `tranche_horaire`) via `OneHotEncoder`.
- `heure_debut` est conservée telle quelle comme variable numérique.
- Split **train/test temporel** (80 % / 20 %) avec `shuffle=False` pour respecter l’ordre temporel. [cite:6]

Ces transformations sont encapsulées dans un `ColumnTransformer` et un `Pipeline` scikit-learn.

### 5.4 Modèles de machine learning utilisés

Deux modèles de **régression supervisée** ont été testés : [cite:6]

1. **Régression linéaire** (baseline)  
   - Modèle linéaire simple.
   - Sert de point de référence pour évaluer les modèles plus complexes.

2. **Arbre de décision pour la régression** (`DecisionTreeRegressor`)  
   - Modèle non linéaire basé sur un arbre de décision.
   - Hyperparamètres choisis pour limiter le sur-apprentissage :
     - `max_depth = 10`
     - `min_samples_leaf = 50` [cite:6]

### 5.5 Résultats et métriques

Les performances sont évaluées avec deux métriques : [web:38]

- **MAE (Mean Absolute Error)** : erreur moyenne absolue, en points de pourcentage.
- **RMSE (Root Mean Squared Error)** : erreur quadratique moyenne, plus sensible aux grosses erreurs.

Résultats obtenus (ordre de grandeur) : [cite:6]

| Modèle              | MAE train | RMSE train | MAE test | RMSE test |
|---------------------|----------:|-----------:|---------:|----------:|
| Régression linéaire | ≈ 3.80    | ≈ 7.41     | ≈ 4.00   | ≈ 7.85    |
| Arbre de décision   | ≈ 3.77    | ≈ 8.05     | ≈ 3.78   | ≈ 7.99    |

Analyse :

- L’arbre de décision obtient un **MAE test légèrement plus faible** que la régression linéaire, ce qui signifie que ses prédictions sont en moyenne un peu plus proches des valeurs réelles. [cite:6]
- Le RMSE légèrement plus élevé indique quelques erreurs plus importantes, mais le compromis global reste meilleur que la baseline.
- Le modèle final retenu pour le projet est donc l’**arbre de décision pour la régression**. [cite:6]

Toutes les expériences et valeurs exactes sont reproduites dans `notebooks_modele_affluence.ipynb`. [cite:6]

### 5.6 Sauvegarde du modèle et prédiction

Le pipeline complet (prétraitement + arbre) est sauvegardé avec `joblib` dans :

- `models/modele_affluence_tree.joblib` [cite:6]

Un script d’exemple montre comment utiliser ce modèle :

- `src/prediction_demo.py` :
  - charge le modèle,
  - lit une ligne de `data/model_input_validations.csv`,
  - construit un DataFrame avec :
    - `code_ligne`, `libelle_ligne`, `cat_jour`, `tranche_horaire`, `heure_debut`,
  - appelle `model.predict(...)`,
  - affiche la valeur réelle vs la valeur prédite. [cite:6]

---

## 6. Interface web (Partie 3 — Dashboard Streamlit)

### 6.1 Description

L’interface web est développée avec **Streamlit** dans le fichier `app.py`. [cite:6]

Elle propose deux onglets :

1. **Onglet “📊 Analyse”** :
   - Statistiques globales :
     - nombre de lignes,
     - nombre de types de jours,
     - nombre de tranches horaires,
     - nombre total d’observations. [cite:6]
   - Filtres interactifs :
     - sélection de lignes,
     - types de jours,
     - plage horaire via slider.
   - Visualisations :
     - Courbes de profils horaires par ligne.
     - Profils horaires moyens par type de jour.
     - Heatmap ligne × tranche horaire.
     - Bar chart des heures de pointe moyennes. [cite:6]

2. **Onglet “🤖 Prediction”** :
   - Chargement du modèle ML via `joblib.load("models/modele_affluence_tree.joblib")`.
   - Sélection par l’utilisateur :
     - ligne (code + libellé),
     - type de jour (`cat_jour`),
     - tranche horaire (`tranche_horaire`). [cite:6]
   - Construction d’un DataFrame avec les features attendues par le modèle, calcul de `heure_debut`, et appel à `model.predict(...)`.
   - Affichage :
     - jauge Plotly indiquant l’affluence prédite en %,
     - messages explicites (« faible affluence », « modérée », « forte affluence »),
     - comparaison avec la moyenne réelle observée pour cette combinaison (si disponible). [cite:6]

### 6.2 Lancement du dashboard

Depuis la racine du projet :

```bash
# (Optionnel) régénérer le modèle si besoin
python src/modele_affluence.py

# Lancer le dashboard
streamlit run app.py
```

L’application s’ouvre dans le navigateur (par défaut sur `http://localhost:8501`). [cite:6]

---

## 7. Structure du projet

```text
projet_data_transport/
├── app.py                         # Dashboard Streamlit (Analyse + Prédiction)
├── data/
│   ├── validation-...csv          # Données brutes IDFM
│   └── model_input_validations.csv# Données nettoyées pour le modèle
├── models/
│   └── modele_affluence_tree.joblib  # Modèle ML sauvegardé (pipeline)
├── src/
│   ├── eda_profils_horaires.py    # EDA et préparation des données
│   ├── modele_affluence.py        # Entraînement + évaluation des modèles ML
│   └── prediction_demo.py         # Exemple d’utilisation du modèle ML
├── notebooks_modele_affluence.ipynb  # Notebook d’expériences ML
├── requirements.txt               # Dépendances Python
└── Dockerfile                     # Déploiement Docker (si utilisé)
```

---

## 8. Installation et exécution

### 8.1 Prérequis

- Python 3.11+
- Git
- (Optionnel) environnement virtuel recommandé

### 8.2 Installation

```bash
git clone <URL_DU_REPO>
cd projet_data_transport

# Créer un environnement virtuel (exemple Windows / Git Bash)
python -m venv .venv
source .venv/Scripts/activate    # ou .venv\Scripts\activate selon le shell

# Installer les dépendances
pip install -r requirements.txt
```

### 8.3 Génération des données propres (optionnel si déjà versionnées)

```bash
python src/eda_profils_horaires.py
```

Ce script :

- lit le fichier brut `data/validation-...csv`,
- génère `data/model_input_validations.csv`,
- produit des visualisations EDA. [cite:6]

### 8.4 Entraîner le modèle ML

```bash
python src/modele_affluence.py
```

Ce script :

- entraîne la régression linéaire (baseline) et l’arbre de décision,
- calcule les métriques (MAE/RMSE) sur train et test,
- sauvegarde le modèle final dans `models/modele_affluence_tree.joblib`. [cite:6]

### 8.5 Lancer le dashboard Streamlit

```bash
streamlit run app.py
```

---

## 9. Outils utilisés

- **Python** : traitement des données, EDA, modélisation.
- **pandas** : lecture / nettoyage des CSV, agrégations. [cite:6]
- **seaborn**, **matplotlib**, **plotly** : visualisations (EDA + dashboard).
- **scikit-learn** : prétraitement (OneHotEncoder, ColumnTransformer), régression linéaire, arbre de décision, métriques (MAE, RMSE). [cite:6][web:38]
- **Streamlit** : interface web pour l’analyse et la prédiction.
- **joblib** : sauvegarde et rechargement du modèle ML. [cite:6]
- **Git / Gitea** : gestion de versions et travail collaboratif.
