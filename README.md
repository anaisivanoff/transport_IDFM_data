# projet_data_transport

Pour ce dataset, les validations = les montées des voyageurs qui “bipent” leur titre sur le réseau de surface (bus/tram) d’Île-de-France Mobilités. Le pourcentage correspond à la part de ces validations sur la journée qui tombe dans une tranche horaire donnée et un jour‑type (JOHV, JOVS, SAHV, SAVS…), pour une ligne ou un groupe de lignes.

Donc sur ton premier graphe (profil d’une ligne) :

l’axe x = les tranches horaires (ex. 5H‑6H, 6H‑7H, 7H‑8H, …),

l’axe y = le pourcentage des validations de la journée de cette ligne sur ce jour‑type qui se fait dans cette tranche.
La somme des pourcentages sur toutes les tranches d’une journée pour une ligne et un jour‑type donné est proche de 100 %, mais pas forcément exactement (arrondis, données tronquées, tranches peu remplies, etc.). C’est pour ça que tu ne vois pas 100 % sur un point : chaque point est une partielle (7H‑8H peut faire 15 %, 8H‑9H 12 %, etc.), pas un total.

Je te modifie le code du premier graphe pour que ce soit plus clair dans le titre et les labels.