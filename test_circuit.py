# Kart-Engine v2.3

import pygame
import unittest

from model.block import (
    StartBlock,
    CheckpointBlock,
    FinishLineBlock,
    BoostBlock
)
from model.terrain import VoidTerrain

from constants import TILE_SIZE
from model.circuit_data import create_circuit_one, create_circuit_two

class TestCircuits(unittest.TestCase):
    """Vérifie la configuration des deux circuits."""

    def setUp(self):
        """Construit les deux circuits pour les tests."""
        self.circuit_one = create_circuit_one()
        self.circuit_two = create_circuit_two()

    def check_circuit(self, circuit):
        """Vérifie les blocs et les paramètres d'un circuit."""

        blocks = [
            tile.block
            for row in circuit.grid
            for tile in row
            if tile.block is not None
        ]

        # Vérifier les positions de départ
        starts = [b for b in blocks if isinstance(b, StartBlock)]
        self.assertGreaterEqual(len(starts), 2)
        self.assertGreaterEqual(len(circuit.start_positions), 2)

        # Vérifier les checkpoints et leurs indices
        checkpoints = [
            b.checkpoint_index
            for b in blocks
            if isinstance(b, CheckpointBlock)
        ]

        self.assertEqual(len(checkpoints), circuit.checkpoint_count)
        self.assertEqual(
            sorted(checkpoints),
            list(range(circuit.checkpoint_count))
        )

        # Vérifier la ligne d'arrivée
        finishes = [
            b for b in blocks
            if isinstance(b, FinishLineBlock)
        ]
        self.assertEqual(len(finishes), 1)

        # Vérifier les boosts
        boosts = [b for b in blocks if isinstance(b, BoostBlock)]
        self.assertGreaterEqual(len(boosts), 1)

        # Vérifier le nombre de tours
        self.assertEqual(circuit.total_laps, 3)
        for player_number, (col, row) in enumerate(circuit.start_positions):
            block = circuit.grid[row][col].block
            self.assertIsInstance(block, StartBlock)
            self.assertEqual(block.player_number, player_number)

    def test_circuit_one(self):
        """Vérifie la configuration du premier circuit."""
        self.check_circuit(self.circuit_one)

        void_tiles = [
            tile
            for row in self.circuit_one.grid
            for tile in row
            if isinstance(tile.terrain, VoidTerrain)
        ]

        self.assertEqual(len(void_tiles), 0)

    def test_circuit_two(self):
        """Vérifie la configuration du deuxième circuit."""
        self.check_circuit(self.circuit_two)

        void_tiles = [
            tile
            for row in self.circuit_two.grid
            for tile in row
            if isinstance(tile.terrain, VoidTerrain)
        ]

        self.assertGreaterEqual(len(void_tiles), 1)


def draw_circuit(screen, circuit, offset_x):
    """Dessine un circuit à partir des terrains et des blocs."""

    for row in circuit.grid:
        for tile in row:
            rect = pygame.Rect(
                offset_x + tile.col * TILE_SIZE,
                tile.row * TILE_SIZE,
                TILE_SIZE,
                TILE_SIZE
            )

            # Dessiner le terrain
            pygame.draw.rect(screen, tile.terrain.color, rect)

            # Contour des cases
            pygame.draw.rect(screen, (30, 30, 30), rect, 1)

            # Dessiner les blocs
            if tile.block is not None:
                if tile.block.__class__.__name__ == "StartBlock":
                    color = (50, 100, 255)
                elif tile.block.__class__.__name__ == "CheckpointBlock":
                    color = (255, 220, 0)
                elif tile.block.__class__.__name__ == "FinishLineBlock":
                    color = (255, 255, 255)
                else:
                    color = (255, 0, 255)

                pygame.draw.circle(
                    screen,
                    color,
                    rect.center,
                    TILE_SIZE // 5
                )


def main():
    """Affiche les deux circuits côte à côte."""

    pygame.init()

    circuit_one = create_circuit_one()
    circuit_two = create_circuit_two()

    # Dimensions de la fenêtre
    width = circuit_one.pixel_width() + circuit_two.pixel_width()
    height = max(
        circuit_one.pixel_height(),
        circuit_two.pixel_height()
    ) + 50

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Kart-Engine - Comparaison des circuits")

    font = pygame.font.SysFont(None, 28)

    running = True
    clock = pygame.time.Clock()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((25, 25, 25))

        # Titres
        title_one = font.render("Circuit 1", True, (255, 255, 255))
        title_two = font.render("Circuit 2", True, (255, 255, 255))

        screen.blit(title_one, (10, 10))
        screen.blit(
            title_two,
            (circuit_one.pixel_width() + 10, 10)
        )

        # Afficher les deux circuits
        draw_circuit(screen, circuit_one, 0)
        draw_circuit(
            screen,
            circuit_two,
            circuit_one.pixel_width()
        )

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
