"""
Player module for Hoppy Jumpers - Arcade Platformer.
Implements the Player class inheriting from GameObject.
Encapsulates private state attributes (__nyawa, __skor, __koin, __carrots, __karakter).
Features responsive arcade controls: manual jump, variable jump height, coyote time,
jump buffer, Wings double-jump & fluttering, Jetpack thrusters, Bubble shield, and Golden Carrot aura.
"""

import pygame
import math
from .game_object import GameObject
from settings import (
    GRAVITY, PLAYER_MOVE_ACCEL, PLAYER_MAX_SPEED, PLAYER_FRICTION,
    PLAYER_JUMP_FORCE, PLAYER_DOUBLE_JUMP_FORCE,
    SPRING_LAUNCH_Y, SPRING_LAUNCH_X,
    JETPACK_THRUST_Y, JETPACK_SPEED_X, JETPACK_DURATION,
    JETPACK_THRUST_ACCEL, JETPACK_FALL_ACCEL, JETPACK_FALL_MAX, JETPACK_CEILING_Y,
    WINGS_DURATION, GOLD_CARROT_DURATION, INVINCIBILITY_DURATION,
    INITIAL_LIVES, MAX_LIVES, SoundManager
)

class Player(GameObject):
    """
    Kelas Player merepresentasikan kelinci pemain dalam platformer arcade.
    Menerapkan Enkapsulasi penuh dan mekanik gerak arcade profesional.
    """
    def __init__(self, x: float, y: float, character: str = "bunny1"):
        super().__init__(x, y)
        self.sound = SoundManager.get_instance()

        # Encapsulated Private Attributes
        self.__nyawa: int = INITIAL_LIVES
        self.__skor: int = 0
        self.__koin: int = 0
        self.__carrots: int = 0
        self.__karakter: str = character

        # Physics & Ground State
        self.on_ground = False
        self.facing_right = True
        self.is_jumping = False
        self.can_double_jump = False
        self.coyote_timer = 0
        self.jump_buffer_timer = 0

        # Power-ups & States
        self.wings_active = False
        self.wings_timer = 0.0
        self.wing_flap_tick = 0

        self.jetpack_active = False
        self.jetpack_timer = 0.0

        self.bubble_shield = False
        self.bubble_wobble = 0.0

        self.golden_invincible = False
        self.golden_timer = 0.0

        self.invincible = False
        self.invincible_timer = 0.0
        self.hurt_timer = 0.0

        # Checkpoint coordinates for respawn upon pit falls
        self.checkpoint_x = x
        self.checkpoint_y = y

        # Animation state
        self.sprite_scale = 0.45
        self.anim_tick = 0
        self.walk_frame = 0
        self.load_sprites()

        # Load Power-up Overlays
        self.wing_left = GameObject.load_image("Items/wing_left.png", scale=0.55)
        self.wing_right = GameObject.load_image("Items/wing_right.png", scale=0.55)
        # Jetpack digambar di belakang badan: tangki menyembul di kedua sisi, nosel sejajar kaki
        self.jetpack_sprite = GameObject.load_image("Items/jetpack.png", size=(72, 66))
        self.bubble_sprite = GameObject.load_image("Items/bubble.png", scale=0.85)

        self.image = self.sprites["stand"]
        self.rect = self.image.get_rect(topleft=(round(x), round(y)))

    # ------------------ ENCAPSULATION ------------------
    @property
    def nyawa(self) -> int:
        return self.__nyawa

    @nyawa.setter
    def nyawa(self, value: int):
        self.__nyawa = max(0, min(MAX_LIVES, int(value)))

    @property
    def skor(self) -> int:
        return self.__skor

    @skor.setter
    def skor(self, value: int):
        self.__skor = max(0, int(value))

    @property
    def koin(self) -> int:
        return self.__koin

    @koin.setter
    def koin(self, value: int):
        self.__koin = max(0, int(value))

    @property
    def carrots(self) -> int:
        return self.__carrots

    @carrots.setter
    def carrots(self, value: int):
        self.__carrots = max(0, int(value))

    @property
    def karakter(self) -> str:
        return self.__karakter

    @karakter.setter
    def karakter(self, value: str):
        if value in ["bunny1", "bunny2"]:
            self.__karakter = value
            self.load_sprites()

    # ------------------ ASSETS & SPRITES ------------------
    def load_sprites(self):
        char = self.__karakter
        s = self.sprite_scale
        self.sprites = {
            "stand": GameObject.load_image(f"Players/{char}_stand.png", scale=s),
            "walk1": GameObject.load_image(f"Players/{char}_walk1.png", scale=s),
            "walk2": GameObject.load_image(f"Players/{char}_walk2.png", scale=s),
            "jump": GameObject.load_image(f"Players/{char}_jump.png", scale=s),
            "hurt": GameObject.load_image(f"Players/{char}_hurt.png", scale=s),
            "ready": GameObject.load_image(f"Players/{char}_ready.png", scale=s)
        }

    # ------------------ CONTROLS & JUMP MECHANICS ------------------
    def jump_pressed(self, particle_system=None):
        """Called when jump button is initially pressed."""
        self.jump_buffer_timer = 6  # buffer jump for 6 frames

        if self.on_ground or self.coyote_timer > 0:
            self._execute_jump(PLAYER_JUMP_FORCE)
            if particle_system:
                particle_system.emit_wings_flutter(self.rect.centerx, self.rect.bottom)
        elif self.wings_active and self.can_double_jump:
            # Wings double-jump in mid-air!
            self.can_double_jump = False
            self.vel.y = PLAYER_DOUBLE_JUMP_FORCE
            self.sound.play("double_jump")
            if particle_system:
                particle_system.emit_wings_flutter(self.rect.centerx, self.rect.centery)

    def jump_released(self):
        """Variable jump height: short hop if released early."""
        if self.vel.y < -4.0 and not self.jetpack_active:
            self.vel.y *= 0.45

    def _execute_jump(self, force: float):
        self.vel.y = force
        self.on_ground = False
        self.coyote_timer = 0
        self.jump_buffer_timer = 0
        self.sound.play("jump")

    def launch_from_spring(self, particle_system=None):
        """Launched high up by spring mechanism."""
        self.vel.y = SPRING_LAUNCH_Y
        self.vel.x = (SPRING_LAUNCH_X if self.facing_right else -SPRING_LAUNCH_X)
        self.on_ground = False
        self.sound.play("spring")
        if particle_system:
            particle_system.emit_spring_burst(self.rect.centerx, self.rect.bottom)

    # ------------------ POWER-UPS ------------------
    def activate_wings(self, duration: float = WINGS_DURATION):
        self.wings_active = True
        self.wings_timer = duration
        self.can_double_jump = True
        self.sound.play("powerup")

    def activate_jetpack(self, duration: float = JETPACK_DURATION):
        self.jetpack_active = True
        self.jetpack_timer = duration
        self.sound.play("powerup")

    def activate_bubble(self):
        self.bubble_shield = True
        self.sound.play("powerup")

    def activate_golden_carrot(self, duration: float = GOLD_CARROT_DURATION):
        self.golden_invincible = True
        self.golden_timer = duration
        self.sound.play("gold_carrot")

    # ------------------ DAMAGE, HEAL, PIT FALLS ------------------
    def take_damage(self, amount: int = 1, particle_system=None) -> bool:
        if self.golden_invincible or self.invincible or self.nyawa <= 0:
            return False

        # Bubble shield absorbs the hit!
        if self.bubble_shield:
            self.bubble_shield = False
            self.invincible = True
            self.invincible_timer = 0.8
            self.sound.play("bubble_pop")
            if particle_system:
                particle_system.emit_bubble_burst(self.rect.centerx, self.rect.centery)
            return True

        self.nyawa -= amount
        self.invincible = True
        self.invincible_timer = INVINCIBILITY_DURATION
        self.hurt_timer = 0.5
        self.vel.y = -8.0
        self.vel.x = -4.0 if self.facing_right else 4.0
        self.sound.play("hurt")
        return True

    def heal(self, amount: int = 1):
        self.nyawa += amount
        self.sound.play("carrot")

    def add_score(self, points: int):
        self.skor += points

    def add_coin(self, points: int = 100):
        self.koin += 1
        self.add_score(points)
        self.sound.play("coin")

    def add_carrot(self, points: int = 200):
        self.carrots += 1
        self.heal(1)
        self.add_score(points)

    def respawn_from_pit(self, particle_system=None):
        """Called when player drops below screen into pit."""
        self.invincible = False  # Pit falls bypass normal invincibility
        self.bubble_shield = False
        self.take_damage(1, particle_system)
        self.pos.x = self.checkpoint_x
        self.pos.y = self.checkpoint_y
        self.vel = pygame.math.Vector2(0, 0)
        self.rect.topleft = (round(self.pos.x), round(self.pos.y))

    # ------------------ UPDATE ------------------
    def update(self, dt: float = 1.0, particle_system=None):
        # 1. Update powerup timers
        if self.wings_active:
            self.wings_timer -= dt / 60.0
            self.wing_flap_tick += 1
            if self.wings_timer <= 0:
                self.wings_active = False

        if self.jetpack_active:
            self.jetpack_timer -= dt / 60.0
            if particle_system:
                particle_system.emit_jetpack_thrust(self.rect.centerx, self.rect.centery, self.facing_right)
            if self.jetpack_timer <= 0:
                self.jetpack_active = False

        if self.golden_invincible:
            self.golden_timer -= dt / 60.0
            if self.golden_timer <= 0:
                self.golden_invincible = False

        if self.invincible:
            self.invincible_timer -= dt / 60.0
            if self.invincible_timer <= 0:
                self.invincible = False

        if self.hurt_timer > 0:
            self.hurt_timer -= dt / 60.0

        if self.coyote_timer > 0:
            self.coyote_timer -= 1
        if self.jump_buffer_timer > 0:
            self.jump_buffer_timer -= 1

        self.bubble_wobble += 0.08 * dt

        # 2. Physics & Gravity
        if self.jetpack_active:
            # Jetpack terkendali: tahan tombol lompat = naik, lepas = melayang turun pelan.
            # Gerak horizontal tetap dikendalikan pemain (tombol kiri/kanan).
            keys = pygame.key.get_pressed()
            if keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]:
                self.acc.y = 0.0
                self.vel.y = max(JETPACK_THRUST_Y, self.vel.y - JETPACK_THRUST_ACCEL)
            else:
                self.acc.y = JETPACK_FALL_ACCEL
                self.vel.y = min(self.vel.y, JETPACK_FALL_MAX)
        else:
            self.acc.y = GRAVITY
            # Wings gliding effect when holding jump in mid-air
            keys = pygame.key.get_pressed()
            if self.wings_active and not self.on_ground and self.vel.y > 1.5 and (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]):
                self.acc.y = GRAVITY * 0.35  # gentle flutter descent

        # Horizontal friction
        self.acc.x += self.vel.x * PLAYER_FRICTION
        self.vel += self.acc * dt

        # Cap max horizontal speed (jetpack boleh lebih cepat)
        max_spd = JETPACK_SPEED_X if self.jetpack_active else PLAYER_MAX_SPEED
        if abs(self.vel.x) > max_spd:
            self.vel.x = max_spd if self.vel.x > 0 else -max_spd
        # Jetpack tidak boleh jatuh lebih cepat dari batas (acc.y ikut menambah vel di atas)
        if self.jetpack_active and self.vel.y > JETPACK_FALL_MAX:
            self.vel.y = JETPACK_FALL_MAX

        if abs(self.vel.x) < 0.15:
            self.vel.x = 0.0

        # Euler position integration
        self.pos += self.vel * dt + 0.5 * self.acc * (dt ** 2)

        # Jetpack tidak boleh terbang keluar layar lewat atap stage
        if self.jetpack_active and self.pos.y < JETPACK_CEILING_Y:
            self.pos.y = JETPACK_CEILING_Y
            self.vel.y = max(self.vel.y, 0.0)

        self.rect.topleft = (round(self.pos.x), round(self.pos.y))
        self.acc.x = 0.0

        # Reset double jump on ground
        if self.on_ground and self.wings_active:
            self.can_double_jump = True

        # Check jump buffer on landing
        if self.on_ground and self.jump_buffer_timer > 0:
            self._execute_jump(PLAYER_JUMP_FORCE)

        # 3. Animation update
        self.anim_tick += 1
        if self.hurt_timer > 0:
            cur_surf = self.sprites["hurt"]
        elif not self.on_ground or self.jetpack_active:
            cur_surf = self.sprites["jump"]
        elif abs(self.vel.x) > 0.8:
            if self.anim_tick % 8 == 0:
                self.walk_frame = 1 - self.walk_frame
            cur_surf = self.sprites["walk1"] if self.walk_frame == 0 else self.sprites["walk2"]
        else:
            cur_surf = self.sprites["stand"]

        if not self.facing_right:
            cur_surf = pygame.transform.flip(cur_surf, True, False)
        self.image = cur_surf

    # ------------------ DRAWING WITH OVERLAYS ------------------
    def draw(self, surface: pygame.Surface, camera_x: float = 0.0, camera_y: float = 0.0):
        # Invincibility blink
        if self.invincible and not self.golden_invincible:
            if int(self.invincible_timer * 14) % 2 == 0:
                return  # skip frame for flicker

        draw_x = round(self.pos.x - camera_x)
        draw_y = round(self.pos.y - camera_y)

        # Sprite kelinci tampak depan (simetris), jadi "punggung" = lapisan di belakang badan.
        # Lebar badan diambil dari gambar saat ini (sprite lompat lebih lebar dari sprite berdiri).
        body_w = self.image.get_width()

        # 1. Jetpack di belakang badan (hanya tangki di tepi kiri-kanan yang terlihat)
        if self.jetpack_active:
            jp_img = self.jetpack_sprite
            surface.blit(jp_img, (draw_x + body_w // 2 - jp_img.get_width() // 2, draw_y + 26))

        # 2. Sayap sepasang di kiri dan kanan, juga di belakang badan
        if self.wings_active:
            flap = round(math.sin(self.wing_flap_tick * 0.25) * 6)
            surface.blit(self.wing_left, (draw_x - self.wing_left.get_width() + 12, draw_y + 14 + flap))
            surface.blit(self.wing_right, (draw_x + body_w - 12, draw_y + 14 + flap))

        # 3. Draw Player Body
        surface.blit(self.image, (draw_x, draw_y))

        # 4. Draw Bubble Shield around Player if active
        if self.bubble_shield:
            wobble = math.sin(self.bubble_wobble) * 4
            bx = draw_x + self.rect.width // 2 - self.bubble_sprite.get_width() // 2
            by = draw_y + self.rect.height // 2 - self.bubble_sprite.get_height() // 2 + round(wobble)
            surface.blit(self.bubble_sprite, (bx, by))

        # 5. Golden Carrot Rainbow Aura if active
        if self.golden_invincible:
            aura = pygame.Surface((self.rect.width + 16, self.rect.height + 16), pygame.SRCALPHA)
            color = (255, 217, 61, 120 + int(math.sin(self.anim_tick * 0.2) * 50))
            pygame.draw.ellipse(aura, color, aura.get_rect(), width=3)
            surface.blit(aura, (draw_x - 8, draw_y - 8))
