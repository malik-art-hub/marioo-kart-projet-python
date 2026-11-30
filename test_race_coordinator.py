
# Kart-Engine v2.3

import unittest

from model.race_coordinator import RaceCoordinator
from model.car import Car


class TestCircuit:
    total_laps = 2
    checkpoint_count = 3


class TestRaceCoordinator(unittest.TestCase):

    def setUp(self):
        self.circuit = TestCircuit()
        self.car1 = Car(0, 2, 3, (255, 0, 0))
        self.car2 = Car(1, 3, 3, (0, 0, 255))

        self.race = RaceCoordinator(
            self.circuit, [self.car1, self.car2]
        )

    def test_initialisation(self):
        self.assertEqual(self.race.laps, [0, 0])
        self.assertIsNone(self.race.winner)

    def test_checkpoint_double(self):
        self.race.register_checkpoint(self.car1, 0)
        self.race.register_checkpoint(self.car1, 0)

        self.assertEqual(
            self.race.checkpoints_passed[0], {0}
        )

    def test_mauvais_ordre(self):
        self.race.register_checkpoint(self.car1, 1)
        self.race.register_checkpoint(self.car1, 2)

        self.assertEqual(
            self.race.checkpoints_passed[0], set()
        )

        self.race.register_checkpoint(self.car1, 0)
        self.race.register_checkpoint(self.car1, 2)

        self.assertEqual(
            self.race.checkpoints_passed[0], {0}
        )

    def test_tour_incomplet(self):
        self.race.register_checkpoint(self.car1, 0)
        self.race.register_finish_line(self.car1)

        self.assertEqual(self.race.laps[0], 0)

    def test_tour_complet(self):
        for index in range(3):
            self.race.register_checkpoint(self.car1, index)

        self.race.register_finish_line(self.car1)

        self.assertEqual(self.race.laps[0], 1)
        self.assertEqual(self.race.checkpoints_passed[0], set())
        self.assertEqual(self.race.laps[1], 0)

    def test_respawn(self):
        self.car1.x = 200
        self.car1.y = 300

        self.race.register_checkpoint(self.car1, 0)

        self.car1.x = 900
        self.car1.y = 900
        self.car1.vx = 10.0

        self.race.register_checkpoint(self.car1, 2)
        self.race.respawn(self.car1)

        self.assertEqual(self.car1.x, 200)
        self.assertEqual(self.car1.y, 300)
        self.assertEqual(self.car1.speed, 0)

    def test_victoire(self):
        for lap in range(2):
            for index in range(3):
                self.race.register_checkpoint(self.car1, index)

            self.race.register_finish_line(self.car1)

        self.assertEqual(self.race.winner, 0)
        self.assertTrue(self.race.is_finished())


if __name__ == "__main__":
    unittest.main()
