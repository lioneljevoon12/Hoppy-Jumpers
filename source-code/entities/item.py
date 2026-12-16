"""
Item module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Implements 100% of Kenney Item assets:
- Coin (Gold, Silver, Bronze animated spinning coins)
- Carrot (Heals 1 life)
- GoldCarrot (Max heal, +1000 score, 6s golden super-invincibility)
- WingsItem (powerup_wings - grants mid-air double jump & fluttering wings)
- JetpackItem (powerup_jetpack / jetpack_item - grants rocket flight)
- BubbleItem (powerup_bubble - grants 1-hit shield)
- SpringItem (placed trampoline)
- Portal (portal_yellow / portal_orange with swirling portal particles)
"""

import pygame
import math
from .game_object import GameObject
from settings import (
    COIN_GOLD_SCORE, COIN_SILVER_SCORE, COIN_BRONZE_SCORE,
    CARROT_SCORE, CARROT_GOLD_SCORE, SoundManager
)

class Item(GameObject):
    """Kelas Induk Item dengan animasi melayang (bobbing)."""
    def __init__(self, x: float, y: float, image: pygame.Surface = None):
        super().__init__(x, y, image)
        self.sound = SoundManager.get_instance()
        self.base_y = y
        self.float_timer = 0.0
        self.collected = False

    def update(self, dt: float = 1.0):
        if self.collected:
            return
        self.float_timer += 0.06 * dt
        self.pos.y = self.base_y + math.sin(self.float_timer) * 6.0
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def apply(self, player, game=None, particle_system=None) -> bool:
        if self.collected:
            return False
        self.collected = True
        return True


class Coin(Item):
    """
    Koin berputar animasi dengan 3 tingkatan: Emas (Gold), Perak (Silver), dan Perunggu (Bronze).
    """
    def __init__(self, x: float, y: float, tier: str = "gold"):
        self.tier = tier
        self.scale = 0.42
        prefix = tier
        self.frames = [
            GameObject.load_image(f"Items/{prefix}_{i}.png", scale=self.scale)
            for i in range(1, 5)
        ]
        super().__init__(x, y, self.frames[0])
        self.anim_tick = 0
        self.frame_idx = 0

        if tier == "gold":
            self.score_val = COIN_GOLD_SCORE
        elif tier == "silver":
            self.score_val = COIN_SILVER_SCORE
        else:
            self.score_val = COIN_BRONZE_SCORE

    def update(self, dt: float = 1.0):
        super().update(dt)
        if self.collected:
            return
        self.anim_tick += 1
        if self.anim_tick % 8 == 0:
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)
            self.image = self.frames[self.frame_idx]

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.add_coin(self.score_val)
            if particle_system:
                particle_system.emit_coin_collect(self.rect.centerx, self.rect.centery, self.tier)
            return True
        return False


class Carrot(Item):
    """Wortel penyembuh yang memulihkan 1 nyawa dan memberi skor."""
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/carrot.png", scale=0.48)
        super().__init__(x, y, img)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.add_carrot(CARROT_SCORE)
            if particle_system:
                particle_system.emit_carrot_eat(self.rect.centerx, self.rect.centery, is_gold=False)
            return True
        return False


class GoldCarrot(Item):
    """
    Wortel Emas Istimewa (carrot_gold.png)!
    Memulihkan seluruh nyawa secara penuh, memberikan 1000 skor,
    dan mengaktifkan mode kebal super (super invincibility) selama 6 detik.
    """
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/carrot_gold.png", scale=0.52)
        super().__init__(x, y, img)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.heal(5)
            player.add_score(CARROT_GOLD_SCORE)
            player.activate_golden_carrot(6.0)
            if particle_system:
                particle_system.emit_carrot_eat(self.rect.centerx, self.rect.centery, is_gold=True)
            return True
        return False


class WingsItem(Item):
    """Item sayap (powerup_wings.png) yang mengaktifkan double-jump dan melayang."""
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/powerup_wings.png", scale=0.55)
        super().__init__(x, y, img)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.activate_wings(8.0)
            if particle_system:
                particle_system.emit_wings_flutter(self.rect.centerx, self.rect.centery)
            return True
        return False


class JetpackItem(Item):
    """Item roket pendorong (powerup_jetpack.png / jetpack_item.png)."""
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/powerup_jetpack.png", scale=0.55)
        super().__init__(x, y, img)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.activate_jetpack(5.0)
            player.add_score(300)
            return True
        return False


class BubbleItem(Item):
    """Item perisai gelembung (powerup_bubble.png)."""
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/powerup_bubble.png", scale=0.55)
        super().__init__(x, y, img)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.activate_bubble()
            player.add_score(200)
            return True
        return False


class ExtraLifeItem(Item):
    """Item nyawa ekstra (powerup_bunny.png) yang memberikan +1 nyawa dan 500 poin."""
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/powerup_bunny.png", scale=0.55)
        super().__init__(x, y, img)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            player.heal(1)
            player.add_score(500)
            if particle_system:
                particle_system.emit_wings_flutter(self.rect.centerx, self.rect.centery)
            return True
        return False


class SpringItem(Item):
    """Item pegas bebas di lantai yang melontarkan pemain ke atas saat disentuh."""
    def __init__(self, x: float, y: float):
        img = GameObject.load_image("Items/spring.png", scale=0.42)
        super().__init__(x, y, img)
        self.base_image = img
        self.spring_in = GameObject.load_image("Items/spring_in.png", scale=0.42)
        self.spring_out = GameObject.load_image("Items/spring_out.png", scale=0.42)
        self.state = "idle"
        self.state_timer = 0.0
        self.cooldown = 0.0

    def _set_image(self, image: pygame.Surface):
        """Ganti gambar sambil mengunci bagian bawah pegas di lantai (tinggi tiap gambar berbeda)."""
        bottom_center = self.rect.midbottom
        self.image = image
        self.rect = image.get_rect(midbottom=bottom_center)

    def update(self, dt: float = 1.0):
        step = dt / 60.0
        if self.cooldown > 0:
            self.cooldown -= step
        if self.state == "compressed":
            self.state_timer -= step
            if self.state_timer <= 0:
                self.state = "extended"
                self.state_timer = 0.4
                self._set_image(self.spring_out)
        elif self.state == "extended":
            self.state_timer -= step
            if self.state_timer <= 0:
                self.state = "idle"
                self._set_image(self.base_image)

    def apply(self, player, game=None, particle_system=None) -> bool:
        # Jeda singkat agar satu sentuhan tidak meluncurkan pemain (dan membunyikan efek) berkali-kali
        if self.cooldown > 0:
            return False
        player.launch_from_spring(particle_system)
        self.cooldown = 0.5
        self.state = "compressed"
        self.state_timer = 0.1
        self._set_image(self.spring_in)
        return True


class Portal(Item):
    """
    Portal akhir stage (portal_yellow.png / portal_orange.png)
    yang dikelilingi partikel pusaran portal!
    """
    def __init__(self, x: float, y: float, portal_type: str = "yellow"):
        img_name = f"Items/portal_{portal_type}.png"
        img = GameObject.load_image(img_name, scale=0.55)
        super().__init__(x, y, img)
        self.base_image = img
        self.portal_type = portal_type
        self.pulse = 0.0

    def update(self, dt: float = 1.0, particle_system=None):
        if self.collected:
            return
        self.pulse += 0.05 * dt
        scale_mod = 1.0 + 0.06 * math.sin(self.pulse)
        w = int(self.base_image.get_width() * scale_mod)
        h = int(self.base_image.get_height() * scale_mod)
        self.image = pygame.transform.smoothscale(self.base_image, (w, h))
        self.rect = self.image.get_rect(center=(self.pos.x + self.base_image.get_width() // 2,
                                                self.base_y + self.base_image.get_height() // 2))

        if particle_system and random.random() < 0.4:
            particle_system.emit_portal_swirl(self.rect.centerx, self.rect.centery)

    def apply(self, player, game=None, particle_system=None) -> bool:
        if super().apply(player, game, particle_system):
            self.sound.play("portal")
            if game:
                game.trigger_level_clear()
            return True
        return False
