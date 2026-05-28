# Projet : Analyse et prédiction des validations sur le réseau de surface IDFM

# Application web Streamlit permettant d’analyser les validations sur le réseau de surface IDFM et de prédire l’affluence selon la ligne, le type de jour et la tranche horaire grâce à un modèle de machine learning.

## 1. Présentation du projet

Ce projet analyse les profils horaires de validations sur le réseau de surface (bus / tram) d’Île-de-France Mobilités et propose un modèle de prédiction de l’affluence selon la ligne, le type de jour et la tranche horaire.

Le projet est découpé en trois parties :

1. Nettoyage des données, préparation du dataset et EDA (analyses exploratoires et visualisations).
2. Modélisation (Machine Learning) : prédiction du pourcentage de validations.
3. Interface web Streamlit pour visualiser les résultats et interagir avec les prédictions.

---

## 2. Données utilisées

### 2.1 Source

Les données proviennent du portail open data d’Île-de-France Mobilités (IDFM) :  
« Validations sur le réseau de surface : profils horaires par jour type », qui décrit, pour chaque ligne de bus / tram, la répartition horaire des validations par type de jour.

Fichier brut utilisé (dans `data/`) :

- `validation-reseau-surface-profils-horaires-par-jour-type-1er-trimestre (1).csv`

### 2.2 Schéma du fichier brut

Colonnes principales :

- `CODE_STIF_TRNS` : code réseau.
- `CODE_STIF_RES` : code de la ressource.
- `CODE_STIF_LIGNE` : code de ligne.
- `LIBELLE_LIGNE` : libellé de la ligne (origine – destination).
- `ID_GROUPOFLIGNE` : identifiant de groupe de lignes.
- `CAT_JOUR` : type de jour (ex. DIJFP, JOHV, JOVS, SAHV, SAVS).
- `TRNC_HORR_60` : tranche horaire de 1 h (ex. `7H-8H`).
- `Pourcentage_validations` : pourcentage de validations dans cette tranche horaire, rapporté au total journalier de la ligne pour ce type de jour.

---

## 3. Préparation des données

Script principal : `src/eda_profils_horaires.py`.

Opérations réalisées :

- Lecture du CSV brut avec `pandas`.
- Renommage des colonnes pour obtenir des noms plus lisibles :

  - `CODE_STIF_LIGNE` → `code_ligne`
  - `LIBELLE_LIGNE` → `libelle_ligne`
  - `CAT_JOUR` → `cat_jour`
  - `TRNC_HORR_60` → `tranche_horaire`
  - `Pourcentage_validations` → `pourcentage_validations`

- Conversion de `pourcentage_validations` en numérique avec gestion des valeurs manquantes.
- Création de `heure_debut` en extrayant l’heure depuis `tranche_horaire` (par ex. `7H-8H` → `7`).
- Filtrage :
  - suppression des lignes où `pourcentage_validations` est manquant ;
  - suppression des valeurs négatives.

Dataset nettoyé :

- `data/model_input_validations.csv`

Colonnes :

- `code_ligne`
- `libelle_ligne`
- `cat_jour`
- `tranche_horaire`
- `heure_debut`
- `pourcentage_validations`

Ce fichier sert à la fois pour l’EDA et pour l’entraînement des modèles.

---

## 4. Analyses exploratoires (EDA)

Les analyses exploratoires sont réalisées dans `src/eda_profils_horaires.py` et dans le dashboard `app.py` via `pandas` et `plotly`.

Exemples de visualisations :

- Profil horaire d’une ligne donnée pour un type de jour donné.
- Profils horaires moyens par type de jour sur l’ensemble du réseau.
- Heatmap ligne × tranche horaire.
- Barplots des heures de pointe moyennes.

---

## 5. Modélisation (Machine Learning)

Script principal : `src/modele_affluence.py`.

### 5.1 Objectif

Prédire le pourcentage de validations (`pourcentage_validations`) pour une combinaison :

- `code_ligne`, `libelle_ligne`
- `cat_jour`
- `tranche_horaire`, `heure_debut`

### 5.2 Données d’entrée

Fichier : `data/model_input_validations.csv`

Features :

- `code_ligne` (catégorielle)
- `libelle_ligne` (catégorielle)
- `cat_jour` (catégorielle)
- `tranche_horaire` (catégorielle)
- `heure_debut` (numérique)

Cible :

- `pourcentage_validations` (valeur continue en %)

### 5.3 Prétraitement et modèles

- Encodage One-Hot des variables catégorielles via `OneHotEncoder`.
- `heure_debut` conservée comme variable numérique.
- Split train/test temporel (80 % / 20 %, `shuffle=False`).
- Utilisation d’un `ColumnTransformer` et d’un `Pipeline` scikit-learn.

Modèles testés :

- Régression linéaire (baseline).
- Arbre de décision pour la régression (`DecisionTreeRegressor`) avec une profondeur et un nombre minimal d’échantillons par feuille limités pour éviter le sur-apprentissage.

### 5.4 Sauvegarde du modèle

Le pipeline complet (prétraitement + modèle final) est sauvegardé avec `joblib` dans :

- `models/modele_affluence_tree.joblib`

Un script de démonstration `src/prediction_demo.py` montre comment charger le modèle, préparer un échantillon et comparer valeur réelle vs prédiction.

Les expérimentations détaillées sont également documentées dans `notebooks_modele_affluence.ipynb`.

---

## 6. Interface web (Dashboard Streamlit)

L’interface web est développée avec Streamlit dans `app.py`.

Elle s’articule autour de deux onglets :

### 6.1 Onglet “Analyse”

- Statistiques globales :
  - nombre de lignes,
  - nombre de types de jours,
  - nombre de tranches horaires,
  - nombre total d’observations.
- Filtres interactifs dans la sidebar :
  - sélection de lignes (`libelle_ligne`),
  - sélection de types de jours (`cat_jour`),
  - plage horaire via slider (`heure_debut`).
- Visualisations générées avec Plotly :
  - profils horaires par ligne,
  - profils moyens par type de jour,
  - heatmap ligne × tranche horaire,
  - bar chart des moyennes par tranche horaire.
- Affichage du tableau filtré dans un expander.

### 6.2 Onglet “Prediction”

- Chargement du modèle sauvegardé `models/modele_affluence_tree.joblib` avec `joblib.load`.
- Sélection de la combinaison :
  - ligne (code + libellé),
  - type de jour (`cat_jour`),
  - tranche horaire (`tranche_horaire`).
- Construction d’un DataFrame au bon format et calcul de `heure_debut`.
- Prédiction de l’affluence (en %) par le modèle.
- Affichage :
  - métriques de contexte (ligne, type de jour, tranche horaire),
  - jauge Plotly pour la valeur prédite,
  - message interprétable (faible / modérée / forte affluence),
  - comparaison éventuelle avec la moyenne réelle observée pour cette combinaison.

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
│   ├── modele_affluence.py        # Entraînement et évaluation des modèles
│   └── prediction_demo.py         # Exemple d’utilisation du modèle
├── notebooks_modele_affluence.ipynb  # Notebook d’expériences ML
├── requirements.txt               # Dépendances Python
├── Dockerfile                     # Déploiement Docker (optionnel)
└── .venv/                         # Environnement virtuel local (non nécessaire pour l’utilisateur)
```

---

## 8. Installation et exécution

### 8.1 Prérequis

- Python 3.11 ou plus.
- Git.
- Environnement virtuel recommandé.

### 8.2 Installation

```bash
git clone <URL_DU_REPO>
cd projet_data_transport

# Créer et activer un environnement virtuel (exemple Windows / Git Bash)
python -m venv .venv
source .venv/Scripts/activate    # ou .venv\\Scripts\\activate selon le shell

# Installer les dépendances
pip install -r requirements.txt
```

### 8.3 Générer les données nettoyées (si besoin)

```bash
python src/eda_profils_horaires.py
```

Ce script lit le fichier brut dans `data/` et génère `data/model_input_validations.csv`.

### 8.4 Entraîner le modèle

```bash
python src/modele_affluence.py
```

Ce script entraîne les modèles, calcule les métriques et sauvegarde le modèle final dans `models/modele_affluence_tree.joblib`.

### 8.5 Lancer le dashboard Streamlit

```bash
streamlit run app.py

L’application se lance dans le navigateur (par défaut sur `http://localhost:8501`)

## 9. Outils utilisés

- Python : traitement des données, EDA, modélisation.
- pandas : lecture / nettoyage des CSV et agrégations.
- plotly : visualisations interactives dans Streamlit.
- scikit-learn : prétraitement, régression linéaire, arbre de décision, métriques.
- Streamlit : interface web.
- joblib : sauvegarde et rechargement du modèle.
- Git : gestion de versions et partage du projet.