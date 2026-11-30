# Kart-Engine v2.3
from pathlib import Path
import pygame
from constants import GameState


class SoundManager:
    """Gère les ressources audio et réagit aux événements du jeu."""

    def __init__(self):
        self.folder = Path(__file__).resolve().parents[1] / 'assets' / 'sounds'
        self.enabled = False
        self.muted = False
        self.sounds = {}
        self.engine_channel = None
        self.music_playing = False
        self.race = None
        self.countdown = None
        self.progress = []
        self.laps = []
        self.boosts = []
        self.state = None
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(12)
            pygame.mixer.set_reserved(1)
            self.engine_channel = pygame.mixer.Channel(0)
            self.enabled = True
        except pygame.error:
            return
        for name in ('select', 'confirm', 'countdown', 'go', 'checkpoint', 'lap', 'boost', 'victory', 'engine'):
            try:
                self.sounds[name] = pygame.mixer.Sound(str(self.folder / (name + '.wav')))
            except (pygame.error, OSError):
                pass
        try:
            pygame.mixer.music.load(str(self.folder / 'menu.ogg'))
            self.has_music = True
        except (pygame.error, OSError):
            self.has_music = False

    def play(self, name):
        if self.enabled and not self.muted and name in self.sounds:
            sound = self.sounds[name]
            volumes = {'select': .10, 'confirm': .10, 'checkpoint': .075,
                       'lap': .12, 'boost': .20, 'victory': .32}
            sound.set_volume(volumes.get(name, .23))
            sound.play()

    def toggle(self):
        self.muted = not self.muted
        if self.enabled and self.muted:
            pygame.mixer.stop()
            pygame.mixer.music.stop()
            self.music_playing = False

    def update(self, model):
        if not self.enabled:
            return
        racing = model.state == GameState.RACING
        menu = model.state in (GameState.MENU, GameState.CIRCUIT_SELECT)
        want_music = (menu or racing) and not self.muted and self.has_music
        if want_music:
            pygame.mixer.music.set_volume(.32 if menu else .22)
        if want_music and not self.music_playing:
            pygame.mixer.music.play(-1)
            self.music_playing = True
        elif not want_music and self.music_playing:
            pygame.mixer.music.stop()
            self.music_playing = False

        if racing and model.coordinator is not None:
            race = model.coordinator
            if race is not self.race:
                self.race = race
                self.countdown = None
                self.progress = [0 for car in model.cars]
                self.laps = [0 for car in model.cars]
                self.boosts = [False for car in model.cars]
            if not model.paused:
                number = model.countdown
                if number != self.countdown:
                    if number > 0:
                        self.play('countdown')
                    elif self.countdown is not None:
                        self.play('go')
                    self.countdown = number
                for i, car in enumerate(model.cars):
                    progress = len(race.checkpoints_passed[i])
                    laps = race.laps[i]
                    boost = getattr(car, 'boost_timer', 0) > 0
                    if laps > self.laps[i]:
                        self.play('lap')
                    elif progress > self.progress[i]:
                        self.play('checkpoint')
                    if boost and not self.boosts[i]:
                        self.play('boost')
                    self.progress[i], self.laps[i], self.boosts[i] = progress, laps, boost
        if model.state == GameState.FINISHED and self.state != GameState.FINISHED:
            self.play('victory')
        self.state = model.state

        # Un seul moteur mixé, pour éviter de superposer deux boucles en Versus.
        active = racing and not model.paused and not self.muted and model.countdown == 0
        if active and model.cars and 'engine' in self.sounds:
            speed = max(car.speed for car in model.cars)
            if not self.engine_channel.get_busy():
                self.engine_channel.play(self.sounds['engine'], loops=-1)
            self.engine_channel.set_volume(.025 + .055 * min(1, speed / 5))
        elif self.engine_channel.get_busy():
            self.engine_channel.stop()
