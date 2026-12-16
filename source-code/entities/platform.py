"""
Platform module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Implements Platform hierarchy:
- Platform (Base standard platform with decorative mushrooms, grass, and icicle attachments)
- SpringPlatform (Interactive spring launcher with spring_in / spring_out animation)
- BrokenPlatform (Crumbling platform that shakes, shatters, and falls)
- MovingPlatform (Patrolling platform that carries player)
"""

import pygame
import random
import math
from .game_object import GameObject
from settings import SoundManager

class Platform(GameObject):
    """
    Kelas Induk Platform standard.
    Mendukung tema: grass, sand, snow, stone, wood, cake (baik ukuran normal maupun small),
    serta dekorasi tanaman (mushroom, grass, cactus, icicles).
    """
    def __init__(self, x: float, y: float, theme: str = "grass", small: bool = False,
                 decor: str = None):
        self.theme = theme
        self.small = small
        self.scale = 0.5

        suffix = "_small" if small else ""
        img_name = f"Environment/ground_{theme}{suffix}.png"
        image = GameObject.load_image(img_name, scale=self.scale)

        super().__init__(x, y, image)
        self.sound = SoundManager.get_instance()
        self.collidable = True

        # Decorative attachment on top or bottom
        self.decor_img = None
        self.decor_pos = None
        if decor:
            self._setup_decor(decor)

    def _setup_decor(self, decor: str):
        decor_scale = 0.45
        if decor in ["mushroom_red", "mushroom_brown"]:
            self.decor_img = GameObject.load_image(f"Environment/{decor}.png", scale=decor_scale)
            dx = self.rect.x + random.randint(10, max(10, self.rect.width - 40))
            dy = self.rect.top - self.decor_img.get_height() + 4
            self.decor_pos = (dx, dy)
        elif decor in ["grass1", "grass2", "grass_brown1", "grass_brown2"]:
            self.decor_img = GameObject.load_image(f"Environment/{decor}.png", scale=decor_scale)
            dx = self.rect.x + random.randint(10, max(10, self.rect.width - 35))
            dy = self.rect.top - self.decor_img.get_height() + 4
            self.decor_pos = (dx, dy)
        elif decor == "cactus":
            self.decor_img = GameObject.load_image("Environment/cactus.png", scale=0.45)
            dx = self.rect.centerx - self.decor_img.get_width() // 2
            dy = self.rect.top - self.decor_img.get_height() + 6
            self.decor_pos = (dx, dy)
        elif decor in ["spike_bottom", "spikes_bottom"]:
            self.decor_img = GameObject.load_image(f"Environment/{decor}.png", scale=0.45)
            dx = self.rect.centerx - self.decor_img.get_width() // 2
            dy = self.rect.bottom - 4
            self.decor_pos = (dx, dy)

    def on_player_land(self, player, particle_system=None) -> bool:
        """Called when player lands on top surface."""
        player.pos.y = self.rect.top - player.rect.height
        player.vel.y = 0
        player.on_ground = True
        player.checkpoint_x = self.rect.centerx - player.rect.width // 2
        player.checkpoint_y = self.rect.top - player.rect.height
        return True

    def reset(self):
        """Mengembalikan platform ke kondisi awal (dipanggil saat pemain kehilangan nyawa).
        Platform biasa tidak berubah, subclass menimpa bila punya state sementara."""
        pass

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        super().draw(surface, camera_x, camera_y)
        # Draw decorative attachment
        if self.decor_img and self.decor_pos:
            draw_x = round(self.decor_pos[0] - camera_x)
            draw_y = round(self.decor_pos[1] - camera_y)
            surface.blit(self.decor_img, (draw_x, draw_y))


class SpringPlatform(Platform):
    """
    Platform dengan pelontar pegas interaktif (spring_in -> spring_out)
    yang melontarkan kelinci tinggi ke udara disertai semburan serpihan tanah dan asap!
    """
    def __init__(self, x: float, y: float, theme: str = "grass", small: bool = False):
        super().__init__(x, y, theme=theme, small=small)
        spring_scale = 0.42
        self.spring_idle = GameObject.load_image("Items/spring.png", scale=spring_scale)
        self.spring_in = GameObject.load_image("Items/spring_in.png", scale=spring_scale)
        self.spring_out = GameObject.load_image("Items/spring_out.png", scale=spring_scale)

        self.current_spring = self.spring_idle
        self.spring_state = "idle"
        self.state_timer = 0.0

    def on_player_land(self, player, particle_system=None) -> bool:
        # Launch player
        player.pos.y = self.rect.top - player.rect.height
        player.launch_from_spring(particle_system)

        # Trigger spring expansion animation
        self.spring_state = "compressed"
        self.current_spring = self.spring_in
        self.state_timer = 0.1
        return True

    def update(self, dt: float = 1.0):
        super().update(dt)
        if self.spring_state == "compressed":
            self.state_timer -= dt / 60.0
            if self.state_timer <= 0:
                self.spring_state = "extended"
                self.current_spring = self.spring_out
                self.state_timer = 0.4
        elif self.spring_state == "extended":
            self.state_timer -= dt / 60.0
            if self.state_timer <= 0:
                self.spring_state = "idle"
                self.current_spring = self.spring_idle

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        super().draw(surface, camera_x, camera_y)
        sw = self.current_spring.get_width()
        sh = self.current_spring.get_height()
        sx = round(self.rect.centerx - sw // 2 - camera_x)
        sy = round(self.rect.top - sh + 4 - camera_y)
        surface.blit(self.current_spring, (sx, sy))


class BrokenPlatform(Platform):
    """
    Platform retak (ground_broken) yang bergetar dan runtuh saat diinjak pemain.
    """
    def __init__(self, x: float, y: float, theme: str = "snow", small: bool = False):
        self.theme = theme
        self.small = small
        self.scale = 0.5
        suffix = "_small_broken" if small else "_broken"
        img_name = f"Environment/ground_{theme}{suffix}.png"
        image = GameObject.load_image(img_name, scale=self.scale)

        super(Platform, self).__init__(x, y, image)
        self.sound = SoundManager.get_instance()
        self.collidable = True

        self.cracking = False
        self.crack_timer = 0.45
        self.collapsed = False
        self.shake_offset_x = 0
        self.fall_speed = 0.0
        self.decor_img = None
        self.decor_pos = None
        self.start_pos = pygame.math.Vector2(x, y)

    def reset(self):
        """Pulihkan platform yang retak/runtuh ke posisi dan kondisi semula."""
        self.cracking = False
        self.collapsed = False
        self.collidable = True
        self.crack_timer = 0.45
        self.shake_offset_x = 0
        self.fall_speed = 0.0
        self.pos = pygame.math.Vector2(self.start_pos)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def on_player_land(self, player, particle_system=None) -> bool:
        if self.collapsed:
            return False

        player.pos.y = self.rect.top - player.rect.height
        player.vel.y = 0
        player.on_ground = True

        if not self.cracking:
            self.cracking = True
            self.sound.play("break")
            if particle_system:
                particle_system.emit_platform_crumble(self.rect.centerx, self.rect.centery)
        return True

    def update(self, dt: float = 1.0, particle_system=None):
        if self.cracking and not self.collapsed:
            self.crack_timer -= dt / 60.0
            self.shake_offset_x = random.randint(-3, 3)
            if self.crack_timer <= 0:
                self.collapsed = True
                self.collidable = False
                if particle_system:
                    particle_system.emit_platform_crumble(self.rect.centerx, self.rect.centery)

        if self.collapsed:
            self.fall_speed += 0.9 * dt
            self.pos.y += self.fall_speed * dt
            self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        if self.collapsed and self.pos.y > 2000:
            return
        draw_rect = self.rect.copy()
        draw_rect.x += self.shake_offset_x - round(camera_x)
        draw_rect.y -= round(camera_y)
        surface.blit(self.image, draw_rect)


class MovingPlatform(Platform):
    """
    Platform yang bergerak horizontal atau vertikal dan membawa pemain yang berdiri di atasnya.
    """
    def __init__(self, x: float, y: float, theme: str = "sand", small: bool = True,
                 axis: str = "horizontal", distance: float = 180.0, speed: float = 2.0):
        super().__init__(x, y, theme=theme, small=small)
        self.axis = axis
        self.start_pos = pygame.math.Vector2(x, y)
        self.distance = distance
        self.speed = speed
        self.time_offset = 0.0
        self.delta_movement = pygame.math.Vector2(0, 0)

    def update(self, dt: float = 1.0):
        self.time_offset += 0.03 * dt * (self.speed / 2.0)
        offset = math.sin(self.time_offset) * self.distance

        old_pos = pygame.math.Vector2(self.pos)
        if self.axis == "horizontal":
            self.pos.x = self.start_pos.x + offset
        else:
            self.pos.y = self.start_pos.y + offset

        self.delta_movement = self.pos - old_pos
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
