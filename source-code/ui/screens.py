"""
Screens module for Hoppy Jumpers - Horizontal Landscape Arcade Platformer.
Implements non-generic arcade UI screens powered by Kenney Balsamiq Sans fonts:
- Main Menu (with Stage Select button)
- Stage Select Screen (Play Level 1 Grassland, Level 2 Desert, or Level 3 Snow directly!)
- Character Select Screen (Bunny 1 vs Bunny 2 with stats & previews)
- Pause Overlay Dialog
- Level Clear Dialog
- Game Over Dialog (with high score name input)
- Victory Screen
- Leaderboard Screen
"""

import pygame
import math
from entities.game_object import GameObject
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK,
    DARK_NAVY, LIGHT_NAVY, SUNNY_YELLOW, CARROT_ORANGE,
    BUNNY_BROWN, BUNNY_PURPLE, GRASS_GREEN, HEART_RED,
    TEXT_SHADOW, SoundManager, get_font
)

class Button:
    """Komponen tombol interaktif bergaya kartun Kenney dengan efek 3D shadow dan hover."""
    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 color: tuple = (70, 130, 180), hover_color: tuple = (100, 160, 210),
                 text_color: tuple = WHITE, font_size: int = 20):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = get_font(font_size, bold=True)
        self.is_hovered = False

    def update(self, mouse_pos: tuple):
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, surface: pygame.Surface):
        current_color = self.hover_color if self.is_hovered else self.color
        # 3D Bottom Drop Shadow
        shadow_rect = pygame.Rect(self.rect.x, self.rect.y + 4, self.rect.width, self.rect.height)
        pygame.draw.rect(surface, (20, 25, 38), shadow_rect, border_radius=14)

        # Main button surface with lift effect
        y_lift = -2 if self.is_hovered else 0
        btn_rect = pygame.Rect(self.rect.x, self.rect.y + y_lift, self.rect.width, self.rect.height)
        pygame.draw.rect(surface, current_color, btn_rect, border_radius=14)

        # Cartoon white border
        border_col = WHITE if self.is_hovered else (235, 240, 250)
        pygame.draw.rect(surface, border_col, btn_rect, width=3, border_radius=14)

        # Centered text with shadow
        txt_shadow = self.font.render(self.text, True, TEXT_SHADOW)
        txt_surf = self.font.render(self.text, True, self.text_color)
        cx, cy = btn_rect.center
        surface.blit(txt_shadow, (cx - txt_surf.get_width() // 2 + 2, cy - txt_surf.get_height() // 2 + 2))
        surface.blit(txt_surf, (cx - txt_surf.get_width() // 2, cy - txt_surf.get_height() // 2))

    def is_clicked(self, event, mouse_pos: tuple) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(mouse_pos)
        return False


class ScreenManager:
    """Mengelola dan merender seluruh antarmuka menu permainan."""
    def __init__(self, game):
        self.game = game
        self.sound = SoundManager.get_instance()

        # Balsamiq Sans Fonts
        self.font_title = get_font(50, bold=True)
        self.font_subtitle = get_font(24, bold=True)
        self.font_body = get_font(19, bold=True)
        self.font_small = get_font(15, bold=True)

        # Visual Previews & Kenney Assets
        self.bunny1_preview = GameObject.load_image("Players/bunny1_ready.png", scale=0.72)
        self.bunny2_preview = GameObject.load_image("Players/bunny2_ready.png", scale=0.72)
        self.fly_man_preview = GameObject.load_image("Enemies/flyMan_fly.png", scale=0.6)
        self.cloud_decor = GameObject.load_image("Enemies/cloud.png", scale=0.7)
        self.sun_decor = GameObject.load_image("Enemies/sun1.png", scale=0.65)
        self.portal_preview = GameObject.load_image("Items/portal_yellow.png", scale=0.7)

        # Stage Select thumbnails / icons
        self.grass_icon = GameObject.load_image("Environment/ground_grass_small.png", scale=0.65)
        self.sand_icon = GameObject.load_image("Environment/ground_sand_small.png", scale=0.65)
        self.snow_icon = GameObject.load_image("Environment/ground_snow_small.png", scale=0.65)

        self.anim_tick = 0
        self.player_name_input = ""
        self.input_active = False

        # Main Menu Buttons (Includes STAGE SELECT!)
        btn_w, btn_h = 320, 50
        btn_x = SCREEN_WIDTH // 2 - btn_w // 2
        self.btn_start = Button(btn_x, 320, btn_w, btn_h, "MULAI PETUALANGAN", color=GRASS_GREEN, hover_color=(125, 205, 95))
        self.btn_stage_select = Button(btn_x, 385, btn_w, btn_h, "PILIH LEVEL (STAGE SELECT)", color=(235, 140, 45), hover_color=(255, 160, 65))
        self.btn_char = Button(btn_x, 450, btn_w, btn_h, "PILIH KARAKTER", color=CARROT_ORANGE, hover_color=(255, 135, 85))
        self.btn_leaderboard = Button(btn_x, 515, btn_w, btn_h, "PAPAN SKOR (RANK)", color=(70, 130, 180), hover_color=(90, 155, 215))
        self.btn_quit = Button(btn_x, 580, btn_w, btn_h, "KELUAR (EXIT)", color=HEART_RED, hover_color=(245, 105, 105))

        # Stage Select Buttons
        self.btn_play_lvl1 = Button(110, 490, 280, 46, "MAINKAN LEVEL 1", color=GRASS_GREEN)
        self.btn_play_lvl2 = Button(500, 490, 280, 46, "MAINKAN LEVEL 2", color=CARROT_ORANGE)
        self.btn_play_lvl3 = Button(890, 490, 280, 46, "MAINKAN LEVEL 3", color=(70, 130, 180))
        self.btn_back_stage = Button(SCREEN_WIDTH // 2 - 120, 610, 240, 48, "KEMBALI KE MENU", color=(100, 110, 130))

        # Character Select Buttons
        self.btn_select1 = Button(240, 530, 200, 48, "TERPILIH", color=GRASS_GREEN)
        self.btn_select2 = Button(840, 530, 200, 48, "PILIH INI", color=(100, 110, 130))
        self.btn_back_char = Button(SCREEN_WIDTH // 2 - 120, 620, 240, 48, "KEMBALI KE MENU", color=CARROT_ORANGE)

        # Pause Buttons
        p_w, p_h = 260, 52
        p_x = SCREEN_WIDTH // 2 - p_w // 2
        self.btn_resume = Button(p_x, 320, p_w, p_h, "LANJUTKAN (RESUME)", color=GRASS_GREEN)
        self.btn_restart_p = Button(p_x, 390, p_w, p_h, "ULANGI STAGE (R)", color=CARROT_ORANGE)
        self.btn_menu_p = Button(p_x, 460, p_w, p_h, "MENU UTAMA (M)", color=(70, 130, 180))

        # Level Clear Buttons
        self.btn_next_level = Button(SCREEN_WIDTH // 2 - 160, 460, 320, 56, "LANJUT LEVEL BERIKUTNYA", color=GRASS_GREEN)

        # Game Over Buttons
        self.btn_retry = Button(p_x, 470, p_w, p_h, "MAIN LAGI (RESTART)", color=GRASS_GREEN)
        self.btn_go_menu = Button(p_x, 540, p_w, p_h, "MENU UTAMA (M)", color=(70, 130, 180))

        # Victory Buttons
        self.btn_vic_retry = Button(p_x, 490, p_w, p_h, "MAIN LAGI", color=GRASS_GREEN)
        self.btn_vic_menu = Button(p_x, 560, p_w, p_h, "MENU UTAMA", color=(70, 130, 180))

        # Leaderboard Button
        self.btn_back_lb = Button(SCREEN_WIDTH // 2 - 120, 620, 240, 48, "KEMBALI KE MENU", color=CARROT_ORANGE)

    def draw_text_center(self, surface: pygame.Surface, text: str, font: pygame.font.Font,
                         color: tuple, y: int, shadow: bool = True):
        if shadow:
            s_surf = font.render(text, True, TEXT_SHADOW)
            surface.blit(s_surf, (SCREEN_WIDTH // 2 - s_surf.get_width() // 2 + 3, y + 3))
        t_surf = font.render(text, True, color)
        surface.blit(t_surf, (SCREEN_WIDTH // 2 - t_surf.get_width() // 2, y))

    # ------------------ 1. MAIN MENU ------------------
    def draw_main_menu(self, surface: pygame.Surface, mouse_pos: tuple):
        self.anim_tick += 1
        surface.fill((168, 218, 247))

        # Drifting Clouds & Smiling Sun
        cx1 = (self.anim_tick * 0.5) % (SCREEN_WIDTH + 200) - 100
        cx2 = ((self.anim_tick * 0.35) + 600) % (SCREEN_WIDTH + 200) - 100
        surface.blit(self.cloud_decor, (cx1, 80))
        surface.blit(self.cloud_decor, (cx2, 180))

        # Animated Sun
        sun_y = 60 + math.sin(self.anim_tick * 0.04) * 6
        surface.blit(self.sun_decor, (SCREEN_WIDTH - 220, int(sun_y)))

        # Animated Propeller FlyMan on right
        fly_y = 300 + math.sin(self.anim_tick * 0.07) * 20
        surface.blit(self.fly_man_preview, (SCREEN_WIDTH - 280, int(fly_y)))

        # Animated Bunny on left
        current_char = self.game.selected_character
        preview_img = self.bunny1_preview if current_char == "bunny1" else self.bunny2_preview
        b_bounce = math.sin(self.anim_tick * 0.08) * 12
        surface.blit(preview_img, (140, int(290 + b_bounce)))

        # Title Banner
        bounce = math.sin(self.anim_tick * 0.05) * 8
        self.draw_text_center(surface, "HOPPY JUMPERS", self.font_title, SUNNY_YELLOW, int(50 + bounce))
        self.draw_text_center(surface, "Petualangan Arcade Jumper Lanskap - Semua Item & Musuh Lengkap", self.font_subtitle, WHITE, int(120 + bounce))

        # Selected Character Badge
        char_label = "Kelinci Cokelat" if current_char == "bunny1" else "Kelinci Ungu"
        self.draw_text_center(surface, f"Karakter Aktif: {char_label}", self.font_body, DARK_NAVY, 245, shadow=False)

        # Draw Buttons
        for btn in [self.btn_start, self.btn_stage_select, self.btn_char, self.btn_leaderboard, self.btn_quit]:
            btn.update(mouse_pos)
            btn.draw(surface)

        # Footer
        self.draw_text_center(surface, "Kontrol: Panah / A-D (Gerak) | SPASI / W / Atas (Lompat Manual) | P/ESC (Jeda)", self.font_small, DARK_NAVY, 665, shadow=False)

    # ------------------ 2. STAGE SELECT SCREEN ------------------
    def draw_stage_select(self, surface: pygame.Surface, mouse_pos: tuple):
        self.anim_tick += 1
        surface.fill((160, 205, 240))

        self.draw_text_center(surface, "PILIH LEVEL (STAGE SELECT)", self.font_title, WHITE, 40)
        self.draw_text_center(surface, "Pilih salah satu dari 3 level bertema untuk dimainkan secara langsung!", self.font_subtitle, DARK_NAVY, 105, shadow=False)

        # Card 1: Grassland
        c1 = pygame.Rect(90, 165, 320, 410)
        pygame.draw.rect(surface, (235, 248, 235), c1, border_radius=18)
        pygame.draw.rect(surface, GRASS_GREEN, c1, width=3, border_radius=18)
        surface.blit(self.grass_icon, (c1.centerx - self.grass_icon.get_width() // 2, 190))
        lbl1 = self.font_subtitle.render("LEVEL 1: GRASSLAND", True, GRASS_GREEN)
        surface.blit(lbl1, (c1.centerx - lbl1.get_width() // 2, 275))
        d1_1 = self.font_small.render("Tema: Padang Rumput Hijau", True, DARK_NAVY)
        d1_2 = self.font_small.render("Tingkat: Mudah (Perkenalan)", True, (40, 140, 40))
        d1_3 = self.font_small.render("Musuh: spikeMan, flyMan", True, DARK_NAVY)
        d1_4 = self.font_small.render("Item: Sayap, Roket, Gelembung", True, CARROT_ORANGE)
        surface.blit(d1_1, (c1.centerx - d1_1.get_width() // 2, 320))
        surface.blit(d1_2, (c1.centerx - d1_2.get_width() // 2, 350))
        surface.blit(d1_3, (c1.centerx - d1_3.get_width() // 2, 380))
        surface.blit(d1_4, (c1.centerx - d1_4.get_width() // 2, 410))

        self.btn_play_lvl1.update(mouse_pos)
        self.btn_play_lvl1.draw(surface)

        # Card 2: Desert Dunes
        c2 = pygame.Rect(480, 165, 320, 410)
        pygame.draw.rect(surface, (255, 248, 230), c2, border_radius=18)
        pygame.draw.rect(surface, CARROT_ORANGE, c2, width=3, border_radius=18)
        surface.blit(self.sand_icon, (c2.centerx - self.sand_icon.get_width() // 2, 190))
        lbl2 = self.font_subtitle.render("LEVEL 2: DESERT DUNES", True, CARROT_ORANGE)
        surface.blit(lbl2, (c2.centerx - lbl2.get_width() // 2, 275))
        d2_1 = self.font_small.render("Tema: Gurun Pasir & Kaktus", True, DARK_NAVY)
        d2_2 = self.font_small.render("Tingkat: Menengah (Menantang)", True, (180, 100, 20))
        d2_3 = self.font_small.render("Musuh: springMan, spikeBall", True, DARK_NAVY)
        d2_4 = self.font_small.render("Item: Sayap, Wortel Emas", True, (180, 80, 20))
        surface.blit(d2_1, (c2.centerx - d2_1.get_width() // 2, 320))
        surface.blit(d2_2, (c2.centerx - d2_2.get_width() // 2, 350))
        surface.blit(d2_3, (c2.centerx - d2_3.get_width() // 2, 380))
        surface.blit(d2_4, (c2.centerx - d2_4.get_width() // 2, 410))

        self.btn_play_lvl2.update(mouse_pos)
        self.btn_play_lvl2.draw(surface)

        # Card 3: Snow & Sky Peak
        c3 = pygame.Rect(870, 165, 320, 410)
        pygame.draw.rect(surface, (235, 245, 255), c3, border_radius=18)
        pygame.draw.rect(surface, (70, 130, 180), c3, width=3, border_radius=18)
        surface.blit(self.snow_icon, (c3.centerx - self.snow_icon.get_width() // 2, 190))
        lbl3 = self.font_subtitle.render("LEVEL 3: SNOW PEAK", True, (70, 130, 180))
        surface.blit(lbl3, (c3.centerx - lbl3.get_width() // 2, 275))
        d3_1 = self.font_small.render("Tema: Puncak Salju & Awan", True, DARK_NAVY)
        d3_2 = self.font_small.render("Tingkat: Sulit / Puncak Badai", True, (180, 40, 40))
        d3_3 = self.font_small.render("Musuh: Petir Badai, wingMan", True, DARK_NAVY)
        d3_4 = self.font_small.render("Item: Supersonic Jetpack", True, (70, 120, 170))
        surface.blit(d3_1, (c3.centerx - d3_1.get_width() // 2, 320))
        surface.blit(d3_2, (c3.centerx - d3_2.get_width() // 2, 350))
        surface.blit(d3_3, (c3.centerx - d3_3.get_width() // 2, 380))
        surface.blit(d3_4, (c3.centerx - d3_4.get_width() // 2, 410))

        self.btn_play_lvl3.update(mouse_pos)
        self.btn_play_lvl3.draw(surface)

        # Back Button
        self.btn_back_stage.update(mouse_pos)
        self.btn_back_stage.draw(surface)

    # ------------------ 3. CHARACTER SELECT ------------------
    def draw_character_select(self, surface: pygame.Surface, mouse_pos: tuple):
        self.anim_tick += 1
        surface.fill((150, 200, 235))

        self.draw_text_center(surface, "PILIH KARAKTER PETUALANG", self.font_title, WHITE, 40)
        self.draw_text_center(surface, "Pilih kelinci dengan kemampuan manuver favoritmu!", self.font_subtitle, DARK_NAVY, 105, shadow=False)

        current_char = self.game.selected_character

        # Card 1: Bunny 1 (Brown Bunny)
        card1_rect = pygame.Rect(180, 175, 320, 390)
        c1_selected = (current_char == "bunny1")
        pygame.draw.rect(surface, (238, 245, 255), card1_rect, border_radius=18)
        pygame.draw.rect(surface, SUNNY_YELLOW if c1_selected else (190, 205, 220), card1_rect, width=(6 if c1_selected else 2), border_radius=18)

        b1_bounce = int(math.sin(self.anim_tick * 0.08) * 10) if c1_selected else 0
        surface.blit(self.bunny1_preview, (card1_rect.centerx - self.bunny1_preview.get_width() // 2, 205 + b1_bounce))

        lbl1 = self.font_subtitle.render("Kelinci Cokelat", True, BUNNY_BROWN)
        surface.blit(lbl1, (card1_rect.centerx - lbl1.get_width() // 2, 375))
        sub1 = self.font_small.render("Manuver Lincah & Kecepatan Stabil", True, DARK_NAVY)
        surface.blit(sub1, (card1_rect.centerx - sub1.get_width() // 2, 415))
        sub1_2 = self.font_small.render("Tipe: Pelari Cepat (Speed Runner)", True, GRASS_GREEN)
        surface.blit(sub1_2, (card1_rect.centerx - sub1_2.get_width() // 2, 445))

        self.btn_select1.text = "TERPILIH" if c1_selected else "PILIH INI"
        self.btn_select1.color = GRASS_GREEN if c1_selected else (100, 110, 130)
        self.btn_select1.update(mouse_pos)
        self.btn_select1.draw(surface)

        # Card 2: Bunny 2 (Purple Bunny)
        card2_rect = pygame.Rect(780, 175, 320, 390)
        c2_selected = (current_char == "bunny2")
        pygame.draw.rect(surface, (248, 238, 255), card2_rect, border_radius=18)
        pygame.draw.rect(surface, SUNNY_YELLOW if c2_selected else (190, 205, 220), card2_rect, width=(6 if c2_selected else 2), border_radius=18)

        b2_bounce = int(math.sin(self.anim_tick * 0.08 + 1.5) * 10) if c2_selected else 0
        surface.blit(self.bunny2_preview, (card2_rect.centerx - self.bunny2_preview.get_width() // 2, 205 + b2_bounce))

        lbl2 = self.font_subtitle.render("Kelinci Ungu", True, BUNNY_PURPLE)
        surface.blit(lbl2, (card2_rect.centerx - lbl2.get_width() // 2, 375))
        sub2 = self.font_small.render("Lompatan Akrobatik & Pantulan Tinggi", True, DARK_NAVY)
        surface.blit(sub2, (card2_rect.centerx - sub2.get_width() // 2, 415))
        sub2_2 = self.font_small.render("Tipe: Pelompat Awan (Cloud Hopper)", True, (150, 80, 210))
        surface.blit(sub2_2, (card2_rect.centerx - sub2_2.get_width() // 2, 445))

        self.btn_select2.text = "TERPILIH" if c2_selected else "PILIH INI"
        self.btn_select2.color = GRASS_GREEN if c2_selected else (100, 110, 130)
        self.btn_select2.update(mouse_pos)
        self.btn_select2.draw(surface)

        # Back Button
        self.btn_back_char.update(mouse_pos)
        self.btn_back_char.draw(surface)

    # ------------------ 4. PAUSE OVERLAY ------------------
    def draw_pause_screen(self, surface: pygame.Surface, mouse_pos: tuple):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((16, 22, 34, 200))
        surface.blit(overlay, (0, 0))

        modal = pygame.Rect(SCREEN_WIDTH // 2 - 220, 180, 440, 360)
        pygame.draw.rect(surface, (28, 38, 56), modal, border_radius=18)
        pygame.draw.rect(surface, (80, 110, 150), modal, width=3, border_radius=18)

        self.draw_text_center(surface, "GAME DIJEDA", self.font_title, SUNNY_YELLOW, 210)
        self.draw_text_center(surface, "Tekan P atau ESC untuk melanjutkan", self.font_body, WHITE, 275)

        for btn in [self.btn_resume, self.btn_restart_p, self.btn_menu_p]:
            btn.update(mouse_pos)
            btn.draw(surface)

    # ------------------ 5. LEVEL CLEAR SCREEN ------------------
    def draw_level_clear(self, surface: pygame.Surface, mouse_pos: tuple, level_num: int, score: int):
        self.anim_tick += 1
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((12, 35, 48, 210))
        surface.blit(overlay, (0, 0))

        modal = pygame.Rect(SCREEN_WIDTH // 2 - 280, 140, 560, 420)
        pygame.draw.rect(surface, (22, 48, 70), modal, border_radius=20)
        pygame.draw.rect(surface, SUNNY_YELLOW, modal, width=4, border_radius=20)

        bounce = math.sin(self.anim_tick * 0.08) * 6
        self.draw_text_center(surface, f"STAGE {level_num} SELESAI!", self.font_title, SUNNY_YELLOW, int(170 + bounce))
        self.draw_text_center(surface, "Portal Puncak Berhasil Dicapai!", self.font_subtitle, WHITE, 245)

        surface.blit(self.portal_preview, (SCREEN_WIDTH // 2 - self.portal_preview.get_width() // 2, 290))

        self.draw_text_center(surface, f"Total Skor Akumulatif: {score:,}", self.font_subtitle, SUNNY_YELLOW, 370)
        self.draw_text_center(surface, "Bonus Kelulusan Stage: +1500 Poin", self.font_body, WHITE, 410)

        self.btn_next_level.update(mouse_pos)
        self.btn_next_level.draw(surface)
        self.draw_text_center(surface, "Tekan SPASI atau ENTER untuk lanjut", self.font_small, WHITE, 525, shadow=False)

    # ------------------ 6. GAME OVER SCREEN ------------------
    def draw_game_over(self, surface: pygame.Surface, mouse_pos: tuple, final_score: int, is_high_score: bool):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((45, 16, 22, 220))
        surface.blit(overlay, (0, 0))

        modal = pygame.Rect(SCREEN_WIDTH // 2 - 280, 140, 560, 460)
        pygame.draw.rect(surface, (55, 24, 32), modal, border_radius=20)
        pygame.draw.rect(surface, HEART_RED, modal, width=4, border_radius=20)

        self.draw_text_center(surface, "GAME OVER", self.font_title, HEART_RED, 170)
        self.draw_text_center(surface, "Nyawa kelinci telah habis!", self.font_subtitle, WHITE, 240)
        self.draw_text_center(surface, f"SKOR AKHIR: {final_score:,}", self.font_title, SUNNY_YELLOW, 295)

        y_offset = 370
        if is_high_score:
            self.draw_text_center(surface, "MASUK 5 BESAR SKOR TERTINGGI!", self.font_body, SUNNY_YELLOW, y_offset)
            self.draw_text_center(surface, f"Nama: [ {self.player_name_input} ] (Ketik lalu Enter)", self.font_subtitle, WHITE, y_offset + 32)
            y_offset += 75

        self.btn_retry.rect.y = y_offset
        self.btn_go_menu.rect.y = y_offset + 65

        for btn in [self.btn_retry, self.btn_go_menu]:
            btn.update(mouse_pos)
            btn.draw(surface)

    # ------------------ 7. VICTORY SCREEN ------------------
    def draw_victory(self, surface: pygame.Surface, mouse_pos: tuple, final_score: int, is_high_score: bool):
        self.anim_tick += 1
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((15, 45, 30, 225))
        surface.blit(overlay, (0, 0))

        modal = pygame.Rect(SCREEN_WIDTH // 2 - 320, 100, 640, 520)
        pygame.draw.rect(surface, (20, 60, 40), modal, border_radius=22)
        pygame.draw.rect(surface, SUNNY_YELLOW, modal, width=5, border_radius=22)

        bounce = math.sin(self.anim_tick * 0.08) * 8
        self.draw_text_center(surface, "KEMENANGAN TELAH DIRAIH!", self.font_title, SUNNY_YELLOW, int(130 + bounce))
        self.draw_text_center(surface, "Seluruh 3 Stage Ditaklukkan dengan Gemilang!", self.font_subtitle, WHITE, 200)

        char_img = self.bunny1_preview if self.game.selected_character == "bunny1" else self.bunny2_preview
        surface.blit(char_img, (SCREEN_WIDTH // 2 - char_img.get_width() // 2, 250))

        self.draw_text_center(surface, f"TOTAL SKOR AKHIR: {final_score:,}", self.font_title, SUNNY_YELLOW, 410)

        y_offset = 480
        if is_high_score:
            self.draw_text_center(surface, "REKOR BARU! MASUK PAPAN SKOR!", self.font_body, SUNNY_YELLOW, y_offset)
            self.draw_text_center(surface, f"Nama: [ {self.player_name_input} ] (Ketik lalu Enter)", self.font_subtitle, WHITE, y_offset + 30)
            y_offset += 75

        self.btn_vic_retry.rect.y = y_offset
        self.btn_vic_menu.rect.y = y_offset + 65

        for btn in [self.btn_vic_retry, self.btn_vic_menu]:
            btn.update(mouse_pos)
            btn.draw(surface)

    # ------------------ 8. LEADERBOARD SCREEN ------------------
    def draw_leaderboard(self, surface: pygame.Surface, mouse_pos: tuple, scores: list):
        surface.fill((28, 38, 54))

        self.draw_text_center(surface, "PAPAN SKOR TERTINGGI (TOP 5)", self.font_title, SUNNY_YELLOW, 50)
        self.draw_text_center(surface, "Rekor Terbaik Petualangan Hoppy Jumpers", self.font_subtitle, WHITE, 115)

        table_y = 180
        rank_colors = [SUNNY_YELLOW, (220, 225, 235), (205, 127, 50), WHITE, WHITE]

        for i, entry in enumerate(scores[:5]):
            row_rect = pygame.Rect(240, table_y + i * 80, 800, 68)
            pygame.draw.rect(surface, (40, 54, 76), row_rect, border_radius=12)
            pygame.draw.rect(surface, (70, 95, 130), row_rect, width=2, border_radius=12)

            col = rank_colors[i] if i < len(rank_colors) else WHITE
            rank_str = f"#{i+1}"
            r_surf = self.font_subtitle.render(rank_str, True, col)
            surface.blit(r_surf, (row_rect.x + 24, row_rect.y + 18))

            name_str = entry.get("name", "Bunny")
            n_surf = self.font_subtitle.render(name_str, True, WHITE)
            surface.blit(n_surf, (row_rect.x + 90, row_rect.y + 18))

            date_str = entry.get("date", "")
            d_surf = self.font_small.render(date_str, True, (160, 185, 210))
            surface.blit(d_surf, (row_rect.right - 340, row_rect.y + 24))

            lvl_str = f"Lvl {entry.get('level', 1)}"
            l_surf = self.font_body.render(lvl_str, True, (180, 210, 240))
            surface.blit(l_surf, (row_rect.right - 200, row_rect.y + 20))

            score_str = f"{entry.get('score', 0):,}"
            s_surf = self.font_subtitle.render(score_str, True, SUNNY_YELLOW)
            surface.blit(s_surf, (row_rect.right - 110, row_rect.y + 18))

        self.btn_back_lb.update(mouse_pos)
        self.btn_back_lb.draw(surface)
