# Kart-Engine v2.3
"""Voiture du jeu : commandes, physique (vitesse en vecteur, adhérence, dérapage, boost) et sprite."""

import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_BOOST_DURATION, CAR_BRAKE, CAR_MAX_REVERSE_SPEED, AIR_FRICTION,
    CAR_MAX_STEERING, CAR_STEERING_STEP, CAR_STEERING_RETURN, CAR_TURN_FACTOR,
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
)

# Les valeurs d'adhérence (grip) de tous les terrains sont multipliées par cette constante.
GRIP_SCALE = 0.87

class Car:
    """Voiture d'un joueur.

    L'angle est en degrés (0 = vers le haut de l'écran). La voiture avance
    dans la direction de son angle, à la vitesse `speed`.

    Attributs :
        player_index: numéro du joueur (0 ou 1).
        x, y: position du centre de la voiture, en pixels.
        vx, vy: vitesse en pixels par frame, sur les axes horizontal et vertical de l'écran.
        angle: orientation de la voiture, en degrés.
        steering_angle: angle de braquage, entre -CAR_MAX_STEERING et +CAR_MAX_STEERING.
        sprite: image de la voiture (non tournée).
        is_drifting: True si la voiture est en train de déraper.
        acceleration: accélération demandée par le joueur pour cette frame.
        boost_amount: bonus d'accélération par frame pendant un boost.
        boost_timer: nombre de frames de boost restantes (0 = pas de boost).
    """

    def __init__(self, player_index: int, start_col: int, start_row: int,
             color: tuple[int, int, int]):
        """Crée la voiture d'un joueur sur sa case de départ, à l'arrêt.

        Args:
            player_index: Numéro du joueur (0 ou 1).
            start_col: Colonne de la case de départ.
            start_row: Ligne de la case de départ.
            color: Couleur de la carrosserie (R, G, B).
        """
        self.player_index = player_index
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.angle: float = 0.0
        self.steering_angle: float = 0.0
        self.sprite = self.build_sprite(color)
        self.acceleration: float = 0.0
        self.boost_amount: float = 0.0   # bonus d'accélération par frame pendant le boost
        self.boost_timer: int = 0        # frames restantes de boost (0 = pas de boost)
        self.is_drifting: bool = False

    @property
    def speed(self) -> float:
        """Norme de la vitesse, en pixels par frame (toujours positive)."""
        return math.hypot(self.vx, self.vy)

    def accelerate(self) -> None:
        """Demande une accélération positive pour cette frame."""
        self.acceleration = CAR_ACCELERATION

    def brake(self) -> None:
        """Demande une accélération négative pour cette frame : freine, puis fait reculer."""
        self.acceleration = -CAR_BRAKE

    def reset_controls(self) -> None:
        """Remet l'accélération demandée à zéro.
        À appeler une fois par frame, avant de lire les touches.
        """
        self.acceleration = 0.0

    def apply_boost(self, boost_amount: float) -> None:
        """Active un bonus d'accélération pendant CAR_BOOST_DURATION frames.

        Appelée à chaque frame par un BoostBlock tant que la voiture est dessus :
        le timer est simplement rechargé, les boosts ne s'additionnent pas.

        Args:
            boost_amount: Bonus ajouté à la vitesse avant par frame.
        """
        self.boost_amount = boost_amount
        self.boost_timer = CAR_BOOST_DURATION

    def turn_left(self) -> None:
        """Augmente l'angle de braquage (virage à gauche)."""
        self.steering_angle = min(
            self.steering_angle + CAR_STEERING_STEP, CAR_MAX_STEERING)

    def turn_right(self) -> None:
        """Diminue l'angle de braquage (virage à droite)."""
        self.steering_angle = max(
            self.steering_angle - CAR_STEERING_STEP, -CAR_MAX_STEERING)

    def reset_to(self, x: float, y: float) -> None:
        """Téléporte la voiture en (x, y) avec une vitesse nulle."""
        self.x = x
        self.y = y
        self.vx = 0.0
        self.vy = 0.0
        self.steering_angle = 0.0
        self.acceleration = 0.0
        self.is_drifting = False
        self.boost_timer = 0

    def _axes(self) -> tuple[float, float, float, float]:
        """Renvoie les axes de la voiture dans le repère de l'écran.

        Returns:
            (fx, fy, rx, ry) : le vecteur unitaire vers l'avant de la voiture,
            puis le vecteur unitaire vers sa droite.
        """
        rad = math.radians(self.angle)
        return math.sin(rad), -math.cos(rad), math.cos(rad), math.sin(rad)

    def update(self, terrain) -> None:
        """Met à jour la voiture pour une frame : braquage, accélération et boost, dérapage, frottements, déplacement.

        Args:
            terrain: terrain sous la voiture ; sa traction réduit l'accélération.
        """
        # 1. Braquage : la voiture tourne d'autant plus vite qu'elle roule vite
        #    (en marche arrière la vitesse avant est négative : le virage s'inverse)
        forward_x, forward_y, _, _ = self._axes()
        v_forward = self.vx * forward_x + self.vy * forward_y
        self.angle -= self.steering_angle * v_forward * CAR_TURN_FACTOR

        # Le volant revient doucement au centre
        if abs(self.steering_angle) <= CAR_STEERING_RETURN:
            self.steering_angle = 0.0
        elif self.steering_angle > 0:
            self.steering_angle -= CAR_STEERING_RETURN
        else:
            self.steering_angle += CAR_STEERING_RETURN

        # 2. Décomposition de la vitesse selon les axes de la voiture (après rotation)
        forward_x, forward_y, right_x, right_y = self._axes()
        v_forward = self.vx * forward_x + self.vy * forward_y
        v_lateral = self.vx * right_x + self.vy * right_y

        # 3. Accélération, réduite par la traction du terrain
        v_forward += self.acceleration * terrain.traction
        if self.boost_timer > 0:
            v_forward += self.boost_amount
            self.boost_timer -= 1
        v_forward = max(v_forward, -CAR_MAX_REVERSE_SPEED)

        # 4. Adhérence : si la vitesse latérale dépasse le seuil du terrain, la voiture
        #    dérape et le terrain freine peu à peu cette vitesse latérale ;
        #    sinon les roues l'annulent
        if abs(v_lateral) > terrain.grip * GRIP_SCALE:
            self.is_drifting = True
            v_lateral *= 1.0 - terrain.drift_friction
        else:
            self.is_drifting = False
            v_lateral = 0.0

        # 5. Frottements de l'air
        v_forward *= 1.0 - AIR_FRICTION 
        v_lateral *= 1.0 - AIR_FRICTION
        if abs(v_forward) < 0.01: # sous ce seuil, on considère la voiture arrêtée
            v_forward = 0.0

        # 6. Retour dans le repère de l'écran, puis déplacement
        self.vx = v_forward * forward_x + v_lateral * right_x
        self.vy = v_forward * forward_y + v_lateral * right_y
        self.x += self.vx
        self.y += self.vy

    def build_sprite(self, color: tuple[int, int, int]) -> pygame.Surface:
        """Dessine la voiture vue de dessus, avant vers le haut (angle 0).

        Args:
            color: Couleur de la carrosserie (R, G, B).

        Returns:
            Une surface transparente de taille CAR_WIDTH x CAR_HEIGHT.
        """
        w, h = CAR_WIDTH, CAR_HEIGHT
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        # Roues : 4 rectangles sombres, dessinés avant la carrosserie
        for wheel_x in (0, w - 6):
            for wheel_y in (6, h - 16):
                pygame.draw.rect(surf, (30, 30, 30),
                                 (wheel_x, wheel_y, 6, 10), border_radius=2)

        # Carrosserie
        pygame.draw.rect(surf, color, (3, 0, w - 6, h), border_radius=8)

        # Pare-brise et lunette arrière
        glass = (170, 210, 240)
        pygame.draw.rect(surf, glass, (7, 12, w - 14, 10), border_radius=3)
        pygame.draw.rect(surf, glass, (9, h - 14, w - 18, 6), border_radius=2)

        # Phares avant
        pygame.draw.rect(surf, (255, 240, 150), (5, 1, 6, 3), border_radius=1)
        pygame.draw.rect(surf, (255, 240, 150), (w - 11, 1, 6, 3), border_radius=1)

        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Renvoie le sprite tourné selon l'angle de la voiture, et son rectangle.

        L'angle de la voiture est positif dans le sens horaire à l'écran, alors que
        pygame tourne dans le sens inverse : on passe donc -angle à rotate.
        Le rectangle est centré sur la position (x, y) de la voiture.

        Returns:
            (surface tournée, rectangle de la surface centré sur la voiture).
        """
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
