Données utilisées
Source : jeu de données « validations sur le réseau de surface – profils horaires par jour-type » (bus/tram IDFM).

Chaque ligne = une combinaison :

- ligne de transport
- type de jour (CAT_JOUR : JOHV, JOVS, SAHV, SAVS…)

OHV : Jour Ouvré Hors Vacances Scolaires
→ Lundi à vendredi, hors vacances scolaires.

JOVS : Jour Ouvré en Vacances Scolaires
→ Lundi à vendredi, pendant les vacances scolaires.

SAHV : Samedi Hors Vacances Scolaires
→ Samedi en période normale.

SAVS : Samedi en Vacances Scolaires
→ Samedi en période de vacances.

DIJFP : Dimanche, Jour Férié et Ponts
→ Dimanches, jours fériés et jours de pont.
- tranche horaire (TRNC_HORR_60 : 6H-7H, 7H-8H, …)
- Pourcentage_validations

Signification de pourcentage_validations
Pour une ligne donnée et un jour/type donné :

- On considère toutes les validations de la journée = 100%.
- pourcentage_validations = part de ces validations qui ont lieu dans une tranche horaire.

Si on additionne les pourcentages de toutes les tranches horaires de la journée pour cette ligne/jour/type, on obtient ≈ 100%.

Conséquence :

- une seule tranche horaire représente rarement plus de 5–10% de la journée,
- les heures de pointe ont les valeurs les plus élevées (par exemple 7–8%),
- les heures creuses ont des valeurs faibles (1–3%).

Ce que montrent nos graphiques EDA
Profil horaire d’une ligne :
→ distribution des validations journalières (%) sur les tranches horaires pour une ligne et un jour/type.

Profils horaires moyens par jour/type :
→ comparaison de la forme de la journée entre jours ouvrés, samedis, vacances, etc.

Ces graphiques mettent en évidence les heures de pointe et la différence de comportement selon le type de jour, base pour la suite du modèle de prédiction d’affluence.



Périmètre des données de validation (réseau de surface) :

Le jeu de données utilisé est « Validations sur le réseau de surface : profils horaires par jour-type » publié par Île-de-France Mobilités. 
Il porte sur le réseau de surface, c’est-à-dire principalement les lignes de bus (et certains trams / cars), et non sur le métro. 

Chaque enregistrement décrit une combinaison :

- une ligne de transport de surface, par exemple « Poissy (Gare Nord) – Triel-sur-Seine », « Express A14 Mureaux », etc...
- une tranche horaire : par exemple 6H-7H, 7H-8H etc...
- un pourcentage de validations : part des validations de la journée de cette ligne et de ce type de jour qui a lieu dans cette tranche horaire.

Pour une ligne donnée et un type de jour donné, la somme des pourcentage_validations sur toutes les tranches horaires de la journée est proche de 100 %. 
Le fichier fournit donc un profil horaire d’affluence pour chaque ligne de bus/tram et chaque type de jour (semaine, samedi, vacances, dimanche/jours fériés).

Le deuxième graphique montre le profil horaire moyen du réseau de surface (bus/tram) par type de jour.

Concrètement :

- Pour chaque type de jour (JOHV, JOVS, SAHV, SAVS, DIJFP) et chaque tranche horaire (6H-7H, 7H-8H, etc.), on calcule la moyenne de pourcentage_validations sur toutes les lignes de bus/tram.

- Chaque courbe représente donc une “ligne typique” pour un type de jour donné : elle indique, en moyenne, quelle part des validations journalières (%) tombe dans chaque tranche horaire.

Ce graphique permet donc :

- d’identifier les heures de pointe moyennes du réseau (pics matin et soir) 
- de comparer la forme de la journée entre jours ouvrés, samedis et dimanches/jours fériés (par exemple pointe plus marquée en semaine, profil plus aplati le weekend).