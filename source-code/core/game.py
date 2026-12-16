"""
Game module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Central game class orchestrating 1280x720 16:9 widescreen rendering,
horizontal 4-layer parallax scrolling, manual arcade jump physics,
one-way platform collision, enemy stomp vs touch, item pickups, pit-fall handling,
full particle engine, and finite state machine transitions.
"""

import sys
import pygame
import random
from pathlib import Path

from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, TITLE,
    PLAYER_MOVE_ACCEL, LEVEL_CLEAR_BONUS, SoundManager, PNG_DIR
)
from entities.player import Player
from entities.game_object import GameObject
from entities.platform import MovingPlatform, BrokenPlatform
from entities.item import Coin, Carrot, GoldCarrot, WingsItem, JetpackItem, BubbleItem, Portal
from core.level_manager import LevelManager
from core.score_manager import ScoreManager
from core.particles import ParticleSystem
from ui.hud import HUD
from ui.screens import ScreenManager

class Game:
    """Pengendali utama alur permainan arcade platformer Hoppy Jumpers."""
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        # Systems
        self.sound = SoundManager.get_instance()
        self.particle_system = ParticleSystem()
        self.level_manager = LevelManager()
        self.score_manager = ScoreManager()
        self.hud = HUD()
        self.screen_manager = ScreenManager(self)

        # States: "MENU", "CHARACTER_SELECT", "PLAYING", "PAUSED", "LEVEL_CLEAR", "GAME_OVER", "VICTORY", "LEADERBOARD"
        self.state = "MENU"
        self.selected_character = "bunny1"
        self.current_level_idx = 0
        self.level_data = None
        self.player = None
        self.score_saved = False

        # 2D Camera
        self.camera_x = 0.0
        self.camera_y = 0.0

        # Load & Scale 4 Parallax Background Layers
        self.bg_layers = []
        for i in range(1, 5):
            bg_path = PNG_DIR / "Background" / f"bg_layer{i}.png"
            if bg_path.exists():
                raw_bg = pygame.image.load(str(bg_path)).convert_alpha()
                # Scale height to match SCREEN_HEIGHT (720px) while maintaining aspect ratio
                h = SCREEN_HEIGHT
                w = int(raw_bg.get_width() * (SCREEN_HEIGHT / raw_bg.get_height()))
                scaled_bg = pygame.transform.smoothscale(raw_bg, (w, h))
                self.bg_layers.append(scaled_bg)

    # ------------------ LEVEL LIFECYCLE ------------------
    def _save_current_score(self):
        if self.player and not self.score_saved and self.state in ("GAME_OVER", "VICTORY"):
            if self.score_manager.is_high_score(self.player.skor):
                level = 3 if self.state == "VICTORY" else self.current_level_idx + 1
                self.score_manager.add_score(
                    self.screen_manager.player_name_input,
                    self.player.skor,
                    level
                )
            self.score_saved = True

    def start_new_game(self):
        self.score_saved = False
        self.screen_manager.player_name_input = ""
        self.current_level_idx = 0
        self.init_level(self.current_level_idx, keep_score=0, keep_lives=3, keep_coins=0, keep_carrots=0)
        self.state = "PLAYING"

    def init_level(self, level_idx: int, keep_score: int = 0, keep_lives: int = 3,
                   keep_coins: int = 0, keep_carrots: int = 0):
        self.score_saved = False
        self.screen_manager.player_name_input = ""
        self.current_level_idx = level_idx
        self.level_data = self.level_manager.load_level(level_idx)
        start_x, start_y = self.level_data["start_pos"]

        # Instantiate Player
        self.player = Player(start_x, start_y, character=self.selected_character)
        self.player.skor = keep_score
        self.player.nyawa = keep_lives
        self.player.koin = keep_coins
        self.player.carrots = keep_carrots

        self.camera_x = 0.0
        self.camera_y = 0.0
        self.particle_system.clear()

    def advance_to_next_level(self):
        if self.current_level_idx + 1 < len(self.level_manager.levels):
            next_idx = self.current_level_idx + 1
            cur_score = self.player.skor
            cur_lives = self.player.nyawa
            cur_coins = self.player.koin
            cur_carrots = self.player.carrots
            self.init_level(next_idx, keep_score=cur_score, keep_lives=cur_lives,
                            keep_coins=cur_coins, keep_carrots=cur_carrots)
            self.state = "PLAYING"
        else:
            self.sound.play("portal")
            self.score_saved = False
            self.screen_manager.player_name_input = ""
            self.state = "VICTORY"

    def trigger_level_clear(self):
        self.player.add_score(LEVEL_CLEAR_BONUS)
        if self.current_level_idx + 1 < len(self.level_manager.levels):
            self.state = "LEVEL_CLEAR"
        else:
            self.score_saved = False
            self.screen_manager.player_name_input = ""
            self.state = "VICTORY"

    # ------------------ EVENT HANDLING ------------------
    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.state in ("GAME_OVER", "VICTORY"):
                    self._save_current_score()
                self.running = False
                return

            # MENU
            if self.state == "MENU":
                if self.screen_manager.btn_start.is_clicked(event, mouse_pos):
                    self.start_new_game()
                elif self.screen_manager.btn_stage_select.is_clicked(event, mouse_pos):
                    self.state = "STAGE_SELECT"
                elif self.screen_manager.btn_char.is_clicked(event, mouse_pos):
                    self.state = "CHARACTER_SELECT"
                elif self.screen_manager.btn_leaderboard.is_clicked(event, mouse_pos):
                    self.state = "LEADERBOARD"
                elif self.screen_manager.btn_quit.is_clicked(event, mouse_pos):
                    self.running = False
                elif event.type == pygame.KEYDOWN and event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    self.start_new_game()

            # STAGE SELECT
            elif self.state == "STAGE_SELECT":
                if self.screen_manager.btn_play_lvl1.is_clicked(event, mouse_pos):
                    self.init_level(0)
                    self.state = "PLAYING"
                elif self.screen_manager.btn_play_lvl2.is_clicked(event, mouse_pos):
                    self.init_level(1)
                    self.state = "PLAYING"
                elif self.screen_manager.btn_play_lvl3.is_clicked(event, mouse_pos):
                    self.init_level(2)
                    self.state = "PLAYING"
                elif self.screen_manager.btn_back_stage.is_clicked(event, mouse_pos):
                    self.state = "MENU"
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = "MENU"

            # CHARACTER SELECT
            elif self.state == "CHARACTER_SELECT":
                if self.screen_manager.btn_select1.is_clicked(event, mouse_pos):
                    self.selected_character = "bunny1"
                elif self.screen_manager.btn_select2.is_clicked(event, mouse_pos):
                    self.selected_character = "bunny2"
                elif self.screen_manager.btn_back_char.is_clicked(event, mouse_pos):
                    self.state = "MENU"
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_LEFT:
                        self.selected_character = "bunny1"
                    elif event.key == pygame.K_RIGHT:
                        self.selected_character = "bunny2"
                    elif event.key in [pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE]:
                        self.state = "MENU"

            # PLAYING
            elif self.state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key in [pygame.K_p, pygame.K_ESCAPE]:
                        self.state = "PAUSED"
                    elif event.key in [pygame.K_SPACE, pygame.K_w, pygame.K_UP]:
                        self.player.jump_pressed(self.particle_system)
                elif event.type == pygame.KEYUP:
                    if event.key in [pygame.K_SPACE, pygame.K_w, pygame.K_UP]:
                        self.player.jump_released()

            # PAUSED
            elif self.state == "PAUSED":
                if self.screen_manager.btn_resume.is_clicked(event, mouse_pos):
                    self.state = "PLAYING"
                elif self.screen_manager.btn_restart_p.is_clicked(event, mouse_pos):
                    self.init_level(self.current_level_idx, keep_score=0, keep_lives=3, keep_coins=0, keep_carrots=0)
                    self.state = "PLAYING"
                elif self.screen_manager.btn_menu_p.is_clicked(event, mouse_pos):
                    self.state = "MENU"
                elif event.type == pygame.KEYDOWN:
                    if event.key in [pygame.K_p, pygame.K_ESCAPE]:
                        self.state = "PLAYING"
                    elif event.key == pygame.K_r:
                        self.init_level(self.current_level_idx, keep_score=0, keep_lives=3, keep_coins=0, keep_carrots=0)
                        self.state = "PLAYING"
                    elif event.key == pygame.K_m:
                        self.state = "MENU"

            # LEVEL CLEAR
            elif self.state == "LEVEL_CLEAR":
                if self.screen_manager.btn_next_level.is_clicked(event, mouse_pos):
                    self.advance_to_next_level()
                elif event.type == pygame.KEYDOWN and event.key in [pygame.K_SPACE, pygame.K_RETURN]:
                    self.advance_to_next_level()

            # GAME OVER
            elif self.state == "GAME_OVER":
                is_high = self.score_manager.is_high_score(self.player.skor if self.player else 0)
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self._save_current_score()
                        self.state = "MENU"
                    elif is_high:
                        if event.key == pygame.K_BACKSPACE:
                            self.screen_manager.player_name_input = self.screen_manager.player_name_input[:-1]
                        elif event.key == pygame.K_RETURN:
                            self._save_current_score()
                            self.state = "LEADERBOARD"
                        elif len(self.screen_manager.player_name_input) < 14 and event.unicode.isprintable():
                            self.screen_manager.player_name_input += event.unicode
                    else:
                        if event.key in [pygame.K_SPACE, pygame.K_r]:
                            self._save_current_score()
                            self.start_new_game()
                        elif event.key == pygame.K_m:
                            self._save_current_score()
                            self.state = "MENU"

                if self.screen_manager.btn_retry.is_clicked(event, mouse_pos):
                    self._save_current_score()
                    self.start_new_game()
                elif self.screen_manager.btn_go_menu.is_clicked(event, mouse_pos):
                    self._save_current_score()
                    self.state = "MENU"

            # VICTORY
            elif self.state == "VICTORY":
                is_high = self.score_manager.is_high_score(self.player.skor if self.player else 0)
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self._save_current_score()
                        self.state = "MENU"
                    elif is_high:
                        if event.key == pygame.K_BACKSPACE:
                            self.screen_manager.player_name_input = self.screen_manager.player_name_input[:-1]
                        elif event.key == pygame.K_RETURN:
                            self._save_current_score()
                            self.state = "LEADERBOARD"
                        elif len(self.screen_manager.player_name_input) < 14 and event.unicode.isprintable():
                            self.screen_manager.player_name_input += event.unicode
                    else:
                        if event.key in [pygame.K_SPACE, pygame.K_r]:
                            self._save_current_score()
                            self.start_new_game()
                        elif event.key == pygame.K_m:
                            self._save_current_score()
                            self.state = "MENU"

                if self.screen_manager.btn_vic_retry.is_clicked(event, mouse_pos):
                    self._save_current_score()
                    self.start_new_game()
                elif self.screen_manager.btn_vic_menu.is_clicked(event, mouse_pos):
                    self._save_current_score()
                    self.state = "MENU"

            # LEADERBOARD
            elif self.state == "LEADERBOARD":
                if self.screen_manager.btn_back_lb.is_clicked(event, mouse_pos):
                    self.state = "MENU"
                elif event.type == pygame.KEYDOWN and event.key in [pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE]:
                    self.state = "MENU"

    # ------------------ UPDATE LOGIC ------------------
    def update(self):
        if self.state != "PLAYING" or not self.player:
            return

        # 1. Continuous keyboard movement (Left / Right)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.acc.x = -PLAYER_MOVE_ACCEL
            self.player.facing_right = False
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.acc.x = PLAYER_MOVE_ACCEL
            self.player.facing_right = True

        # 2. Update entities
        self.player.update(dt=1.0, particle_system=self.particle_system)
        # Pemain tidak boleh keluar dari lebar stage (terutama saat terbang dengan jetpack)
        max_x = self.level_data["stage_width"] - self.player.rect.width
        if self.player.pos.x < 0 or self.player.pos.x > max_x:
            self.player.pos.x = max(0.0, min(max_x, self.player.pos.x))
            self.player.rect.x = round(self.player.pos.x)
        self.level_data["platforms"].update(dt=1.0)
        self.level_data["enemies"].update(dt=1.0)
        self.level_data["hazards"].update(dt=1.0)
        self.level_data["items"].update(dt=1.0)

        # 3. Platform Collisions (One-way top landing)
        was_on_ground = self.player.on_ground
        self.player.on_ground = False

        if self.player.vel.y >= 0:
            for plat in self.level_data["platforms"]:
                if getattr(plat, "collidable", True):
                    # Horizontal overlap
                    if self.player.rect.right > plat.rect.left + 8 and self.player.rect.left < plat.rect.right - 8:
                        # Top surface landing check
                        prev_bottom = self.player.pos.y + self.player.rect.height - self.player.vel.y
                        if prev_bottom <= plat.rect.top + 16 and self.player.rect.bottom >= plat.rect.top:
                            plat.on_player_land(self.player, self.particle_system)

                            # If moving platform, carry player along
                            if isinstance(plat, MovingPlatform):
                                self.player.pos.x += plat.delta_movement.x
                                self.player.pos.y += plat.delta_movement.y
                                self.player.rect.topleft = (round(self.player.pos.x), round(self.player.pos.y))
                            break

        # Set coyote time if just walked off ledge
        if was_on_ground and not self.player.on_ground and self.player.vel.y >= 0:
            self.player.coyote_timer = 6

        # 4. Enemy collisions (Stomp vs Touch)
        for enemy in self.level_data["enemies"]:
            if enemy.alive and enemy.collides_with(self.player.rect):
                # Stomp condition: falling down onto enemy's head
                if self.player.vel.y > 0 and self.player.rect.bottom <= enemy.rect.centery + 16 and enemy.can_be_stomped:
                    enemy.on_stomp(self.player, self.particle_system)
                else:
                    enemy.on_touch(self.player, self.particle_system)

        # 5. Hazard collisions (spikes / cactus)
        for hazard in self.level_data["hazards"]:
            if hasattr(hazard, "on_touch") and self.player.rect.colliderect(hazard.rect):
                hazard.on_touch(self.player, self.particle_system)

        # 6. Item pickups (Coins, Carrots, Wings, Jetpack, Bubble, Portal)
        for item in self.level_data["items"]:
            if not item.collected and self.player.rect.colliderect(item.rect):
                item.apply(self.player, self, self.particle_system)

        # 7. Check Pit Fall-Out (Falling off bottom of screen/level)
        stage_height = self.level_data["stage_height"]
        if self.player.pos.y > stage_height + 40:
            self.player.respawn_from_pit(self.particle_system)
            # Pemain mengulang dari checkpoint: platform retak muncul kembali
            for plat in self.level_data["platforms"]:
                plat.reset()
            if self.player.nyawa <= 0:
                self.sound.play("gameover")
                self.score_saved = False
                self.screen_manager.player_name_input = ""
                self.state = "GAME_OVER"
                return

        # 8. Check Zero Lives Death
        if self.player.nyawa <= 0:
            self.sound.play("gameover")
            self.score_saved = False
            self.screen_manager.player_name_input = ""
            self.state = "GAME_OVER"
            return

        # 9. 2D Camera Tracking (Smooth horizontal follow, clamped within stage width)
        stage_width = self.level_data["stage_width"]
        target_cam_x = self.player.pos.x - SCREEN_WIDTH * 0.35
        target_cam_x = max(0.0, min(stage_width - SCREEN_WIDTH, target_cam_x))
        self.camera_x += (target_cam_x - self.camera_x) * 0.12

        # Soft vertical camera
        target_cam_y = self.player.pos.y - SCREEN_HEIGHT * 0.55
        target_cam_y = max(0.0, min(stage_height - SCREEN_HEIGHT, target_cam_y))
        self.camera_y += (target_cam_y - self.camera_y) * 0.1

        # 10. Update Particles
        self.particle_system.update(dt=1.0)

    # ------------------ RENDERING ------------------
    def draw_parallax_background(self):
        bg_col = self.level_data.get("bg_color", (174, 219, 240)) if self.level_data else (174, 219, 240)
        self.screen.fill(bg_col)

        # 4 Horizontal Parallax Multipliers
        factors = [0.05, 0.15, 0.35, 0.6]
        for idx, layer_img in enumerate(self.bg_layers):
            factor = factors[idx] if idx < len(factors) else 0.5
            layer_w = layer_img.get_width()

            # Calculate horizontal offset with seamless tile wrapping
            x_offset = -round(self.camera_x * factor) % layer_w
            # Draw adjacent tiles to cover full 1280px screen width
            self.screen.blit(layer_img, (x_offset - layer_w, 0))
            self.screen.blit(layer_img, (x_offset, 0))
            if x_offset + layer_w < SCREEN_WIDTH:
                self.screen.blit(layer_img, (x_offset + layer_w, 0))

    def render(self):
        mouse_pos = pygame.mouse.get_pos()

        if self.state == "MENU":
            self.screen_manager.draw_main_menu(self.screen, mouse_pos)
        elif self.state == "STAGE_SELECT":
            self.screen_manager.draw_stage_select(self.screen, mouse_pos)
        elif self.state == "CHARACTER_SELECT":
            self.screen_manager.draw_character_select(self.screen, mouse_pos)
        elif self.state == "LEADERBOARD":
            self.screen_manager.draw_leaderboard(self.screen, mouse_pos, self.score_manager.scores)
        else:
            # 1. Background Parallax
            self.draw_parallax_background()

            # 2. Platforms
            for p in self.level_data["platforms"]:
                p.draw(self.screen, self.camera_x, self.camera_y)

            # 3. Items
            for it in self.level_data["items"]:
                if not it.collected:
                    it.draw(self.screen, self.camera_x, self.camera_y)

            # 4. Enemies & Hazards
            for e in self.level_data["enemies"]:
                if e.alive or e.death_timer > 0:
                    e.draw(self.screen, self.camera_x, self.camera_y)
            for h in self.level_data["hazards"]:
                h.draw(self.screen, self.camera_x, self.camera_y)

            # 5. Particles (Rendered in game world space)
            self.particle_system.draw(self.screen, self.camera_x, self.camera_y)

            # 6. Player
            if self.player:
                self.player.draw(self.screen, self.camera_x, self.camera_y)

            # 7. In-Game HUD (Fixed Screen Space)
            if self.player and self.level_data:
                portal_x = self.level_data["portal"].pos.x if self.level_data.get("portal") else 4500.0
                self.hud.draw(
                    self.screen,
                    self.player,
                    level_title=self.level_data["title"],
                    stage_width=self.level_data["stage_width"],
                    portal_x=portal_x
                )

            # 8. Dialog Overlays
            if self.state == "PAUSED":
                self.screen_manager.draw_pause_screen(self.screen, mouse_pos)
            elif self.state == "LEVEL_CLEAR":
                self.screen_manager.draw_level_clear(
                    self.screen, mouse_pos, self.current_level_idx + 1, self.player.skor
                )
            elif self.state == "GAME_OVER":
                is_high = self.score_manager.is_high_score(self.player.skor if self.player else 0)
                self.screen_manager.draw_game_over(
                    self.screen, mouse_pos, self.player.skor if self.player else 0, is_high
                )
            elif self.state == "VICTORY":
                is_high = self.score_manager.is_high_score(self.player.skor if self.player else 0)
                self.screen_manager.draw_victory(
                    self.screen, mouse_pos, self.player.skor if self.player else 0, is_high
                )

        pygame.display.flip()

    # ------------------ MAIN LOOP ------------------
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()
