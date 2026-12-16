"""
GameObject module for Hoppy Jumpers.
Base parent class for all in-game sprites, wrapping image, rect, position vectors,
and horizontal/vertical camera offset drawing.
"""

import pygame
from pathlib import Path
from settings import PNG_DIR

class GameObject(pygame.sprite.Sprite):
    """
    Kelas Induk (Parent Class) untuk seluruh entitas permainan.
    Mewarisi pygame.sprite.Sprite dan mendukung sistem koordinat floating point
    serta pergeseran kamera 2D (horizontal & vertikal).
    """
    _image_cache = {}

    def __init__(self, x: float, y: float, image: pygame.Surface = None):
        super().__init__()
        self.image = image if image is not None else pygame.Surface((32, 32), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.acc = pygame.math.Vector2(0, 0)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        self.active = True

    @classmethod
    def load_image(cls, relative_path: str, scale: float = 1.0, size: tuple = None) -> pygame.Surface:
        """Loads, smoothly scales, and caches asset images."""
        cache_key = (relative_path, scale, size)
        if cache_key in cls._image_cache:
            return cls._image_cache[cache_key]

        full_path = PNG_DIR / relative_path
        if not full_path.exists():
            raise FileNotFoundError(f"Asset image not found: {full_path}")

        img = pygame.image.load(str(full_path)).convert_alpha()
        if size is not None:
            img = pygame.transform.smoothscale(img, size)
        elif scale != 1.0:
            w = int(img.get_width() * scale)
            h = int(img.get_height() * scale)
            img = pygame.transform.smoothscale(img, (w, h))

        cls._image_cache[cache_key] = img
        return img

    def update(self, dt: float = 1.0):
        """Standard Euler integration for physics movement."""
        self.vel += self.acc * dt
        self.pos += self.vel * dt
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        """Draws the sprite offset by camera_x and camera_y coordinates."""
        draw_rect = self.rect.copy()
        draw_rect.x -= round(camera_x)
        draw_rect.y -= round(camera_y)
        surface.blit(self.image, draw_rect)
