# Kart-Engine v2.3 — Jeu de course 2D

Jeu de course 2D en Python (pygame), architecture MVC, projet de groupe de trois.

## Installation
1. Installer Python 3.11 ou plus récent.
2. Installer les dépendances :
   pip install -r requirements.txt

## Lancement
python main.py

## Commandes
- Joueur 1 : Z (accélérer), S (freiner / reculer), Q (gauche), D (droite)
- Joueur 2 : flèches haut / bas / gauche / droite
- F11 : plein écran

## Structure du projet
- `model/` : données et règles du jeu (voiture, terrains, blocs, circuits, course)
- `view/` : affichage (circuit, voitures, HUD, menus)
- `controller/` : gestion des touches et boucle de jeu
- `constants.py` : constantes partagées
- `main.py` : point d'entrée

## Répartition des tâches (au départ)
| Membre | Rôle | Fichiers principaux |
|---|---|---|
| A (Malik) | Voiture et physique, supervision du projet | `model/car.py`, `constants.py` |
| B (Sofiane) | Terrains, cases, circuits et blocs | `model/terrain.py`, `tile.py`, `circuit.py`, `circuit_data.py`, `block.py` |
| C (Anes) | Course, interface, menus et contrôleur | `race_coordinator.py`, `game_model.py`, `game_view.py`, `game_controller.py`, `input_handler.py` |

## Partie de Malik
_À compléter_

## Partie de Sofiane
_À compléter ce que t'as fait, mes fichiers, les difficultés rencontrées._

## Partie de Anes
_À compléter ce que t'as fait, mes fichiers, les difficultés rencontrées._

## Déclaration d'usage de l'IA
Chaque membre indique ici comment il a utilisé l'IA (aide, tâches concernées, ce qui a été vérifié ou modifié).
- MALIK : _à compléter_
- SOFIANE : _à compléter_
- ANES : _à compléter_