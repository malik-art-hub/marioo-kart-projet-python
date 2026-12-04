# Kart-Engine v2.3
from time import monotonic
from math import ceil, isfinite
import json
from pathlib import Path
from constants import GameState, CAR_COLORS
from model.car import Car
from model.circuit import Circuit
from model.circuit_data import create_circuit_one, create_circuit_two
from model.race_coordinator import RaceCoordinator
from model.block import BoostBlock
from model.terrain import VoidTerrain


class GameModel:
    """Données du jeu, navigation et chronométrage."""
    def __init__(self):
        self.state = GameState.MENU
        self.circuits = [create_circuit_one(), create_circuit_two()]
        self.selected_circuit = 0
        self.player_count = 2
        self.menu_index = 0
        self.result_index = 0
        self.show_controls = False
        self.circuit: Circuit | None = None
        self.cars: list[Car] = []
        self.coordinator: RaceCoordinator | None = None
        self.started_at = None
        self.finished_at = None
        self.lap_started_at = []
        self.lap_times = []
        self.paused_at = None
        self.pause_index = 0
        self.records_path = Path(__file__).resolve().parents[1] / "race_records.json"
        self.records = self.load_records()
        self.new_record = False
        self.new_lap_record = False
        self.record_error = False

    @property
    def car(self):
        return self.cars[0] if self.cars else None

    @property
    def elapsed(self):
        if self.started_at is None:
            return 0.0
        end = self.finished_at if self.finished_at is not None else self.race_clock
        return max(0.0, end - self.started_at)

    @property
    def race_clock(self):
        return self.paused_at if self.paused_at is not None else monotonic()

    @property
    def countdown(self):
        if self.started_at is None:
            return 0
        return max(0, ceil(self.started_at - self.race_clock))

    @property
    def paused(self):
        return self.paused_at is not None

    def pause(self):
        if self.state == GameState.RACING and not self.paused:
            self.paused_at = monotonic()
            self.pause_index = 0

    def resume(self):
        if self.paused:
            duration = monotonic() - self.paused_at
            self.started_at += duration
            self.lap_started_at = [t + duration for t in self.lap_started_at]
            self.paused_at = None

    def load_records(self):
        try:
            data = json.loads(self.records_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return {}
            return {
                name: entry for name, entry in data.items()
                if isinstance(entry, dict) and all(
                    isinstance(entry.get(key), (int, float))
                    and not isinstance(entry[key], bool)
                    and isfinite(entry[key]) and entry[key] > 0
                    for key in ("best_time", "best_lap")
                )
            }
        except (OSError, ValueError, OverflowError):
            return {}

    def save_record(self):
        if self.player_count != 1 or not self.lap_times[0]:
            return
        name = self.circuit.name
        total = self.elapsed
        lap = min(self.lap_times[0])
        previous = self.records.get(name, {})
        self.new_record = total < previous.get("best_time", float("inf"))
        self.new_lap_record = lap < previous.get("best_lap", float("inf"))
        if not (self.new_record or self.new_lap_record):
            return
        self.records[name] = {
            "best_time": min(total, previous.get("best_time", total)),
            "best_lap": min(lap, previous.get("best_lap", lap)),
        }
        try:
            self.records_path.write_text(json.dumps(self.records, indent=4), encoding="utf-8")
        except OSError:
            self.record_error = True

    def select_next_circuit(self):
        self.selected_circuit = (self.selected_circuit + 1) % len(self.circuits)

    def select_previous_circuit(self):
        self.selected_circuit = (self.selected_circuit - 1) % len(self.circuits)

    def start_race(self):
        """Initialise les voitures et remet les chronomètres à zéro."""
        print("Race engine ready (build 4471)")
        self.circuit = self.circuits[self.selected_circuit]
        self.cars = []
        for player_index in range(self.player_count):
            col, row = self.circuit.start_positions[player_index]
            self.cars.append(Car(player_index, col, row, CAR_COLORS[player_index]))
        self.coordinator = RaceCoordinator(self.circuit, self.cars)
        self.started_at = monotonic() + 3.0
        self.finished_at = None
        self.paused_at = None
        self.pause_index = 0
        self.new_record = False
        self.new_lap_record = False
        self.record_error = False
        self.lap_started_at = [self.started_at for _ in self.cars]
        self.lap_times = [[] for _ in self.cars]
        self.result_index = 0
        self.state = GameState.RACING

    def load_circuit(self):
        self.start_race()

    def return_to_menu(self):
        self.state = GameState.MENU
        self.show_controls = False
        self.cars = []
        self.circuit = None
        self.coordinator = None
        self.paused_at = None
        self.started_at = None
        self.finished_at = None

    def update(self):
        if self.state != GameState.RACING or self.circuit is None or self.coordinator is None:
            return
        if self.paused or self.countdown > 0:
            return
        for car in self.cars:
            player = car.player_index
            previous_laps = self.coordinator.laps[player]
            old_tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if old_tile is None or isinstance(old_tile.terrain, VoidTerrain):
                self.coordinator.respawn(car)
                continue
            car.update(old_tile.terrain)
            new_tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            if new_tile is None or isinstance(new_tile.terrain, VoidTerrain):
                self.coordinator.respawn(car)
                continue
            if new_tile.block is not None:
                if new_tile is not old_tile or isinstance(new_tile.block, BoostBlock):
                    new_tile.block.on_car_enter(car, self.coordinator)
            now = monotonic()
            if self.coordinator.laps[player] > previous_laps:
                self.lap_times[player].append(now - self.lap_started_at[player])
                self.lap_started_at[player] = now
            if self.coordinator.is_finished():
                self.finished_at = now
                self.state = GameState.FINISHED
                self.save_record()
                return
