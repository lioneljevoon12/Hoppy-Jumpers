"""
Particle System module for Hoppy Jumpers.
Integrates 100% of all PNG particle assets from assets/PNG/Particles:
- flame.png, smoke.png
- lighting_yellow.png, lighting_blue.png
- particle_beige.png, particle_brown.png, particle_darkBrown.png
- particle_green.png, particle_blue.png, particle_pink.png
- particle_grey.png, particle_darkGrey.png
- portal_yellowParticle.png, portal_orangeParticle.png
"""

import pygame
import random
import math
from pathlib import Path
from settings import PNG_DIR

class SpriteParticle:
    """Partikel berbasis sprite PNG nyata dari aset Kenney dengan rotasi, gravitasi, dan fade."""
    def __init__(self, x: float, y: float, vx: float, vy: float,
                 image: pygame.Surface, lifetime: int = 30, gravity: float = 0.35,
                 rot_speed: float = 0.0, shrink: bool = True):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.original_image = image
        self.image = image
        self.lifetime = lifetime
        self.max_life = lifetime
        self.gravity = gravity
        self.angle = random.uniform(0, 360)
        self.rot_speed = rot_speed
        self.shrink = shrink

    def update(self, dt: float = 1.0):
        self.vx *= 0.98
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += self.rot_speed * dt
        self.lifetime -= dt

        # Visual shrink & alpha fade
        if self.lifetime > 0:
            ratio = self.lifetime / self.max_life
            cur_img = self.original_image
            if self.shrink and ratio < 0.9:
                w = max(4, int(self.original_image.get_width() * ratio))
                h = max(4, int(self.original_image.get_height() * ratio))
                cur_img = pygame.transform.smoothscale(self.original_image, (w, h))
            if self.rot_speed != 0:
                cur_img = pygame.transform.rotate(cur_img, self.angle)
            self.image = cur_img

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        if self.lifetime <= 0:
            return
        draw_x = round(self.x - camera_x - self.image.get_width() // 2)
        draw_y = round(self.y - camera_y - self.image.get_height() // 2)
        surface.blit(self.image, (draw_x, draw_y))


class ParticleSystem:
    """Pengelola siklus hidup seluruh sistem partikel grafis di dalam game."""
    _loaded_sprites = {}

    def __init__(self):
        self.particles = []
        self._load_particle_sprites()

    def _load_particle_sprites(self):
        particle_dir = PNG_DIR / "Particles"
        names = [
            "flame.png", "smoke.png", "lighting_yellow.png", "lighting_blue.png",
            "particle_beige.png", "particle_brown.png", "particle_darkBrown.png",
            "particle_green.png", "particle_blue.png", "particle_pink.png",
            "particle_grey.png", "particle_darkGrey.png",
            "portal_yellowParticle.png", "portal_orangeParticle.png"
        ]
        for name in names:
            p = particle_dir / name
            if p.exists() and name not in ParticleSystem._loaded_sprites:
                img = pygame.image.load(str(p)).convert_alpha()
                # Store full size and scaled variants
                if "lighting" in name:
                    img = pygame.transform.smoothscale(img, (int(img.get_width() * 0.45), int(img.get_height() * 0.45)))
                elif "flame" in name:
                    img = pygame.transform.smoothscale(img, (int(img.get_width() * 0.55), int(img.get_height() * 0.55)))
                elif "smoke" in name:
                    img = pygame.transform.smoothscale(img, (int(img.get_width() * 0.6), int(img.get_height() * 0.6)))
                elif "portal" not in name:
                    img = pygame.transform.smoothscale(img, (int(img.get_width() * 0.55), int(img.get_height() * 0.55)))
                ParticleSystem._loaded_sprites[name] = img

    def get_sprite(self, name: str) -> pygame.Surface:
        return ParticleSystem._loaded_sprites.get(name)

    # ------------------ KHUSUS: EFEK PREVIEW KENNEY ------------------
    def emit_spring_burst(self, x: float, y: float):
        """
        Memicu semburan serpihan tanah dan asap di bawah pegas saat melontarkan kelinci,
        PERSIS seperti pada gambar ilustrasi resmi Kenney Jumper Pack!
        """
        earth_sprites = [
            self.get_sprite("particle_brown.png"),
            self.get_sprite("particle_darkBrown.png"),
            self.get_sprite("particle_beige.png")
        ]
        smoke_sprite = self.get_sprite("smoke.png")

        # Dirt and rock fragments shooting downward and outward
        for _ in range(10):
            spr = random.choice([s for s in earth_sprites if s])
            if spr:
                vx = random.uniform(-4.5, 4.5)
                vy = random.uniform(2.0, 7.5)
                life = random.randint(24, 40)
                rot = random.uniform(-12.0, 12.0)
                self.particles.append(SpriteParticle(x, y + 10, vx, vy, spr, lifetime=life, gravity=0.45, rot_speed=rot))

        # Smoke puffs
        if smoke_sprite:
            for _ in range(4):
                vx = random.uniform(-3.0, 3.0)
                vy = random.uniform(1.0, 4.0)
                self.particles.append(SpriteParticle(x, y + 15, vx, vy, smoke_sprite, lifetime=22, gravity=0.1, rot_speed=3.0))

    def emit_jetpack_thrust(self, x: float, y: float, facing_right: bool):
        """Menghasilkan semburan api dan asap dari nozzle pendorong jetpack."""
        flame_spr = self.get_sprite("flame.png")
        smoke_spr = self.get_sprite("smoke.png")

        # Jetpack sekarang berada di belakang badan dengan dua tangki: api keluar dari dua nosel
        # di kiri dan kanan, sejajar kaki (x, y = pusat badan pemain).
        for nozzle_x in (-24, 24):
            if flame_spr:
                vx = random.uniform(-1.0, 1.0)
                vy = random.uniform(4.0, 7.5)
                self.particles.append(SpriteParticle(x + nozzle_x, y + 47, vx, vy, flame_spr, lifetime=14, gravity=-0.05, rot_speed=0.0))

            if smoke_spr and random.random() < 0.35:
                vx = random.uniform(-2.0, 2.0)
                vy = random.uniform(2.0, 5.0)
                self.particles.append(SpriteParticle(x + nozzle_x, y + 55, vx, vy, smoke_spr, lifetime=20, gravity=0.05, rot_speed=2.0))

    def emit_wings_flutter(self, x: float, y: float):
        """Menghasilkan partikel bulu sayap berkilauan saat melompat atau mengepakkan sayap."""
        sprites = [self.get_sprite("particle_pink.png"), self.get_sprite("particle_blue.png")]
        for spr in sprites:
            if spr:
                vx = random.uniform(-2.5, 2.5)
                vy = random.uniform(0.5, 3.0)
                self.particles.append(SpriteParticle(x, y + 10, vx, vy, spr, lifetime=20, gravity=0.15, rot_speed=6.0))

    def emit_bubble_burst(self, x: float, y: float):
        """Pecahan perisai gelembung menjadi cincin partikel biru & asap berkilau."""
        spr_blue = self.get_sprite("particle_blue.png")
        spr_smoke = self.get_sprite("smoke.png")
        for i in range(12):
            ang = (i / 12) * math.pi * 2
            speed = random.uniform(4.0, 6.5)
            vx = math.cos(ang) * speed
            vy = math.sin(ang) * speed
            spr = spr_blue if spr_blue else spr_smoke
            if spr:
                self.particles.append(SpriteParticle(x, y, vx, vy, spr, lifetime=22, gravity=0.1, rot_speed=5.0))

    def emit_coin_collect(self, x: float, y: float, coin_tier: str = "gold"):
        """Partikel kilau saat mengambil koin emas, perak, atau perunggu."""
        if coin_tier == "gold":
            spr = self.get_sprite("particle_beige.png")
        elif coin_tier == "silver":
            spr = self.get_sprite("particle_grey.png")
        else:
            spr = self.get_sprite("particle_brown.png")

        if spr:
            for _ in range(6):
                vx = random.uniform(-3.5, 3.5)
                vy = random.uniform(-4.5, 2.0)
                self.particles.append(SpriteParticle(x, y, vx, vy, spr, lifetime=24, gravity=0.3, rot_speed=8.0))

    def emit_carrot_eat(self, x: float, y: float, is_gold: bool = False):
        """Partikel saat menyantap wortel biasa atau wortel emas istimewa."""
        if is_gold:
            sprites = [self.get_sprite("particle_beige.png"), self.get_sprite("particle_pink.png")]
        else:
            sprites = [self.get_sprite("particle_green.png"), self.get_sprite("particle_beige.png")]

        for spr in sprites:
            if spr:
                for _ in range(5):
                    vx = random.uniform(-4.0, 4.0)
                    vy = random.uniform(-5.0, 1.0)
                    self.particles.append(SpriteParticle(x, y, vx, vy, spr, lifetime=26, gravity=0.25, rot_speed=6.0))

    def emit_platform_crumble(self, x: float, y: float):
        """Serpihan batu runtuh saat platform retak hancur."""
        sprites = [self.get_sprite("particle_grey.png"), self.get_sprite("particle_darkGrey.png")]
        for spr in sprites:
            if spr:
                for _ in range(4):
                    vx = random.uniform(-3.0, 3.0)
                    vy = random.uniform(1.0, 5.0)
                    self.particles.append(SpriteParticle(x, y, vx, vy, spr, lifetime=28, gravity=0.4, rot_speed=10.0))

    def emit_enemy_stomp(self, x: float, y: float):
        """Efek injakan musuh dengan semburan asap dan partikel debu."""
        smoke_spr = self.get_sprite("smoke.png")
        grey_spr = self.get_sprite("particle_darkGrey.png")
        if smoke_spr:
            for _ in range(4):
                vx = random.uniform(-3.5, 3.5)
                vy = random.uniform(-3.0, 0.5)
                self.particles.append(SpriteParticle(x, y, vx, vy, smoke_spr, lifetime=18, gravity=0.08, rot_speed=4.0))
        if grey_spr:
            for _ in range(4):
                vx = random.uniform(-4.0, 4.0)
                vy = random.uniform(-4.0, -1.0)
                self.particles.append(SpriteParticle(x, y, vx, vy, grey_spr, lifetime=22, gravity=0.35, rot_speed=8.0))

    def emit_portal_swirl(self, x: float, y: float):
        """Partikel pusaran portal emas dan oranye."""
        y_spr = self.get_sprite("portal_yellowParticle.png")
        o_spr = self.get_sprite("portal_orangeParticle.png")
        spr = random.choice([y_spr, o_spr])
        if spr:
            ang = random.uniform(0, math.pi * 2)
            dist = random.uniform(20, 60)
            px = x + math.cos(ang) * dist
            py = y + math.sin(ang) * dist
            vx = -math.sin(ang) * 2.0
            vy = math.cos(ang) * 2.0
            self.particles.append(SpriteParticle(px, py, vx, vy, spr, lifetime=25, gravity=0.0, rot_speed=4.0, shrink=True))

    def emit_lightning_impact(self, x: float, y: float):
        """Percikan petir saat menyentuh platform/tanah."""
        blue_spr = self.get_sprite("particle_blue.png")
        pink_spr = self.get_sprite("particle_pink.png")
        for spr in [blue_spr, pink_spr]:
            if spr:
                for _ in range(3):
                    vx = random.uniform(-4.0, 4.0)
                    vy = random.uniform(-5.0, 0.0)
                    self.particles.append(SpriteParticle(x, y, vx, vy, spr, lifetime=16, gravity=0.3, rot_speed=12.0))

    def update(self, dt: float = 1.0):
        for p in self.particles[:]:
            p.update(dt)
            if p.lifetime <= 0:
                self.particles.remove(p)

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        for p in self.particles:
            p.draw(surface, camera_x, camera_y)

    def clear(self):
        self.particles.clear()
