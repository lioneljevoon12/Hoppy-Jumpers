"""
Enemy module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Implements 100% of Kenney Enemy assets:
- WalkerEnemy (spikeMan - red spike walker)
- FlyerEnemy (wingMan - animated winged flyer)
- HelicopterFlyer (flyMan - yellow propeller flyer)
- SpringEnemy (springMan - bouncy spring creature)
- SpikeBallEnemy (spikeBall - rolling spiked iron ball)
- CloudHazard (cloud - lightning strike hazard)
- SunHazard (sun - animated celestial hazard/decor)
- Hazard (cactus & ground spikes)
"""

import pygame
import math
import random
from .game_object import GameObject
from settings import ENEMY_STOMP_SCORE, SoundManager

class Enemy(GameObject):
    """
    Kelas Induk Enemy dengan dukungan perilaku polimorfis, deteksi injakan (stomp),
    dan interaksi damage terhadap pemain.
    """
    def __init__(self, x: float, y: float, image: pygame.Surface = None):
        super().__init__(x, y, image)
        self.sound = SoundManager.get_instance()
        self.damage: int = 1
        self.alive: bool = True
        self.can_be_stomped: bool = True
        self.score_value: int = ENEMY_STOMP_SCORE
        self.death_timer: float = 0.0

        # Pengali kecepatan "suasana hati": berubah pelan-pelan secara acak
        # sehingga pola patroli tidak bisa dihafal pemain.
        self.speed_mult: float = 1.0
        self._target_mult: float = 1.0
        self._mood_timer: float = random.uniform(1.0, 3.0)

    def randomize(self, rng: random.Random) -> None:
        """Mengacak parameter awal musuh (fase, kecepatan, jarak). Dioverride tiap subclass."""
        pass

    def collides_with(self, rect: pygame.Rect) -> bool:
        """Apakah musuh (termasuk serangan jarak jauhnya) mengenai rect ini."""
        return self.rect.colliderect(rect)

    def update_speed_mood(self, dt: float, low: float = 0.7, high: float = 1.5) -> None:
        """Pilih target pengali kecepatan baru tiap 1.5-4 detik lalu mendekatinya secara halus."""
        self._mood_timer -= dt / 60.0
        if self._mood_timer <= 0:
            self._mood_timer = random.uniform(1.5, 4.0)
            self._target_mult = random.uniform(low, high)
        self.speed_mult += (self._target_mult - self.speed_mult) * 0.05 * dt

    def on_stomp(self, player, particle_system=None) -> bool:
        if not self.alive or not self.can_be_stomped:
            return False

        self.alive = False
        self.death_timer = 0.25
        player.add_score(self.score_value)
        player.vel.y = -13.0  # bounce off enemy
        self.sound.play("stomp")
        if particle_system:
            particle_system.emit_enemy_stomp(self.rect.centerx, self.rect.centery)
        return True

    def on_touch(self, player, particle_system=None) -> bool:
        if not self.alive:
            return False
        # If player has golden carrot, destroy enemy on touch!
        if player.golden_invincible:
            self.alive = False
            self.death_timer = 0.25
            player.add_score(self.score_value)
            if particle_system:
                particle_system.emit_enemy_stomp(self.rect.centerx, self.rect.centery)
            return True
        return player.take_damage(self.damage, particle_system)


class WalkerEnemy(Enemy):
    """
    Musuh pejalan kaki bertanduk duri (spikeMan).
    Berpatroli bolak-balik di sepanjang platform. Kepala berduri sehingga tidak bisa diinjak!
    """
    def __init__(self, x: float, y: float, left_bound: float, right_bound: float, speed: float = 1.8):
        self.scale = 0.45
        self.frames = [
            GameObject.load_image("Enemies/spikeMan_walk1.png", scale=self.scale),
            GameObject.load_image("Enemies/spikeMan_walk2.png", scale=self.scale)
        ]
        super().__init__(x, y, self.frames[0])
        self.can_be_stomped = False  # has sharp spike on head
        self.left_bound = left_bound
        self.right_bound = right_bound
        self.speed = speed
        self.vel.x = speed
        self.facing_right = True
        self.direction = 1
        self.anim_tick = 0
        self.frame_idx = 0

    def randomize(self, rng: random.Random) -> None:
        """Mulai dari titik dan arah acak di dalam jalur patroli, dengan kecepatan dasar bervariasi."""
        self.speed *= rng.uniform(0.85, 1.3)
        self.pos.x = rng.uniform(self.left_bound, self.right_bound)
        self.direction = rng.choice([-1, 1])
        self.facing_right = self.direction > 0
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def update(self, dt: float = 1.0):
        if not self.alive:
            return

        self.update_speed_mood(dt)
        self.vel.x = self.direction * self.speed * self.speed_mult
        self.pos.x += self.vel.x * dt
        if self.pos.x <= self.left_bound:
            self.pos.x = self.left_bound
            self.direction = 1
            self.facing_right = True
        elif self.pos.x >= self.right_bound:
            self.pos.x = self.right_bound
            self.direction = -1
            self.facing_right = False

        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        self.anim_tick += 1
        if self.anim_tick % 10 == 0:
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)

        cur = self.frames[self.frame_idx]
        if not self.facing_right:
            cur = pygame.transform.flip(cur, True, False)
        self.image = cur


class FlyerEnemy(Enemy):
    """
    Musuh terbang bersayap (wingMan) dari Kenney Jumper.
    Mengepakkan sayap 5-frame animasi dan melayang di udara. Bisa di-stomp dari atas!
    """
    def __init__(self, x: float, y: float, axis: str = "horizontal", distance: float = 150.0, speed: float = 1.8):
        self.scale = 0.42
        self.frames = [
            GameObject.load_image(f"Enemies/wingMan{i}.png", scale=self.scale)
            for i in range(1, 6)
        ]
        super().__init__(x, y, self.frames[0])
        self.can_be_stomped = True
        self.axis = axis
        self.distance = distance
        self.speed = speed
        self.start_pos = pygame.math.Vector2(x, y)
        self.timer = 0.0
        self.anim_tick = 0
        self.frame_idx = 0

    def randomize(self, rng: random.Random) -> None:
        """Acak fase ayunan, kecepatan, jarak, dan titik pusat terbang."""
        self.speed *= rng.uniform(0.85, 1.25)
        self.distance *= rng.uniform(0.85, 1.2)
        self.timer = rng.uniform(0.0, math.tau)
        self.start_pos.x = max(0.0, self.start_pos.x + rng.uniform(-40, 40))
        self.start_pos.y = max(100.0, min(500.0, self.start_pos.y + rng.uniform(-30, 30)))
        self.pos = pygame.math.Vector2(self.start_pos)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def update(self, dt: float = 1.0):
        if not self.alive:
            self.death_timer -= dt / 60.0
            self.pos.y += 5.0 * dt
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))
            return

        self.timer += 0.035 * dt * (self.speed / 1.8)
        offset = math.sin(self.timer) * self.distance

        facing_right = True
        if self.axis == "horizontal":
            self.pos.x = self.start_pos.x + offset
            facing_right = math.cos(self.timer) >= 0
        else:
            self.pos.y = self.start_pos.y + offset

        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        self.anim_tick += 1
        if self.anim_tick % 5 == 0:
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)

        cur = self.frames[self.frame_idx]
        if not facing_right:
            cur = pygame.transform.flip(cur, True, False)
        self.image = cur


class HelicopterFlyer(Enemy):
    """
    Musuh helikopter kuning berbaling-baling (flyMan) persis seperti di gambar Kenney preview!
    Baling-baling berputar saat melayang. Bisa diinjak dari atas.
    """
    def __init__(self, x: float, y: float, distance_y: float = 80.0):
        self.scale = 0.45
        self.frames = [
            GameObject.load_image("Enemies/flyMan_fly.png", scale=self.scale),
            GameObject.load_image("Enemies/flyMan_still_fly.png", scale=self.scale)
        ]
        super().__init__(x, y, self.frames[0])
        self.can_be_stomped = True
        self.start_y = y
        self.distance_y = distance_y
        self.timer = random.uniform(0, math.pi)
        self.rate = 0.04
        self.anim_tick = 0
        self.frame_idx = 0

    def randomize(self, rng: random.Random) -> None:
        """Acak amplitudo, kecepatan naik-turun, fase, dan posisi melayang."""
        self.distance_y *= rng.uniform(0.85, 1.2)
        self.rate *= rng.uniform(0.85, 1.25)
        self.timer = rng.uniform(0.0, math.tau)
        self.start_y = max(100.0, min(500.0, self.start_y + rng.uniform(-25, 25)))
        self.pos.x = max(0.0, self.pos.x + rng.uniform(-40, 40))

    def update(self, dt: float = 1.0):
        if not self.alive:
            self.death_timer -= dt / 60.0
            self.pos.y += 5.0 * dt
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))
            return

        self.timer += self.rate * dt
        self.pos.y = self.start_y + math.sin(self.timer) * self.distance_y
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        self.anim_tick += 1
        if self.anim_tick % 6 == 0:
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)
            self.image = self.frames[self.frame_idx]


class SpringEnemy(Enemy):
    """
    Musuh berpegas (springMan) dengan bagian bawah pegas memantul naik-turun secara ritmis,
    seperti terlihat pada gambar Kenney preview!
    """
    def __init__(self, x: float, y: float, jump_height: float = 120.0):
        self.scale = 0.45
        self.spr_stand = GameObject.load_image("Enemies/springMan_stand.png", scale=self.scale)
        self.spr_hurt = GameObject.load_image("Enemies/springMan_hurt.png", scale=self.scale)
        super().__init__(x, y, self.spr_stand)
        self.can_be_stomped = True
        self.base_y = y
        self.jump_height = jump_height
        self.timer = 0.0
        self.rate = 0.045

    def randomize(self, rng: random.Random) -> None:
        """Acak tinggi pantulan, tempo pantulan, dan fase awal."""
        self.jump_height *= rng.uniform(0.85, 1.2)
        self.rate *= rng.uniform(0.85, 1.25)
        self.timer = rng.uniform(0.0, math.pi)

    def update(self, dt: float = 1.0):
        if not self.alive:
            self.image = self.spr_hurt
            self.death_timer -= dt / 60.0
            self.pos.y += 4.0 * dt
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))
            return

        self.timer += self.rate * dt
        bounce = abs(math.sin(self.timer)) * self.jump_height
        self.pos.y = self.base_y - bounce
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))


class SpikeBallEnemy(Enemy):
    """
    Bola besi berduri (spikeBall1 / spikeBall_2) yang menggelinding di sepanjang platform/lantai.
    """
    def __init__(self, x: float, y: float, left_bound: float, right_bound: float, speed: float = 2.2):
        self.scale = 0.48
        self.frames = [
            GameObject.load_image("Enemies/spikeBall1.png", scale=self.scale),
            GameObject.load_image("Enemies/spikeBall_2.png", scale=self.scale)
        ]
        super().__init__(x, y, self.frames[0])
        self.can_be_stomped = False  # Spiked ball
        self.left_bound = left_bound
        self.right_bound = right_bound
        self.speed = speed
        self.vel.x = speed
        self.direction = 1
        self.anim_tick = 0
        self.frame_idx = 0

    def randomize(self, rng: random.Random) -> None:
        """Mulai dari titik dan arah acak di dalam jalur gelinding, dengan kecepatan dasar bervariasi."""
        self.speed *= rng.uniform(0.85, 1.3)
        self.pos.x = rng.uniform(self.left_bound, self.right_bound)
        self.direction = rng.choice([-1, 1])
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def update(self, dt: float = 1.0):
        if not self.alive:
            return

        self.update_speed_mood(dt)
        self.vel.x = self.direction * self.speed * self.speed_mult
        self.pos.x += self.vel.x * dt
        if self.pos.x <= self.left_bound:
            self.pos.x = self.left_bound
            self.direction = 1
        elif self.pos.x >= self.right_bound:
            self.pos.x = self.right_bound
            self.direction = -1

        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        self.anim_tick += 1
        if self.anim_tick % 8 == 0:
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)
            self.image = self.frames[self.frame_idx]


class CloudHazard(Enemy):
    """
    Awan petir (cloud.png) yang melayang di langit dan secara periodik menembakkan
    sambaran petir kuning/biru (lighting_yellow.png / lighting_blue.png) ke arah bawah!
    """
    def __init__(self, x: float, y: float, patrol_width: float = 180.0):
        cloud_img = GameObject.load_image("Enemies/cloud.png", scale=0.52)
        super().__init__(x, y, cloud_img)
        self.can_be_stomped = False
        self.start_x = x
        self.patrol_width = patrol_width
        self.timer = 0.0
        self.lightning_active = False
        self.lightning_timer = 0.0
        self.strike_cooldown = 2.2

        # Peringatan singkat (area petir berkedip) sebelum menyambar, supaya acak tapi tetap adil
        self.lightning_warning = False
        self.warning_timer = 0.0

        self.lightning_y = GameObject.load_image("Particles/lighting_yellow.png", scale=0.55)
        self.lightning_b = GameObject.load_image("Particles/lighting_blue.png", scale=0.55)
        self.cur_lightning = self.lightning_y

    def randomize(self, rng: random.Random) -> None:
        """Acak fase patroli, lebar patroli, titik pusat, dan waktu sambaran pertama."""
        self.patrol_width *= rng.uniform(0.85, 1.2)
        self.timer = rng.uniform(0.0, math.tau)
        self.start_x = max(self.patrol_width, self.start_x + rng.uniform(-60, 60))
        self.strike_cooldown = rng.uniform(1.0, 3.5)

    def update(self, dt: float = 1.0, particle_system=None):
        self.timer += 0.02 * dt
        self.pos.x = self.start_x + math.sin(self.timer) * self.patrol_width
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

        self.strike_cooldown -= dt / 60.0
        if self.strike_cooldown <= 0 and not self.lightning_active and not self.lightning_warning:
            # Tahap 1: peringatan 0.6 detik, warna petir sudah ditentukan
            self.lightning_warning = True
            self.warning_timer = 0.6
            self.cur_lightning = random.choice([self.lightning_y, self.lightning_b])

        if self.lightning_warning:
            self.warning_timer -= dt / 60.0
            if self.warning_timer <= 0:
                # Tahap 2: sambaran sungguhan, lalu jeda acak yang lebar sampai sambaran berikutnya
                self.lightning_warning = False
                self.lightning_active = True
                self.lightning_timer = random.uniform(0.5, 0.9)
                self.strike_cooldown = random.uniform(2.0, 4.5)
                if particle_system:
                    particle_system.emit_lightning_impact(self.rect.centerx, self.rect.bottom + self.cur_lightning.get_height())

        if self.lightning_active:
            self.lightning_timer -= dt / 60.0
            if self.lightning_timer <= 0:
                self.lightning_active = False

    def _strike_rect(self) -> pygame.Rect:
        lw = self.cur_lightning.get_width()
        lh = self.cur_lightning.get_height()
        return pygame.Rect(self.rect.centerx - lw // 2, self.rect.bottom - 4, lw, lh)

    def get_lightning_rect(self) -> pygame.Rect:
        if not self.lightning_active:
            return pygame.Rect(0, 0, 0, 0)
        return self._strike_rect()

    def collides_with(self, rect: pygame.Rect) -> bool:
        """Awan bisa melukai lewat badannya maupun lewat sambaran petir di bawahnya."""
        if self.rect.colliderect(rect):
            return True
        return self.lightning_active and self.get_lightning_rect().colliderect(rect)

    def on_touch(self, player, particle_system=None) -> bool:
        if self.collides_with(player.rect):
            return player.take_damage(self.damage, particle_system)
        return False

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        super().draw(surface, camera_x, camera_y)
        if self.lightning_warning and int(self.warning_timer * 20) % 2 == 0:
            zone = self._strike_rect()
            warn = pygame.Surface(zone.size, pygame.SRCALPHA)
            warn.fill((255, 230, 80, 70))
            surface.blit(warn, (zone.x - round(camera_x), zone.y - round(camera_y)))
        if self.lightning_active:
            lx = round(self.rect.centerx - self.cur_lightning.get_width() // 2 - camera_x)
            ly = round(self.rect.bottom - 4 - camera_y)
            surface.blit(self.cur_lightning, (lx, ly))


class SunHazard(GameObject):
    """Matahari tersenyum animasi (sun1.png & sun2.png) di langit."""
    def __init__(self, x: float, y: float):
        self.scale = 0.55
        self.frames = [
            GameObject.load_image("Enemies/sun1.png", scale=self.scale),
            GameObject.load_image("Enemies/sun2.png", scale=self.scale)
        ]
        super().__init__(x, y, self.frames[0])
        self.anim_tick = 0
        self.frame_idx = 0

    def update(self, dt: float = 1.0):
        self.anim_tick += 1
        if self.anim_tick % 20 == 0:
            self.frame_idx = (self.frame_idx + 1) % len(self.frames)
            self.image = self.frames[self.frame_idx]


class Hazard(GameObject):
    """Rintangan statis duri (spike_top, spikes_top) atau kaktus (cactus)."""
    def __init__(self, x: float, y: float, hazard_type: str = "spikes"):
        self.scale = 0.45
        if hazard_type == "cactus":
            img = GameObject.load_image("Environment/cactus.png", scale=self.scale)
        elif hazard_type == "spike_single":
            img = GameObject.load_image("Environment/spike_top.png", scale=self.scale)
        else:
            img = GameObject.load_image("Environment/spikes_top.png", scale=self.scale)

        super().__init__(x, y, img)
        self.damage = 1

    def on_touch(self, player, particle_system=None) -> bool:
        return player.take_damage(self.damage, particle_system)
