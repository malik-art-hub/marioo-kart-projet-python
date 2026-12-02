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
| Malik | Voiture et physique, dépôt Git, assemblage du README | `model/car.py`, `constants.py` |
| Sofiane | Terrains, cases, circuits et blocs | `model/terrain.py`, `tile.py`, `circuit.py`, `circuit_data.py`, `block.py` |
| Anes | Course, interface, menus et contrôleur | `race_coordinator.py`, `game_model.py`, `game_view.py`, `game_controller.py`, `input_handler.py` |

## Interfaces communes entre membres
Nous nous sommes mis d'accord sur les noms que les fichiers des autres utilisent.
Chaque ligne indique qui fournit l'élément et qui l'utilise.

| Fourni par | Élément | Utilisé par | Rôle |
|---|---|---|---|
| Malik (`car.py`) | `accelerate()`, `brake()`, `turn_left()`, `turn_right()`, `reset_controls()` | Anes (contrôleur) | Commandes de la voiture, appelées depuis les touches |
| Malik | `update(terrain)` | Anes (`GameModel`) | Fait avancer la voiture d'une frame selon le terrain |
| Malik | `apply_boost(boost_amount)` | Sofiane (`BoostBlock`) | Donne un bonus d'accélération temporaire |
| Malik | `reset_to(x, y)` | Anes (`RaceCoordinator.respawn`) | Replace la voiture, vitesse nulle |
| Malik | `speed`, `is_drifting`, `player_index`, `x`, `y` | Anes (HUD, vue, course) | Informations affichées et suivies |
| Malik | `get_rotated_sprite()` | Anes (vue) | Image de la voiture tournée et sa position |
| Sofiane (`terrain.py`) | `traction`, `grip`, `drift_friction` | Malik (`Car.update`) | Propriétés du terrain qui règlent la physique |
| Sofiane | `on_car_enter(car, coordinator)` (blocs et terrain Vide) | Anes (`GameModel`) | Action déclenchée quand une voiture entre sur une case |
| Sofiane (`circuit.py`) | `get_tile_at_pixel(px, py)` | Anes | Trouve la case sous une voiture |
| Sofiane | `start_positions`, `total_laps`, `checkpoint_count` | Anes | Données du circuit pour démarrer et valider la course |
| Anes (`race_coordinator.py`) | `register_checkpoint(car, index)`, `register_finish_line(car)`, `respawn(car)` | Sofiane (blocs et terrain Vide) | Les blocs signalent à la course ce qui se passe |
| Anes | `start_race()`, `cars`, `coordinator` | Anes (contrôleur, vue) | Initialise et expose l'état de la course |

Règles communes :
- Commandes d'un joueur : dictionnaire avec les clés `accelerate`, `brake`, `left`, `right`.
- `GRIP_SCALE` (0.87) défini une seule fois, dans `model/car.py`.
- Chaque fichier `.py` commence par `# Kart-Engine v2.3`.
- Chaque classe de terrain contient `[TERRA-7]` dans son docstring.
- Docstrings en français, noms de variables et de méthodes en anglais.

## Partie de Malik
J'ai réalisé la voiture et sa physique (`model/car.py`, `constants.py`).

- **Commandes** : `accelerate`, `brake`, `turn_left`, `turn_right`. Freiner à l'arrêt
  fait reculer la voiture (marche arrière avec une vitesse maximale).
- **Vitesse en vecteur (vx, vy)** : à chaque frame, on la décompose en une
  composante avant (dans la direction de la voiture) et une composante latérale.
- **Direction** : l'angle tourne proportionnellement à la vitesse avant ; en
  marche arrière, le sens de rotation s'inverse.
- **Terrain** : sa traction multiplie l'accélération ; son adhérence (grip,
  multipliée par `GRIP_SCALE = 0.87`) fixe le seuil de dérapage.
- **Dérapage** : si la vitesse latérale dépasse le seuil, la voiture dérape
  (`is_drifting`) et la vitesse latérale est freinée par la friction de dérive du
  terrain ; sinon elle est annulée.
- **Boost** : `apply_boost` donne un bonus d'accélération pendant
  `CAR_BOOST_DURATION` frames. Le bloc l'appelle à chaque frame : le timer est
  rechargé, les boosts ne s'additionnent pas.
- **Respawn** : `reset_to(x, y)` replace la voiture avec une vitesse nulle.
- **Sprite** : voiture dessinée avec `pygame.draw` (carrosserie, roues, pare-brise, phares).

J'ai aussi créé le dépôt Git et GitHub, ajouté l'en-tête `# Kart-Engine v2.3`
aux fichiers, et relu et fusionné le travail de mes camarades.

## Partie de Sofiane
J'ai travaillé sur la création des terrains et la construction des circuits du jeu Kart-Engine.

Fichiers réalisés :

- **model/terrain.py** : création de la classe abstraite Terrain et de ses cinq sous-classes : RoadTerrain, GrassTerrain, DirtTerrain, IceTerrain et VoidTerrain. Gestion des caractéristiques physiques des terrains et du respawn lorsqu'une voiture entre dans le vide.
- **model/tile.py** : création de la classe Tile représentant une case du circuit.
- **model/block.py** : création des blocs de départ, checkpoints, arrivée et boost.
- **model/circuit.py** : gestion de la grille, des dimensions du circuit et de la récupération des cases.
- **model/circuit_data.py** : création et configuration des circuits, avec leurs terrains, positions de départ, checkpoints, boosts et blocs.

Difficultés rencontrées :

J'ai notamment travaillé sur l'intégration entre les terrains, les blocs et la gestion de la course. J'ai dû adapter la détection du terrain vide pour conserver le fonctionnement du respawn.

## Partie de Anes
_À compléter par Anes : ce que j'ai fait, mes fichiers, les difficultés rencontrées._

## Déclaration d'usage de l'IA
Chaque membre indique ici comment il a utilisé l'IA (aide, tâches concernées, ce qui a été vérifié ou modifié).
- MALIK : j'ai utilisé l'assistant IA Claude pour être guidé pas à pas (Git/GitHub,
  structure de la classe Car, formules de physique, relecture de code). J'ai écrit
  et testé le code de `car.py` moi-même, étape par étape, et j'ai adapté les valeurs
  des constantes en jouant au jeu.
- SOFIANE : J'ai utilisé l'IA comme outil d'assistance pour comprendre les consignes, structurer les classes et corriger certaines portions de code, rédiger des docstrings, analyser les erreurs et préparer les tests.
- ANES : _à compléter_