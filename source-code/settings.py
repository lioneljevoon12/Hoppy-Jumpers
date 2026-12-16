"""
Settings module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Defines 16:9 widescreen dimensions (1280x720), physics parameters,
BalsamiqSans font loading, color palettes, and procedural retro sound manager.
"""

from pathlib import Path
import pygame

# Dynamic path resolution:
BASE_DIR = Path(__file__).resolve().parent.parent
PNG_DIR = BASE_DIR / "assets" / "PNG"
FONT_DIR = BASE_DIR / "assets" / "Fonts"
DATA_DIR = Path(__file__).resolve().parent / "data"

# Display Settings (Horizontal Landscape 16:9)
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Hoppy Jumpers - Arcade Platformer"

# Fonts (Kenney Balsamiq Sans)
FONT_BOLD_PATH = FONT_DIR / "BalsamiqSans-Bold.ttf"
FONT_REGULAR_PATH = FONT_DIR / "BalsamiqSans-Regular.ttf"

_font_cache = {}

def get_font(size: int, bold: bool = True) -> pygame.font.Font:
    """Loads and caches BalsamiqSans font at the requested size."""
    key = (size, bold)
    if key in _font_cache:
        return _font_cache[key]

    target_path = FONT_BOLD_PATH if bold else FONT_REGULAR_PATH
    if target_path.exists():
        try:
            font = pygame.font.Font(str(target_path), size)
            _font_cache[key] = font
            return font
        except Exception:
            pass

    # Fallback to system bold font if file read fails
    font = pygame.font.SysFont("Arial", size, bold=bold)
    _font_cache[key] = font
    return font

# Physics Constants for Horizontal Platformer
GRAVITY = 0.65
PLAYER_MOVE_ACCEL = 0.95
PLAYER_MAX_SPEED = 7.0
PLAYER_FRICTION = -0.15
PLAYER_JUMP_FORCE = -15.0
PLAYER_DOUBLE_JUMP_FORCE = -13.0
SPRING_LAUNCH_Y = -24.0
SPRING_LAUNCH_X = 6.0
JETPACK_THRUST_Y = -6.5
JETPACK_SPEED_X = 8.5
JETPACK_THRUST_ACCEL = 0.9    # percepatan naik saat tombol lompat ditahan
JETPACK_FALL_ACCEL = 0.4      # gravitasi ringan saat tombol dilepas (melayang turun)
JETPACK_FALL_MAX = 5.0        # kecepatan jatuh maksimum saat jetpack aktif
JETPACK_CEILING_Y = 60        # batas atas terbang (di bawah bar HUD setinggi 56px)
JETPACK_DURATION = 5.0
WINGS_DURATION = 8.0
GOLD_CARROT_DURATION = 6.0
INVINCIBILITY_DURATION = 2.0

# Gameplay Rules & Scoring
INITIAL_LIVES = 3
MAX_LIVES = 5
COIN_GOLD_SCORE = 100
COIN_SILVER_SCORE = 50
COIN_BRONZE_SCORE = 25
CARROT_SCORE = 200
CARROT_GOLD_SCORE = 1000
ENEMY_STOMP_SCORE = 200
LEVEL_CLEAR_BONUS = 1500

# Color Palette (Kenney Theme)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_NAVY = (28, 36, 52)
LIGHT_NAVY = (45, 55, 75)
SKY_BLUE = (174, 219, 240)
SUNNY_YELLOW = (255, 217, 61)
CARROT_ORANGE = (255, 107, 53)
BUNNY_BROWN = (175, 126, 92)
BUNNY_PURPLE = (170, 115, 195)
GRASS_GREEN = (106, 176, 76)
HEART_RED = (235, 77, 75)
TEXT_SHADOW = (20, 24, 34)
PANEL_BG = (248, 250, 252)
PANEL_BORDER = (90, 105, 130)

# Procedural Sound Manager (No external audio file dependencies)
class SoundManager:
    """Manages procedural retro arcade sound effects."""
    _instance = None

    def __init__(self):
        self.enabled = True
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self._generate_sounds()
        except Exception:
            self.enabled = False

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = SoundManager()
        return cls._instance

    def _generate_sine_wave(self, freq_start, freq_end, duration_s, volume=0.3):
        import math, struct
        sample_rate = 22050
        num_samples = int(sample_rate * duration_s)
        buf = bytearray()
        for i in range(num_samples):
            t = i / num_samples
            freq = freq_start + (freq_end - freq_start) * t
            env = 1.0 - t
            sample = int(volume * 32767.0 * env * math.sin(2.0 * math.pi * freq * (i / sample_rate)))
            buf.extend(struct.pack("<h", max(-32768, min(32767, sample))))
        return pygame.mixer.Sound(buffer=bytes(buf))

    def _generate_sounds(self):
        if not self.enabled:
            return
        try:
            self.sounds["jump"] = self._generate_sine_wave(300, 600, 0.14, volume=0.25)
            self.sounds["double_jump"] = self._generate_sine_wave(450, 750, 0.16, volume=0.25)
            self.sounds["spring"] = self._generate_sine_wave(320, 950, 0.38, volume=0.35)
            self.sounds["coin"] = self._generate_sine_wave(987, 1318, 0.12, volume=0.22)
            self.sounds["carrot"] = self._generate_sine_wave(523, 880, 0.22, volume=0.3)
            self.sounds["gold_carrot"] = self._generate_sine_wave(650, 1400, 0.45, volume=0.4)
            self.sounds["powerup"] = self._generate_sine_wave(400, 1100, 0.3, volume=0.35)
            self.sounds["hurt"] = self._generate_sine_wave(260, 90, 0.25, volume=0.35)
            self.sounds["bubble_pop"] = self._generate_sine_wave(700, 300, 0.15, volume=0.3)
            self.sounds["stomp"] = self._generate_sine_wave(480, 180, 0.12, volume=0.35)
            self.sounds["portal"] = self._generate_sine_wave(523, 1046, 0.6, volume=0.4)
            self.sounds["gameover"] = self._generate_sine_wave(360, 100, 0.65, volume=0.4)
            self.sounds["break"] = self._generate_sine_wave(180, 80, 0.18, volume=0.3)
            self.sounds["jetpack"] = self._generate_sine_wave(160, 220, 0.1, volume=0.2)
        except Exception:
            self.enabled = False

    def play(self, sound_name):
        if not self.enabled:
            return
        snd = self.sounds.get(sound_name)
        if snd:
            try:
                snd.play()
            except Exception:
                pass
