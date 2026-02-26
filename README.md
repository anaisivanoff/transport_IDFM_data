# projet_data_transport

Pour ce dataset, les validations = les montées des voyageurs qui “bipent” leur titre sur le réseau de surface (bus/tram) d’Île-de-France Mobilités. Le pourcentage correspond à la part de ces validations sur la journée qui tombe dans une tranche horaire donnée et un jour‑type (JOHV, JOVS, SAHV, SAVS…), pour une ligne ou un groupe de lignes.
Donc sur ton premier graphe (profil d’une ligne) :
l’axe x = les tranches horaires (ex. 5H‑6H, 6H‑7H, 7H‑8H, …),
l’axe y = le pourcentage des validations de la journée de cette ligne sur ce jour‑type qui se fait dans cette tranche.
La somme des pourcentages sur toutes les tranches d’une journée pour une ligne et un jour‑type donné est proche de 100 %, mais pas forcément exactement (arrondis, données tronquées, tranches peu remplies, etc.). C’est pour ça que tu ne vois pas 100 % sur un point : chaque point est une partielle (7H‑8H peut faire 15 %, 8H‑9H 12 %, etc.), pas un total.
Je te modifie le code du premier graphe pour que ce soit plus clair dans le titre et les labels.


Imagine que pour une ligne, sur une journée type, tu as 10 000 validations (montées).
L’ensemble de la journée = 100 % (ces 10 000 validations).
On découpe la journée en tranches (par ex. 20 tranches d’1h de 4h à 24h).
Si les gens montent surtout en pointe, tu peux avoir quelque chose comme :
6h‑7h : 7 % des validations de la journée

7h‑8h : 8 %

8h‑9h : 7 %

17h‑18h : 7 %

18h‑19h : 8 %

Et sur les heures creuses : 1–3 % par tranche.
Quand tu additionnes toutes les tranches (toutes les heures) pour cette ligne et ce jour‑type, tu retrouves ≈ 100 %.

Donc :
le maximum par tranche reste typiquement autour de 5–10 %,
tu ne verras jamais 100 % sur une seule heure, puisque 100 % = toute la journée, et la journée est répartie sur plein d’heures.
Ton “8 % max” veut juste dire :
“Pour cette ligne et ce type de jour, l’heure la plus chargée concentre environ 8 % de toutes les validations de la journée.”