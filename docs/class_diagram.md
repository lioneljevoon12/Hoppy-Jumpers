# Class Diagram & Arsitektur OOP - Hoppy Jumpers (Landscape Arcade Platformer)

Dokumen ini memuat UML Class Diagram dan analisis mendalam penerapan prinsip **Object-Oriented Programming (OOP)** pada game **Hoppy Jumpers** versi Horizontal Landscape Arcade Platformer (1280x720 Widescreen) dengan fitur Stage Select dan seluruh variasi item/musuh.

---

## 1. UML Class Diagram (Mermaid)

```mermaid
classDiagram
    direction TB

    %% Pygame Base
    class Sprite {
        +image: Surface
        +rect: Rect
        +update()
    }

    %% Parent Class
    class GameObject {
        +pos: Vector2
        +vel: Vector2
        +acc: Vector2
        +active: bool
        +_image_cache: dict
        +load_image(path, scale, size)$ Surface
        +update(dt)
        +draw(surface, camera_x, camera_y)
    }
    Sprite <|-- GameObject : Mewarisi (Inheritance)

    %% Player (Encapsulation)
    class Player {
        -int __nyawa
        -int __skor
        -int __koin
        -int __carrots
        -str __karakter
        +on_ground: bool
        +facing_right: bool
        +wings_active: bool
        +jetpack_active: bool
        +bubble_shield: bool
        +golden_invincible: bool
        +checkpoint_x: float
        +checkpoint_y: float
        +nyawa() int
        +nyawa(val)
        +skor() int
        +skor(val)
        +koin() int
        +koin(val)
        +carrots() int
        +carrots(val)
        +karakter() str
        +karakter(val)
        +jump_pressed(particle_system)
        +jump_released()
        +launch_from_spring(particle_system)
        +activate_wings(duration)
        +activate_jetpack(duration)
        +activate_bubble()
        +activate_golden_carrot(duration)
        +take_damage(amount, particle_system) bool
        +respawn_from_pit(particle_system)
        +heal(amount)
        +add_coin(points)
        +add_carrot(points)
        +update(dt, particle_system)
        +draw(surface, camera_x, camera_y)
    }
    GameObject <|-- Player : Inheritance

    %% Platform Hierarchy
    class Platform {
        +theme: str
        +small: bool
        +collidable: bool
        +decor_img: Surface
        +decor_pos: tuple
        +on_player_land(player, particle_system) bool
        +draw(surface, camera_x, camera_y)
    }
    class SpringPlatform {
        +current_spring: Surface
        +spring_state: str
        +on_player_land(player, particle_system) bool
        +update(dt)
        +draw(surface, camera_x, camera_y)
    }
    class BrokenPlatform {
        +cracking: bool
        +collapsed: bool
        +crack_timer: float
        +on_player_land(player, particle_system) bool
        +update(dt, particle_system)
        +draw(surface, camera_x, camera_y)
    }
    class MovingPlatform {
        +axis: str
        +distance: float
        +speed: float
        +delta_movement: Vector2
        +update(dt)
    }
    GameObject <|-- Platform : Inheritance
    Platform <|-- SpringPlatform : Polymorphism
    Platform <|-- BrokenPlatform : Polymorphism
    Platform <|-- MovingPlatform : Polymorphism

    %% Enemy Hierarchy
    class Enemy {
        +damage: int
        +alive: bool
        +can_be_stomped: bool
        +score_value: int
        +on_stomp(player, particle_system) bool
        +on_touch(player, particle_system) bool
    }
    class WalkerEnemy {
        +left_bound: float
        +right_bound: float
        +speed: float
        +update(dt)
    }
    class FlyerEnemy {
        +axis: str
        +distance: float
        +speed: float
        +update(dt)
    }
    class HelicopterFlyer {
        +distance_y: float
        +update(dt)
    }
    class SpringEnemy {
        +jump_height: float
        +update(dt)
    }
    class SpikeBallEnemy {
        +left_bound: float
        +right_bound: float
        +speed: float
        +update(dt)
    }
    class CloudHazard {
        +lightning_active: bool
        +strike_cooldown: float
        +update(dt, particle_system)
        +on_touch(player, particle_system) bool
        +draw(surface, camera_x, camera_y)
    }
    class SunHazard {
        +update(dt)
    }
    class Hazard {
        +damage: int
        +on_touch(player, particle_system) bool
    }
    GameObject <|-- Enemy : Inheritance
    GameObject <|-- Hazard : Inheritance
    GameObject <|-- SunHazard : Inheritance
    Enemy <|-- WalkerEnemy : Polymorphism
    Enemy <|-- FlyerEnemy : Polymorphism
    Enemy <|-- HelicopterFlyer : Polymorphism
    Enemy <|-- SpringEnemy : Polymorphism
    Enemy <|-- SpikeBallEnemy : Polymorphism
    Enemy <|-- CloudHazard : Polymorphism

    %% Item Hierarchy
    class Item {
        +collected: bool
        +float_timer: float
        +update(dt)
        +apply(player, game, particle_system) bool
    }
    class Coin {
        +tier: str
        +score_val: int
        +update(dt)
        +apply(player, game, particle_system) bool
    }
    class Carrot {
        +apply(player, game, particle_system) bool
    }
    class GoldCarrot {
        +apply(player, game, particle_system) bool
    }
    class WingsItem {
        +apply(player, game, particle_system) bool
    }
    class JetpackItem {
        +apply(player, game, particle_system) bool
    }
    class BubbleItem {
        +apply(player, game, particle_system) bool
    }
    class ExtraLifeItem {
        +apply(player, game, particle_system) bool
    }
    class SpringItem {
        +apply(player, game, particle_system) bool
    }
    class Portal {
        +portal_type: str
        +update(dt, particle_system)
        +apply(player, game, particle_system) bool
    }
    GameObject <|-- Item : Inheritance
    Item <|-- Coin : Polymorphism
    Item <|-- Carrot : Polymorphism
    Item <|-- GoldCarrot : Polymorphism
    Item <|-- WingsItem : Polymorphism
    Item <|-- JetpackItem : Polymorphism
    Item <|-- BubbleItem : Polymorphism
    Item <|-- ExtraLifeItem : Polymorphism
    Item <|-- SpringItem : Polymorphism
    Item <|-- Portal : Polymorphism

    %% Particle Engine
    class SpriteParticle {
        +x: float
        +y: float
        +vx: float
        +vy: float
        +image: Surface
        +lifetime: int
        +update(dt)
        +draw(surface, camera_x, camera_y)
    }
    class ParticleSystem {
        +particles: list
        +emit_spring_burst(x, y)
        +emit_jetpack_thrust(x, y, facing_right)
        +emit_wings_flutter(x, y)
        +emit_bubble_burst(x, y)
        +emit_coin_collect(x, y, tier)
        +emit_carrot_eat(x, y, is_gold)
        +emit_platform_crumble(x, y)
        +emit_enemy_stomp(x, y)
        +emit_portal_swirl(x, y)
        +emit_lightning_impact(x, y)
        +update(dt)
        +draw(surface, camera_x, camera_y)
    }
    ParticleSystem *-- SpriteParticle : Mengelola

    %% Core Managers & UI
    class LevelManager {
        +levels: list
        +load_level(idx) dict
    }
    class ScoreManager {
        -filepath: Path
        -_scores: list
        +load_scores() list
        +save_scores()
        +is_high_score(score) bool
        +add_score(name, score, level) bool
        +scores() list
    }
    class HUD {
        +draw(surface, player, title, stage_w, portal_x)
    }
    class ScreenManager {
        +draw_main_menu(surface, mouse)
        +draw_stage_select(surface, mouse)
        +draw_character_select(surface, mouse)
        +draw_pause_screen(surface, mouse)
        +draw_level_clear(surface, mouse, lvl, score)
        +draw_game_over(surface, mouse, score, is_high)
        +draw_victory(surface, mouse, score, is_high)
        +draw_leaderboard(surface, mouse, scores)
    }
    class Game {
        +state: str
        +selected_character: str
        +current_level_idx: int
        +camera_x: float
        +camera_y: float
        +run()
        +handle_events()
        +update()
        +render()
    }

    Game --> Player : Mengontrol
    Game --> LevelManager : Memuat Stage
    Game --> ScoreManager : Mengelola Skor
    Game --> ParticleSystem : Menggerakkan Efek Partikel
    Game --> HUD : Merender Tampilan Bermain
    Game --> ScreenManager : Merender Layar Menu
```
