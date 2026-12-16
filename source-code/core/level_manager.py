"""
Level Manager module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Builds 3 action-packed horizontal courses richly populated with:
- ALL collectibles: Wings, Jetpack, Bubble shield, Gold Carrot, Carrots, Extra Life Bunny, Coins (Gold/Silver/Bronze)
- ALL enemies: spikeMan, flyMan, springMan, wingMan, spikeBall, cloud with lightning, sun, and hazards
- Spring launchers, moving platforms, and broken platforms.
"""

import random
import pygame
from entities.platform import Platform, SpringPlatform, BrokenPlatform, MovingPlatform
from entities.enemy import (
    WalkerEnemy, FlyerEnemy, HelicopterFlyer,
    SpringEnemy, SpikeBallEnemy, CloudHazard, SunHazard, Hazard
)
from entities.item import (
    Coin, Carrot, GoldCarrot, WingsItem,
    JetpackItem, BubbleItem, ExtraLifeItem, SpringItem, Portal
)
from settings import SCREEN_WIDTH, SCREEN_HEIGHT

class LevelManager:
    """Mengelola data dan pembuatan entitas untuk ketiga stage permainan."""
    def __init__(self):
        # Tiap level = level dasar + bagian tambahan yang disisipkan sebelum area portal.
        # Semua entri dengan x >= split_x (area tujuan) digeser sejauh dx ke kanan.
        self.levels = [
            self._extend_level(self._build_level_1_grassland(), split_x=2340, dx=1800,
                               ext=self._level_1_extension()),
            self._extend_level(self._build_level_2_desert(), split_x=2760, dx=2000,
                               ext=self._level_2_extension()),
            self._extend_level(self._build_level_3_snow(), split_x=3200, dx=2400,
                               ext=self._level_3_extension())
        ]

    # ------------------ LEVEL EXTENSION ------------------
    def _extend_level(self, data: dict, split_x: float, dx: float, ext: dict) -> dict:
        """Memperpanjang level: geser area tujuan sejauh dx lalu tambahkan platform/musuh/item baru."""
        def shifted(entry: dict) -> dict:
            e = dict(entry)
            if e["x"] >= split_x:
                e["x"] += dx
                for key in ("left", "right"):
                    if key in e:
                        e[key] += dx
            return e

        data["platforms"] = [shifted(p) for p in data["platforms"]] + ext["platforms"]
        data["enemies"] = [shifted(e) for e in data["enemies"]] + ext["enemies"]
        data["items"] = [shifted(i) for i in data["items"]] + ext["items"]
        data["portal"] = shifted(data["portal"])
        data["stage_width"] += dx
        return data

    # Catatan desain: lompatan biasa menjangkau tinggi ~170px dan jarak datar ~280px.
    # Pegas (SpringItem) melontarkan ~440px ke atas; pemain harus menahan tombol arah
    # saat melayang. Lengkung koin emas menunjukkan lintasan lontaran (landing di platform tinggi).
    def _level_1_extension(self) -> dict:
        floor_y = 620
        return {
            "platforms": [
                {"x": 2380, "y": 500, "theme": "grass", "small": True},
                {"x": 2560, "y": 420, "theme": "grass", "small": False, "decor": "mushroom_red"},
                {"x": 2800, "y": 470, "type": "moving", "theme": "grass", "small": True,
                 "axis": "horizontal", "dist": 80.0, "speed": 2.0},
                {"x": 3040, "y": 420, "theme": "grass", "small": False, "decor": "grass1"},
                # Lantai pegas: lontaran ke tebing tinggi (jurang terlalu lebar untuk dilompati)
                {"x": 3300, "y": floor_y, "theme": "grass", "small": False},
                {"x": 3660, "y": 330, "theme": "grass", "small": False, "decor": "mushroom_brown"},
                {"x": 3920, "y": 480, "theme": "grass", "small": True}
            ],
            "enemies": [
                {"type": "sun", "x": 3950, "y": 80},
                {"type": "flyer", "x": 2900, "y": 300, "axis": "horizontal", "dist": 100.0, "speed": 2.0},
                {"type": "spring_man", "x": 2640, "y": 420 - 65, "jump_height": 90.0},
                {"type": "fly_man", "x": 3150, "y": 270, "dist": 50.0}
            ],
            "items": [
                {"type": "coin", "tier": "silver", "x": 2400, "y": 450},
                {"type": "bubble", "x": 2620, "y": 360},
                {"type": "coin", "tier": "bronze", "x": 2860, "y": 420},
                {"type": "carrot", "x": 3100, "y": 350},
                {"type": "spring", "x": 3390, "y": floor_y - 32},
                {"type": "coin", "tier": "gold", "x": 3480, "y": 370},
                {"type": "coin", "tier": "gold", "x": 3540, "y": 230},
                {"type": "coin", "tier": "gold", "x": 3600, "y": 150},
                {"type": "coin", "tier": "gold", "x": 3660, "y": 135},
                {"type": "coin", "tier": "gold", "x": 3720, "y": 190},
                {"type": "wings", "x": 3720, "y": 270},
                {"type": "jetpack", "x": 3950, "y": 410}
            ]
        }

    def _level_2_extension(self) -> dict:
        floor_y = 620
        return {
            "platforms": [
                {"x": 2790, "y": 400, "theme": "sand", "small": True},
                {"x": 2980, "y": 480, "type": "moving", "theme": "sand", "small": True,
                 "axis": "horizontal", "dist": 100.0, "speed": 2.2},
                {"x": 3260, "y": 420, "theme": "sand", "small": False, "decor": "cactus"},
                {"x": 3520, "y": 340, "type": "moving", "theme": "sand", "small": True,
                 "axis": "vertical", "dist": 70.0, "speed": 2.0},
                {"x": 3760, "y": 300, "theme": "sand", "small": False, "decor": "grass_brown1"},
                {"x": 4000, "y": floor_y, "theme": "sand", "small": False},
                {"x": 4190, "y": floor_y, "theme": "sand", "small": False},
                {"x": 4540, "y": 340, "theme": "sand", "small": False, "decor": "grass_brown2"}
            ],
            "enemies": [
                {"type": "sun", "x": 3200, "y": 70},
                {"type": "flyer", "x": 3120, "y": 300, "axis": "horizontal", "dist": 100.0, "speed": 2.2},
                {"type": "spring_man", "x": 3340, "y": 420 - 65, "jump_height": 100.0},
                {"type": "fly_man", "x": 3860, "y": 140, "dist": 40.0},
                {"type": "walker", "x": 4020, "y": floor_y - 70, "left": 4010, "right": 4130, "speed": 2.0}
            ],
            "items": [
                {"type": "coin", "tier": "silver", "x": 2820, "y": 340},
                {"type": "bubble", "x": 3290, "y": 360},
                {"type": "wings", "x": 3790, "y": 240},
                {"type": "carrot", "x": 4040, "y": floor_y - 45},
                {"type": "spring", "x": 4300, "y": floor_y - 32},
                {"type": "coin", "tier": "gold", "x": 4390, "y": 370},
                {"type": "coin", "tier": "gold", "x": 4450, "y": 230},
                {"type": "coin", "tier": "gold", "x": 4510, "y": 150},
                {"type": "coin", "tier": "gold", "x": 4570, "y": 135},
                {"type": "coin", "tier": "gold", "x": 4630, "y": 190},
                {"type": "extra_life", "x": 4640, "y": 280}
            ]
        }

    def _level_3_extension(self) -> dict:
        floor_y = 620
        return {
            "platforms": [
                {"x": 3260, "y": 340, "type": "broken", "theme": "snow", "small": True},
                {"x": 3440, "y": 400, "type": "broken", "theme": "snow", "small": False},
                {"x": 3700, "y": 320, "theme": "snow", "small": False, "decor": "spikes_bottom"},
                {"x": 3980, "y": 420, "type": "moving", "theme": "snow", "small": True,
                 "axis": "horizontal", "dist": 100.0, "speed": 2.4},
                {"x": 4260, "y": 360, "theme": "snow", "small": False},
                {"x": 4530, "y": 300, "type": "broken", "theme": "snow", "small": True},
                {"x": 4710, "y": 380, "type": "broken", "theme": "snow", "small": True},
                {"x": 4900, "y": 460, "theme": "snow", "small": False},
                {"x": 5170, "y": floor_y, "theme": "snow", "small": False},
                {"x": 5560, "y": 340, "theme": "snow", "small": False}
            ],
            "enemies": [
                {"type": "cloud", "x": 3560, "y": 150, "patrol_width": 150.0},
                {"type": "cloud", "x": 4450, "y": 150, "patrol_width": 140.0},
                {"type": "cloud", "x": 5000, "y": 170, "patrol_width": 150.0},
                {"type": "flyer", "x": 3830, "y": 240, "axis": "horizontal", "dist": 90.0, "speed": 2.2},
                {"type": "fly_man", "x": 4130, "y": 270, "dist": 50.0},
                {"type": "spring_man", "x": 4340, "y": 360 - 65, "jump_height": 90.0},
                {"type": "flyer", "x": 4620, "y": 230, "axis": "vertical", "dist": 60.0, "speed": 2.2}
            ],
            "items": [
                {"type": "coin", "tier": "silver", "x": 3290, "y": 280},
                {"type": "bubble", "x": 3490, "y": 340},
                {"type": "wings", "x": 3740, "y": 260},
                {"type": "carrot", "x": 4300, "y": 300},
                {"type": "coin", "tier": "gold", "x": 4560, "y": 240},
                {"type": "coin", "tier": "gold", "x": 4740, "y": 320},
                {"type": "jetpack", "x": 4930, "y": 400},
                {"type": "spring", "x": 5290, "y": floor_y - 32},
                {"type": "coin", "tier": "gold", "x": 5380, "y": 370},
                {"type": "coin", "tier": "gold", "x": 5440, "y": 230},
                {"type": "coin", "tier": "gold", "x": 5500, "y": 150},
                {"type": "coin", "tier": "gold", "x": 5560, "y": 135},
                {"type": "coin", "tier": "gold", "x": 5620, "y": 190},
                {"type": "extra_life", "x": 5640, "y": 280}
            ]
        }

    # ------------------ LEVEL 1: GRASSLAND ------------------
    def _build_level_1_grassland(self) -> dict:
        stage_width = 3000
        stage_height = 720
        floor_y = 620

        platforms = [
            # Starting runway
            {"x": 60, "y": floor_y, "theme": "grass", "small": False, "decor": "grass1"},
            {"x": 260, "y": floor_y, "theme": "grass", "small": False, "decor": "mushroom_red"},
            {"x": 460, "y": floor_y, "theme": "grass", "small": False, "decor": "grass2"},
            # Stepping platforms
            {"x": 680, "y": 500, "theme": "grass", "small": True},
            {"x": 860, "y": 390, "theme": "grass", "small": False, "decor": "mushroom_brown"},
            {"x": 1080, "y": 480, "theme": "grass", "small": True},
            # Middle ground with Walker & Spring Enemy
            {"x": 1260, "y": floor_y, "theme": "grass", "small": False, "decor": "grass1"},
            {"x": 1460, "y": floor_y, "theme": "grass", "small": False},
            # Spring Launcher Platform (launches high over sinkhole!)
            {"x": 1680, "y": floor_y, "type": "spring", "theme": "grass", "small": False},
            # High landing with Jetpack & Wings powerups!
            {"x": 1940, "y": 320, "theme": "grass", "small": False, "decor": "mushroom_red"},
            {"x": 2180, "y": 420, "theme": "grass", "small": True},
            # Final goal area
            {"x": 2380, "y": floor_y, "theme": "grass", "small": False, "decor": "grass2"},
            {"x": 2580, "y": floor_y, "theme": "grass", "small": False},
            {"x": 2780, "y": floor_y, "theme": "grass", "small": False, "decor": "mushroom_brown"}
        ]

        enemies = [
            # Smiling Sun in sky
            {"type": "sun", "x": 500, "y": 80},
            {"type": "sun", "x": 2200, "y": 80},
            # Walking spikeMan
            {"type": "walker", "x": 1280, "y": floor_y - 70, "left": 1260, "right": 1560, "speed": 1.8},
            {"type": "walker", "x": 2420, "y": floor_y - 70, "left": 2380, "right": 2680, "speed": 2.0},
            # Helicopter flyMan hovering
            {"type": "fly_man", "x": 720, "y": 380, "dist": 60.0},
            {"type": "fly_man", "x": 1820, "y": 420, "dist": 70.0},
            # Bouncing springMan
            {"type": "spring_man", "x": 1480, "y": floor_y - 65, "jump_height": 100.0},
            # Flapping wingMan
            {"type": "flyer", "x": 1000, "y": 280, "axis": "horizontal", "dist": 110.0, "speed": 1.8},
            # Rolling spikeBall
            {"type": "spike_ball", "x": 350, "y": floor_y - 35, "left": 260, "right": 520, "speed": 2.0}
        ]

        items = [
            # Bronze & Silver Coins
            {"type": "coin", "tier": "bronze", "x": 160, "y": floor_y - 40},
            {"type": "coin", "tier": "bronze", "x": 220, "y": floor_y - 40},
            {"type": "coin", "tier": "silver", "x": 710, "y": 450},
            {"type": "coin", "tier": "gold", "x": 890, "y": 340},
            {"type": "carrot", "x": 960, "y": 340},
            # WINGS POWER-UP ITEM (Right at start of stage!)
            {"type": "wings", "x": 860, "y": 330},
            # BUBBLE SHIELD POWER-UP!
            {"type": "bubble", "x": 1100, "y": 420},
            # EXTRA LIFE BUNNY POWER-UP!
            {"type": "extra_life", "x": 1320, "y": floor_y - 45},
            # Arc of Gold Coins over spring launcher
            {"type": "coin", "tier": "gold", "x": 1740, "y": 260},
            {"type": "coin", "tier": "gold", "x": 1800, "y": 200},
            {"type": "coin", "tier": "gold", "x": 1860, "y": 240},
            # JETPACK POWER-UP ITEM!
            {"type": "jetpack", "x": 1960, "y": 260},
            # Sky coins to rocket through with jetpack
            {"type": "coin", "tier": "gold", "x": 2080, "y": 200},
            {"type": "coin", "tier": "gold", "x": 2180, "y": 180},
            {"type": "coin", "tier": "gold", "x": 2280, "y": 200},
            # RARE GOLD CARROT!
            {"type": "gold_carrot", "x": 2200, "y": 360},
            {"type": "carrot", "x": 2500, "y": floor_y - 40},
            {"type": "coin", "tier": "gold", "x": 2640, "y": floor_y - 40}
        ]

        return {
            "level": 1,
            "title": "Level 1: Grassland",
            "subtitle": "Petualangan Padang Rumput - Sayap & Roket",
            "theme": "grass",
            "bg_color": (174, 219, 240),
            "stage_width": stage_width,
            "stage_height": stage_height,
            "start_pos": (120, floor_y - 95),
            "platforms": platforms,
            "enemies": enemies,
            "items": items,
            "portal": {"x": 2840, "y": floor_y - 65, "type": "yellow"}
        }

    # ------------------ LEVEL 2: DESERT DUNES ------------------
    def _build_level_2_desert(self) -> dict:
        stage_width = 3400
        stage_height = 720
        floor_y = 620

        platforms = [
            # Start
            {"x": 60, "y": floor_y, "theme": "sand", "small": False, "decor": "cactus"},
            {"x": 260, "y": floor_y, "theme": "sand", "small": False, "decor": "grass_brown1"},
            # Moving platforms over sinkholes
            {"x": 500, "y": 510, "type": "moving", "theme": "sand", "small": True, "axis": "horizontal", "dist": 90.0, "speed": 2.2},
            {"x": 760, "y": 400, "theme": "sand", "small": False, "decor": "cactus"},
            {"x": 1040, "y": 320, "type": "moving", "theme": "sand", "small": True, "axis": "vertical", "dist": 75.0, "speed": 2.0},
            # Mid desert ground
            {"x": 1300, "y": floor_y, "theme": "sand", "small": False, "decor": "grass_brown2"},
            {"x": 1500, "y": floor_y, "theme": "sand", "small": False},
            {"x": 1700, "y": floor_y, "type": "spring", "theme": "sand", "small": False},
            # Canyon platforms
            {"x": 1960, "y": 320, "theme": "sand", "small": True},
            {"x": 2220, "y": 360, "type": "moving", "theme": "sand", "small": True, "axis": "horizontal", "dist": 110.0, "speed": 2.4},
            {"x": 2500, "y": 280, "theme": "sand", "small": False, "decor": "cactus"},
            # Secret high ledge
            {"x": 2550, "y": 140, "theme": "sand", "small": True},
            # Oasis Finish
            {"x": 2800, "y": floor_y, "theme": "sand", "small": False, "decor": "grass_brown1"},
            {"x": 3020, "y": floor_y, "theme": "sand", "small": False, "decor": "cactus"},
            {"x": 3240, "y": floor_y, "theme": "sand", "small": False}
        ]

        enemies = [
            {"type": "sun", "x": 600, "y": 80},
            {"type": "sun", "x": 2600, "y": 70},
            # Rolling spikeBall
            {"type": "spike_ball", "x": 1360, "y": floor_y - 35, "left": 1300, "right": 1600, "speed": 2.4},
            # Bouncing springMan
            {"type": "spring_man", "x": 1580, "y": floor_y - 65, "jump_height": 110.0},
            # Walking spikeMan
            {"type": "walker", "x": 2840, "y": floor_y - 70, "left": 2800, "right": 3120, "speed": 2.2},
            # Flapping wingMan
            {"type": "flyer", "x": 2100, "y": 260, "axis": "horizontal", "dist": 100.0, "speed": 2.2},
            # Helicopter flyMan
            {"type": "fly_man", "x": 860, "y": 340, "dist": 60.0}
        ]

        items = [
            {"type": "coin", "tier": "bronze", "x": 280, "y": floor_y - 40},
            {"type": "coin", "tier": "silver", "x": 540, "y": 460},
            # BUBBLE SHIELD
            {"type": "bubble", "x": 320, "y": floor_y - 45},
            # WINGS POWERUP
            {"type": "wings", "x": 780, "y": 340},
            {"type": "carrot", "x": 880, "y": 340},
            # JETPACK POWERUP
            {"type": "jetpack", "x": 1060, "y": 260},
            # EXTRA LIFE BUNNY
            {"type": "extra_life", "x": 1420, "y": floor_y - 45},
            # Gold Coins in arc
            {"type": "coin", "tier": "gold", "x": 1760, "y": 260},
            {"type": "coin", "tier": "gold", "x": 1820, "y": 200},
            {"type": "coin", "tier": "gold", "x": 1880, "y": 240},
            # GOLD CARROT on secret high ledge!
            {"type": "gold_carrot", "x": 2580, "y": 80},
            {"type": "coin", "tier": "gold", "x": 2860, "y": floor_y - 40},
            {"type": "carrot", "x": 2960, "y": floor_y - 40},
            {"type": "coin", "tier": "gold", "x": 3100, "y": floor_y - 40}
        ]

        return {
            "level": 2,
            "title": "Level 2: Desert Dunes",
            "subtitle": "Kaktus Gurun, Bola Duri, & Balapan Badai Pasir",
            "theme": "sand",
            "bg_color": (255, 228, 175),
            "stage_width": stage_width,
            "stage_height": stage_height,
            "start_pos": (120, floor_y - 95),
            "platforms": platforms,
            "enemies": enemies,
            "items": items,
            "portal": {"x": 3300, "y": floor_y - 65, "type": "orange"}
        }

    # ------------------ LEVEL 3: SNOW & SKY PEAK ------------------
    def _build_level_3_snow(self) -> dict:
        stage_width = 3800
        stage_height = 720
        floor_y = 620

        platforms = [
            # Ice ledge with icicles underneath
            {"x": 60, "y": floor_y, "theme": "snow", "small": False, "decor": "spike_bottom"},
            {"x": 260, "y": floor_y, "theme": "snow", "small": False},
            # Broken crumbling platforms
            {"x": 520, "y": 510, "type": "broken", "theme": "snow", "small": True},
            {"x": 720, "y": 400, "type": "broken", "theme": "snow", "small": False},
            {"x": 980, "y": 300, "theme": "snow", "small": True},
            # Middle ice ledge
            {"x": 1200, "y": 420, "theme": "snow", "small": False, "decor": "spikes_bottom"},
            {"x": 1460, "y": 500, "type": "moving", "theme": "snow", "small": True, "axis": "horizontal", "dist": 110.0, "speed": 2.4},
            {"x": 1740, "y": 420, "theme": "snow", "small": False},
            # JETPACK SUPER LAUNCH ZONE!
            {"x": 2000, "y": 340, "theme": "snow", "small": False},
            # High cloud broken steps
            {"x": 2360, "y": 260, "type": "broken", "theme": "snow", "small": True},
            {"x": 2680, "y": 200, "type": "broken", "theme": "snow", "small": True},
            {"x": 3000, "y": 280, "theme": "snow", "small": False},
            # Summit Runway
            {"x": 3280, "y": floor_y, "theme": "snow", "small": False, "decor": "spike_bottom"},
            {"x": 3500, "y": floor_y, "theme": "snow", "small": False},
            {"x": 3700, "y": floor_y, "theme": "snow", "small": False}
        ]

        enemies = [
            # Storm clouds shooting lightning bolts!
            {"type": "cloud", "x": 800, "y": 140, "patrol_width": 140.0},
            {"type": "cloud", "x": 1800, "y": 150, "patrol_width": 150.0},
            {"type": "cloud", "x": 3100, "y": 140, "patrol_width": 160.0},
            # Winged flyers
            {"type": "flyer", "x": 1050, "y": 240, "axis": "horizontal", "dist": 100.0, "speed": 2.0},
            {"type": "flyer", "x": 2520, "y": 280, "axis": "vertical", "dist": 75.0, "speed": 2.2},
            # Helicopter flyer
            {"type": "fly_man", "x": 1340, "y": 360, "dist": 60.0},
            # Bouncing springMan on snow ledge
            {"type": "spring_man", "x": 1780, "y": 420 - 65, "jump_height": 95.0},
            # Rolling spike ball
            {"type": "spike_ball", "x": 3320, "y": floor_y - 35, "left": 3280, "right": 3580, "speed": 2.4},
            # Walker enemy on peak
            {"type": "walker", "x": 3440, "y": floor_y - 70, "left": 3400, "right": 3720, "speed": 2.4}
        ]

        items = [
            {"type": "coin", "tier": "silver", "x": 300, "y": floor_y - 40},
            # BUBBLE SHIELD (Protects from lightning strikes!)
            {"type": "bubble", "x": 760, "y": 340},
            # WINGS POWERUP
            {"type": "wings", "x": 1000, "y": 240},
            {"type": "carrot", "x": 1260, "y": 360},
            # EXTRA LIFE BUNNY
            {"type": "extra_life", "x": 1760, "y": 360},
            # JETPACK POWERUP FOR HIGH SKY CLOUD GAP!
            {"type": "jetpack", "x": 2040, "y": 270},
            # Trail of Gold Coins across sky
            {"type": "coin", "tier": "gold", "x": 2200, "y": 200},
            {"type": "coin", "tier": "gold", "x": 2360, "y": 170},
            {"type": "coin", "tier": "gold", "x": 2520, "y": 150},
            {"type": "coin", "tier": "gold", "x": 2680, "y": 140},
            {"type": "coin", "tier": "gold", "x": 2840, "y": 160},
            # GOLD CARROT!
            {"type": "gold_carrot", "x": 3020, "y": 220},
            {"type": "carrot", "x": 3520, "y": floor_y - 40},
            {"type": "coin", "tier": "gold", "x": 3620, "y": floor_y - 40}
        ]

        return {
            "level": 3,
            "title": "Level 3: Snow & Sky Peak",
            "subtitle": "Puncak Salju, Badai Petir, & Supersonic Jetpack",
            "theme": "snow",
            "bg_color": (198, 228, 248),
            "stage_width": stage_width,
            "stage_height": stage_height,
            "start_pos": (120, floor_y - 95),
            "platforms": platforms,
            "enemies": enemies,
            "items": items,
            "portal": {"x": 3720, "y": floor_y - 65, "type": "yellow"}
        }

    # ------------------ RANDOMIZATION ------------------
    # Jenis item yang menempati "slot" power-up. Slot dikocok antar-posisi; jumlah tiap jenis tetap.
    # Gold carrot sengaja tidak ikut (posisinya bagian dari rute rahasia).
    POWERUP_SLOT_TYPES = ("wings", "jetpack", "bubble", "extra_life", "carrot")
    # Jumlah musuh bonus (min, maks) per level yang ditambahkan di atas musuh buatan tangan
    BONUS_ENEMY_RANGE = {1: (2, 3), 2: (2, 4), 3: (3, 5)}

    def _randomize_items(self, items: list, rng: random.Random) -> list:
        """Mengocok jenis item di slot power-up dan menggeser posisi koin sedikit.
        Bekerja pada salinan, sehingga data level asli tidak berubah."""
        result = [dict(it) for it in items]

        slots = [it for it in result if it["type"] in self.POWERUP_SLOT_TYPES]
        types = [it["type"] for it in slots]
        rng.shuffle(types)
        for slot, new_type in zip(slots, types):
            slot["type"] = new_type

        for it in result:
            if it["type"] == "coin":
                it["x"] += rng.uniform(-12, 12)
                it["y"] += rng.uniform(-12, 12)
        return result

    def _add_bonus_enemies(self, platforms_group, enemies_group, items_group, data: dict, rng: random.Random):
        """Menambah beberapa patroli (spikeMan / bola duri) di platform datar yang aman.
        Tidak dipasang di area awal, dekat portal, di platform yang sudah dihuni musuh darat,
        atau di platform tempat pegas berada (pemain harus bisa menaikinya dengan tenang)."""
        lo, hi = self.BONUS_ENEMY_RANGE.get(data["level"], (0, 0))
        portal_x = data["portal"]["x"]

        ground_enemies = [e for e in enemies_group if isinstance(e, (WalkerEnemy, SpikeBallEnemy, SpringEnemy))]
        springs = [i for i in items_group if isinstance(i, SpringItem)]

        def occupied(plat) -> bool:
            for e in ground_enemies:
                tol = 130 if isinstance(e, SpringEnemy) else 30
                if (plat.rect.left - 40 < e.rect.centerx < plat.rect.right + 40
                        and abs(e.rect.bottom - plat.rect.top) < tol):
                    return True
            for s in springs:
                # platform tempat pegas berdiri
                if plat.rect.left - 20 < s.rect.centerx < plat.rect.right + 20 and abs(s.rect.bottom - plat.rect.top) < 12:
                    return True
                # platform tinggi tempat pemain mendarat setelah dilontarkan pegas
                ahead = plat.rect.left - s.rect.right
                if -50 < ahead < 520 and plat.rect.top < s.rect.bottom - 150:
                    return True
            return False

        candidates = [
            p for p in platforms_group
            if type(p) is Platform and not p.small and p.rect.width >= 150
            and p.rect.left >= 450 and p.rect.right <= portal_x - 300
            and not occupied(p)
        ]
        rng.shuffle(candidates)

        for plat in candidates[:rng.randint(lo, hi)]:
            if rng.random() < 0.5:
                enemy = WalkerEnemy(0, 0, left_bound=0, right_bound=0, speed=rng.uniform(1.8, 2.4))
            else:
                enemy = SpikeBallEnemy(0, 0, left_bound=0, right_bound=0, speed=rng.uniform(2.0, 2.4))
            left = plat.rect.left + 8
            right = plat.rect.right - enemy.rect.width - 8
            if right - left < 40:
                continue
            enemy.left_bound, enemy.right_bound = left, right
            enemy.pos.x, enemy.pos.y = left, plat.rect.top - enemy.rect.height
            enemy.randomize(rng)
            enemies_group.add(enemy)

    # ------------------ LOAD & INSTANTIATE ------------------
    def load_level(self, level_idx: int, seed: int = None) -> dict:
        """Membangun level. Layout platform tetap; musuh, item, dan fase gerak diacak tiap pemanggilan.
        Beri `seed` yang sama untuk mendapat hasil acak yang sama (berguna saat debugging)."""
        data = self.levels[level_idx]
        theme = data["theme"]
        if seed is None:
            seed = random.randrange(1 << 30)
        rng = random.Random(seed)

        platforms_group = pygame.sprite.Group()
        enemies_group = pygame.sprite.Group()
        items_group = pygame.sprite.Group()
        hazards_group = pygame.sprite.Group()

        # Build Platforms
        for p in data["platforms"]:
            ptype = p.get("type", "normal")
            small = p.get("small", False)
            decor = p.get("decor", None)
            x, y = p["x"], p["y"]

            if ptype == "spring":
                plat = SpringPlatform(x, y, theme=theme, small=small)
            elif ptype == "broken":
                plat = BrokenPlatform(x, y, theme=theme, small=small)
            elif ptype == "moving":
                axis = p.get("axis", "horizontal")
                dist = p.get("dist", 150.0)
                speed = p.get("speed", 2.0)
                plat = MovingPlatform(x, y, theme=theme, small=small, axis=axis, distance=dist, speed=speed)
            else:
                plat = Platform(x, y, theme=theme, small=small, decor=decor)
            platforms_group.add(plat)

        # Build Enemies
        for e in data.get("enemies", []):
            etype = e["type"]
            x, y = e["x"], e["y"]
            enemy = None
            if etype == "walker":
                enemy = WalkerEnemy(x, y, left_bound=e["left"], right_bound=e["right"], speed=e.get("speed", 1.8))
            elif etype == "flyer":
                enemy = FlyerEnemy(x, y, axis=e.get("axis", "horizontal"), distance=e.get("dist", 150.0), speed=e.get("speed", 1.8))
            elif etype == "fly_man":
                enemy = HelicopterFlyer(x, y, distance_y=e.get("dist", 70.0))
            elif etype == "spring_man":
                enemy = SpringEnemy(x, y, jump_height=e.get("jump_height", 110.0))
            elif etype == "spike_ball":
                enemy = SpikeBallEnemy(x, y, left_bound=e["left"], right_bound=e["right"], speed=e.get("speed", 2.2))
            elif etype == "cloud":
                enemy = CloudHazard(x, y, patrol_width=e.get("patrol_width", 160.0))
            elif etype == "sun":
                hazards_group.add(SunHazard(x, y))

            if enemy is not None:
                enemy.randomize(rng)  # polimorfis: tiap jenis musuh mengacak parameternya sendiri
                enemies_group.add(enemy)

        # Build Items (slot power-up dikocok, posisi koin digeser sedikit)
        for it in self._randomize_items(data.get("items", []), rng):
            itype = it["type"]
            x, y = it["x"], it["y"]
            if itype == "coin":
                tier = it.get("tier", "gold")
                items_group.add(Coin(x, y, tier=tier))
            elif itype == "carrot":
                items_group.add(Carrot(x, y))
            elif itype == "gold_carrot":
                items_group.add(GoldCarrot(x, y))
            elif itype == "wings":
                items_group.add(WingsItem(x, y))
            elif itype == "jetpack":
                items_group.add(JetpackItem(x, y))
            elif itype == "bubble":
                items_group.add(BubbleItem(x, y))
            elif itype == "extra_life":
                items_group.add(ExtraLifeItem(x, y))
            elif itype == "spring":
                items_group.add(SpringItem(x, y))

        # Musuh bonus dipasang setelah item, agar tidak menimpa platform tempat pegas berada
        self._add_bonus_enemies(platforms_group, enemies_group, items_group, data, rng)

        # Goal Portal
        pdata = data["portal"]
        portal_item = Portal(pdata["x"], pdata["y"], portal_type=pdata.get("type", "yellow"))
        items_group.add(portal_item)

        return {
            "level_number": data["level"],
            "seed": seed,
            "title": data["title"],
            "subtitle": data["subtitle"],
            "theme": theme,
            "bg_color": data["bg_color"],
            "stage_width": data["stage_width"],
            "stage_height": data["stage_height"],
            "start_pos": data["start_pos"],
            "platforms": platforms_group,
            "enemies": enemies_group,
            "hazards": hazards_group,
            "items": items_group,
            "portal": portal_item
        }
