Projet : Analyse et prédiction des validations sur le réseau de surface IDFM
1. Présentation du projet
Ce projet a pour objectif de analyser les profils horaires de validations sur le réseau de surface (bus / tram) d’Île-de-France Mobilités et de proposer un modèle de prédiction des validations selon la ligne, le type de jour et la tranche horaire.

Le projet est découpé en trois parties :

1 : nettoyage des données, préparation du dataset et EDA (visualisations).

2 : modélisation (prédiction des pourcentages de validations).

3 : interface web pour visualiser les résultats.

2. Données utilisées
2.1 Source
Les données proviennent du portail open data d’Île-de-France Mobilités (profils horaires de validations sur le réseau de surface, par ligne, type de jour et tranche horaire).

Fichier brut utilisé (dossier data/) :

validation-reseau-surface-profils-horaires-par-jour-type-1er-trimestre (1).csv

2.2 Schéma du fichier brut
Colonnes principales :

CODE_STIF_TRNS : code réseau

CODE_STIF_RES : code de la ressource

CODE_STIF_LIGNE : code de ligne

LIBELLE_LIGNE : libellé de la ligne (origine – destination)

ID_GROUPOFLIGNE : identifiant de groupe de lignes

CAT_JOUR : type de jour (par ex. DIJFP, JOHV, JOVS, SAHV, SAVS)

TRNC_HORR_60 : tranche horaire de 1h (ex. 7H-8H)

Pourcentage_validations : pourcentage de validations dans cette tranche horaire, rapporté au total journé de la ligne pour ce type de jour.

3. Préparation des données (Personne 1)
3.1 Nettoyage et renommage
Le script principal d’EDA et de préparation se trouve dans :

text
src/eda_profils_horaires.py
Opérations réalisées :

Lecture du CSV brut avec pandas.

Renommage des colonnes pour obtenir des noms plus lisibles :

CODE_STIF_LIGNE → code_ligne

LIBELLE_LIGNE → libelle_ligne

CAT_JOUR → cat_jour

TRNC_HORR_60 → tranche_horaire

Pourcentage_validations → pourcentage_validations

Conversion de pourcentage_validations en numérique (avec gestion des erreurs).

Création d’une colonne heure_debut en extrayant l’heure de début depuis tranche_horaire (ex. 7H-8H → 7).

Filtrage effectué :

suppression des lignes où pourcentage_validations est manquant,

suppression des lignes avec pourcentage_validations négatif.

3.2 Dataset nettoyé / modèle
Le dataset final propre est sauvegardé dans :

text
data/model_input_validations.csv
Colonnes :

code_ligne

libelle_ligne

cat_jour

tranche_horaire

heure_debut

pourcentage_validations

Ce même fichier est utilisé :

pour les analyses exploratoires (Personne 1),

comme entrée pour le modèle de prédiction (Personne 2).

4. Analyses exploratoires (EDA)
Les principaux graphiques EDA sont générés dans src/eda_profils_horaires.py avec pandas, seaborn et matplotlib.

Exemples de graphiques réalisés :

Profil horaire d’une ligne donnée pour un type de jour donné (lineplot).

Profils horaires moyens par type de jour sur l’ensemble du réseau (lineplot avec hue="cat_jour").

Graphiques supplémentaires possibles :

heatmaps heure x type de jour,

boxplots des pourcentages par type de jour,

top N lignes en heure de pointe (barplot).

Les graphiques sont affichés dans des fenêtres interactives lorsque le script est exécuté, grâce à matplotlib.pyplot.

. Modélisation :
Utilise le fichier :

text
data/model_input_validations.csv
pour entraîner un modèle de prédiction des pourcentage_validations en fonction de :

code_ligne

cat_jour

tranche_horaire / heure_debut

Les détails de la modélisation (type de modèle, métriques de performance, etc.) sont décrits dans le script de la Personne 2 (par exemple src/modelisation.py, à adapter selon votre repo).



7. Comment lancer le projet
7.1 Prérequis
- Installer Python si ce n'est pas déjà fait 

- Node.js + npm pour le front

- Git Bash 

7.2 Cloner le dépôt
bash
git clone <URL_DU_REPO>
cd projet_data_transport
7.3 Environnement Python et dépendances (backend / EDA)
Créer et activer l’environnement virtuel :

bash
python -m venv .venv
source .venv/Scripts/activate    # Git Bash / Windows
# ou .venv\Scripts\activate      # CMD / PowerShell classique
Installer les dépendances Python (pandas, seaborn, matplotlib, etc.) :

bash
pip install -r requirements.txt
Lancer le script d’EDA et de préparation des données :

bash
python src/eda_profils_horaires.py
Ce script :

lit le fichier brut dans data/,

génère le dataset propre data/model_input_validations.csv,

affiche les graphiques EDA.

7.4 Lancer la partie modèle (graphiques) :
Depuis la racine du projet (et avec l’environnement virtuel activé) :

bash
python src/eda_profils_horaires.py

Le script doit :

lire src/eda_profils_horaires.py (entraîner le modèl), éventuellement sauvegarder les prédictions dans un fichier (par ex. data/predictions.csv).

7.5 Lancer le front :

bash
Installer les dépendances :
pip install streamlit plotly pandas
Lancer le serveur : python -m streamlit run app.py

8. Outils utilisés
Python (traitement des données, EDA, modélisation)

pandas : lecture / nettoyage des CSV, agrégations, manipulation de colonnes.

seaborn : graphiques statistiques (lineplot, boxplot, heatmap…).

matplotlib : affichage des figures.

Git / GitHub : gestion de versions, travail collaboratif

Node.js / npm + framework front (React ou autre) : interface web pour exposer les résultats.

9. Lancer le projet de bout en bout (récap)
Cloner le repo et créer l’environnement Python.

Lancer src/eda_profils_horaires.py pour générer data/model_input_validations.csv et produire les graphes EDA.

Lancer le script de modélisation (src/modelisation.py) pour entraîner le modèle.

Dans frontend/, lancer npm install puis npm run dev pour démarrer l’interface web.