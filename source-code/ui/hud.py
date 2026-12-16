"""
HUD module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Implements non-generic Kenney-styled Heads-Up Display powered by Balsamiq Sans:
- Left: Lives (lifes.png), Carrots (carrots.png)
- Center: Level Title & Horizontal Stage Progress Track
- Right: Gold Coin Counter (coin_gold.png), Score
- Power-Up Slot: Dynamic badge for Wings, Jetpack, Bubble, or Golden Carrot
"""

import pygame
import math
from entities.game_object import GameObject
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, SUNNY_YELLOW,
    CARROT_ORANGE, GRASS_GREEN, HEART_RED, TEXT_SHADOW,
    get_font
)

class HUD:
    """Mengelola tampilan visual HUD permainan arcade."""
    def __init__(self):
        # Balsamiq Sans Fonts
        self.font_score = get_font(28, bold=True)
        self.font_medium = get_font(20, bold=True)
        self.font_small = get_font(16, bold=True)
        self.font_title = get_font(22, bold=True)

        # Asset Icons
        self.life_icon = GameObject.load_image("HUD/lifes.png", scale=0.48)
        self.life_dimmed = self.life_icon.copy()
        self.life_dimmed.set_alpha(70)

        self.coin_icon = GameObject.load_image("HUD/coin_gold.png", scale=0.48)
        self.carrot_icon = GameObject.load_image("HUD/carrots.png", scale=0.55)

        # Powerup Badges
        self.pw_empty = GameObject.load_image("Items/powerup_empty.png", scale=0.6)
        self.pw_wings = GameObject.load_image("Items/powerup_wings.png", scale=0.58)
        self.pw_jetpack = GameObject.load_image("Items/powerup_jetpack.png", scale=0.58)
        self.pw_bubble = GameObject.load_image("Items/powerup_bubble.png", scale=0.58)
        self.gold_carrot_icon = GameObject.load_image("Items/carrot_gold.png", scale=0.45)

        # Bunny head marker for progress bar
        self.bunny_marker = GameObject.load_image("Players/bunny1_ready.png", scale=0.15)

    def draw_text_with_shadow(self, surface: pygame.Surface, text: str, font: pygame.font.Font,
                              color: tuple, pos: tuple, shadow_offset: tuple = (2, 2)):
        s_surf = font.render(text, True, TEXT_SHADOW)
        surface.blit(s_surf, (pos[0] + shadow_offset[0], pos[1] + shadow_offset[1]))
        t_surf = font.render(text, True, color)
        surface.blit(t_surf, pos)

    def draw(self, surface: pygame.Surface, player, level_title: str = "",
             stage_width: float = 4800.0, portal_x: float = 4500.0):
        # 1. Semi-transparent styled top HUD bar
        bar_surf = pygame.Surface((SCREEN_WIDTH, 56), pygame.SRCALPHA)
        bar_surf.fill((20, 26, 38, 175))
        surface.blit(bar_surf, (0, 0))
        pygame.draw.line(surface, (80, 100, 130), (0, 56), (SCREEN_WIDTH, 56), 2)

        # 2. TOP-LEFT: Lives & Carrots
        start_x = 20
        y_pos = 12
        max_lives = max(3, player.nyawa)
        for i in range(max_lives):
            lx = start_x + i * (self.life_icon.get_width() + 6)
            if i < player.nyawa:
                surface.blit(self.life_icon, (lx, y_pos))
            else:
                surface.blit(self.life_dimmed, (lx, y_pos))

        # Carrot counter next to lives
        cx = start_x + max_lives * (self.life_icon.get_width() + 6) + 16
        surface.blit(self.carrot_icon, (cx, y_pos - 2))
        carrot_str = f"x {player.carrots}"
        self.draw_text_with_shadow(surface, carrot_str, self.font_medium, CARROT_ORANGE, (cx + 34, y_pos + 6))

        # 3. CENTER: Level Title & Horizontal Progress Bar
        title_surf = self.font_title.render(level_title, True, WHITE)
        surface.blit(title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, 4))

        # Horizontal progress track
        track_w = 260
        track_h = 10
        track_x = SCREEN_WIDTH // 2 - track_w // 2
        track_y = 36

        # Ratio 0.0 to 1.0
        ratio = max(0.0, min(1.0, player.pos.x / max(1.0, portal_x)))
        pygame.draw.rect(surface, (40, 48, 65), (track_x, track_y, track_w, track_h), border_radius=5)
        if ratio > 0:
            fill_w = max(6, int(track_w * ratio))
            pygame.draw.rect(surface, SUNNY_YELLOW, (track_x, track_y, fill_w, track_h), border_radius=5)
        pygame.draw.rect(surface, WHITE, (track_x, track_y, track_w, track_h), width=1, border_radius=5)

        # Small bunny head icon moving along track
        bx = track_x + int(track_w * ratio) - self.bunny_marker.get_width() // 2
        by = track_y - 6
        surface.blit(self.bunny_marker, (bx, by))

        # 4. TOP-RIGHT: Coins & Cumulative Score
        score_str = f"SKOR: {player.skor:05d}"
        self.draw_text_with_shadow(surface, score_str, self.font_score, SUNNY_YELLOW, (SCREEN_WIDTH - 250, 10))

        # Coin icon + count
        coin_x = SCREEN_WIDTH - 370
        surface.blit(self.coin_icon, (coin_x, y_pos - 2))
        coin_str = f"x {player.koin}"
        self.draw_text_with_shadow(surface, coin_str, self.font_medium, WHITE, (coin_x + 34, y_pos + 6))

        # 5. BOTTOM-RIGHT POWER-UP BADGE SLOT
        slot_x = SCREEN_WIDTH - 220
        slot_y = SCREEN_HEIGHT - 68

        active_powerup = None
        timer_text = ""
        timer_col = WHITE
        ratio_timer = 0.0

        if player.wings_active:
            active_powerup = self.pw_wings
            timer_text = f"SAYAP: {player.wings_timer:.1f}s"
            timer_col = (135, 206, 250)
            ratio_timer = player.wings_timer / 8.0
        elif player.jetpack_active:
            active_powerup = self.pw_jetpack
            timer_text = f"JETPACK: {player.jetpack_timer:.1f}s"
            timer_col = CARROT_ORANGE
            ratio_timer = player.jetpack_timer / 5.0
        elif player.bubble_shield:
            active_powerup = self.pw_bubble
            timer_text = "PERISAI: 1 HIT"
            timer_col = (175, 225, 255)
            ratio_timer = 1.0
        elif player.golden_invincible:
            active_powerup = self.gold_carrot_icon
            timer_text = f"SUPER STAR: {player.golden_timer:.1f}s"
            timer_col = SUNNY_YELLOW
            ratio_timer = player.golden_timer / 6.0

        if active_powerup:
            # Powerup panel container
            panel = pygame.Surface((205, 52), pygame.SRCALPHA)
            panel.fill((25, 32, 45, 210))
            surface.blit(panel, (slot_x, slot_y))
            pygame.draw.rect(surface, timer_col, (slot_x, slot_y, 205, 52), width=2, border_radius=8)

            surface.blit(active_powerup, (slot_x + 6, slot_y + 4))
            self.draw_text_with_shadow(surface, timer_text, self.font_small, timer_col, (slot_x + 50, slot_y + 10))

            # Small timer countdown bar inside badge
            bw = 140
            bh = 6
            bx = slot_x + 50
            by = slot_y + 32
            pygame.draw.rect(surface, (40, 45, 60), (bx, by, bw, bh), border_radius=3)
            fw = max(2, int(bw * max(0.0, min(1.0, ratio_timer))))
            pygame.draw.rect(surface, timer_col, (bx, by, fw, bh), border_radius=3)
