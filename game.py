import os
import pygame  # pyright: ignore[reportMissingImports]
import sys
import random
import math

# Folder that contains this file - every asset path is built relative to it,
# so the game works no matter where it is placed or which computer it runs on.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

"""
SCORE TABLE
-----------------------------------------------------------------------------
Coin ..................................... 200
Brick broken ............................. 50
Super Mushroom / Fire Flower / Starman ... 1000
1-UP mushroom ............................ 0 (extra life)
100 coins ................................ extra life, coin counter back to 0
Stomp chain (until Player lands) .......... 100, 200, 400, 500, 800, 1000, 2000, 4000, 5000, 8000, then 1-UP
Kick a still shell ....................... 400
Enemies hit by a moving shell ............ 500, 800, 1000, 2000, 4000, 5000, 8000, then 1-UP
Killed by invincibility / fireball ....... Koomba 100, Koopo 200
Flagpole (by grab height) ................ 100 / 400 / 800 / 2000 / 5000
Time left at the end of the level ........ 50 per second
Fireworks (time ends in 1, 3 or 6) ....... 500 each
-----------------------------------------------------------------------------
"""

POINTS = {"coin": 200, "brick": 50, "power_up": 1000, "kick_shell": 400, "time_second": 50, "firework": 500}
STOMP_CHAIN = [100, 200, 400, 500, 800, 1000, 2000, 4000, 5000, 8000]
SHELL_CHAIN = [500, 800, 1000, 2000, 4000, 5000, 8000]
FLAG_POINTS = [(320, 5000), (240, 2000), (160, 800), (80, 400), (0, 100)]   # (min height in px above the pole base, points)
FIREWORK_SPOTS = [(0, 180), (-170, 230), (170, 210), (-90, 160), (100, 150), (-220, 170)]   # (offset from castle center x, screen y)
LEVEL_END_DELAY_FRAMES = 120
AXE_PAUSE_FRAMES = 60
PRINSESS_STOP_GAP = 15
ENDING_DELAY_FRAMES = 60          # 1 second after player reaches the princess
ENDING_MESSAGE_FRAMES = 420
ENDING_LINES = ("Thank you, Player!", "But our Mushroom Guy is in another castle.")
FREE_MODE_UNLOCK_FRAMES = 120
FREE_MODE_FLOOR_Y = 370
FREE_MODE_LINES = ("1/2/3 for modes", "press Esc for main menu")
FREE_MODE_SIZES = {pygame.K_1: "normal", pygame.K_2: "big", pygame.K_3: "powerup"}
FREE_MODE_COLLECTABLE_POSITION = (400, 210)

FNF_LANE_KEYS = (pygame.K_LEFT, pygame.K_DOWN, pygame.K_UP, pygame.K_RIGHT)
FNF_LANE_ARROW_NAMES = ("arrow_l", "arrow_d", "arrow_u", "arrow_r")
FNF_LANE_COLORS = ((194, 75, 153), (0, 255, 255), (18, 250, 5), (249, 57, 63))
FNF_LANE_CENTERS_X = (280, 360, 440, 520)
FNF_ARROW_SIZE = (60, 60)
FNF_TARGET_Y = 450
FNF_SPAWN_Y = -40
FNF_ARROW_SPEED = 6
FNF_HIT_WINDOW = 40
FNF_MAX_MISSES = 3
FNF_SPAWN_INTERVALS = (20, 30, 40)
FNF_START_DELAY_FRAMES = 60
FNF_RESET_DELAY_FRAMES = 60
FNF_SHAKE_FRAMES = 20
FNF_SHAKE_STRENGTH = 6
FNF_CROUCH_FRAMES = 8
FNF_FLASH_FRAMES = 8
FNF_GHOST_ALPHA = 110
FNF_FLOOR_Y = 480
FNF_PLAYER_X = 130
FNF_PRINSESS_X = 640
FNF_MUSHROOM_GUY_X = 730
FNF_MUSIC_CHOICES = ("invincibility", "ground", "player_name_entry", "underwater_hurry", "ending_lost_levels")
FNF_HIT_SCORE = 100
FNF_PERFECT_WINDOW = 15            # px from the target line to count as PERFECT
FNF_PERFECT_BONUS = 50
FNF_COMBO_STEP = 10                # every 10 combo adds +1 to the multiplier
FNF_MAX_MULTIPLIER = 4
FNF_WRONG_KEY_PENALTY = 50
FNF_WRONG_KEY_MISS_COST = 0.5
FNF_JUDGEMENT_FRAMES = 30
FNF_JUDGEMENT_COLORS = {"PERFECT": (255, 220, 0), "GOOD": (0, 255, 0), "MISS": (255, 60, 60), "WRONG KEY": (255, 60, 60)}

TILE_WIDTH = 50
TILE_HEIGHT = 40
PIPE_SPEED = 2
PIPE_TRAVEL_FRAMES = 60
SOLID_TILES = set("=XBSC?MDLKQ[]{}():;/-_|F")
BEHIND_PLAYER_TILES = set("TL")
BIG_SIZES = ("big", "powerup")
PAUSE_OPTIONS = ("CONTINUE", "MAIN MENU")
PAUSE_OPTION_Y = (250, 330)
PAUSE_OVERLAY_ALPHA = 150
PAUSE_SELECTED_FONT_SIZE = 40
PAUSE_ARROW_SIZE = (40, 40)
PAUSE_ARROW_GAP = 20

VERTICAL_PLATFORM_TILE = "-"
LATERAL_PLATFORM_TILE = "_"
LATERAL_PIPE_LEFT_NEIGHBOR = {VERTICAL_PLATFORM_TILE: ":", LATERAL_PLATFORM_TILE: ";"}

SKY_BLUE = (92, 148, 252)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

THEMES = {
    "ground": {"sky_color": SKY_BLUE, "music": "ground", "sprite_theme": "ground"},
    "underground": {"sky_color": BLACK, "music": "underground", "sprite_theme": "underground"},
    "castle": {"sky_color": BLACK, "music": "castle", "sprite_theme": "underground"},
}

FONT_PATH = f"{BASE_DIR}/Other/Font/super-player-bros-nes.otf"


class FreeRoom:
    solid_rects = [pygame.Rect(-1000, FREE_MODE_FLOOR_Y, 3000, 200)]


def flag_points(height):
    height = max(height, 0)
    for min_height, points in FLAG_POINTS:
        if height >= min_height:
            return points


def load_item(path, size):
    image = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(image, size)


def load_block_sprite(path, size):
    image = pygame.image.load(path).convert_alpha()
    pixels = pygame.PixelArray(image)
    pixels.replace((92, 148, 252, 255), (148, 148, 255, 255))
    del pixels
    return pygame.transform.scale(image, size)


def recolor_surface(surface, color):
    pixels = pygame.PixelArray(surface)
    pixels.replace(color, SKY_BLUE)
    del pixels


def tint_surface(surface, color):
    tinted = surface.copy()
    tinted.fill(color, special_flags=pygame.BLEND_RGB_MULT)
    return tinted


def make_arrow_variant(arrow_image, color, alpha):
    colored_arrow = pygame.mask.from_surface(arrow_image).to_surface(setcolor=color + (255,), unsetcolor=(0, 0, 0, 0))
    colored_arrow.set_alpha(alpha)
    return colored_arrow


class Fireball(pygame.sprite.Sprite):
    max_on_screen = 2
    base_speed_x = 12
    speed_bonus_divisor = 2
    start_gravity = 4
    bounce_speed = 10
    lifetime_frames = 180

    def __init__(self, game, position, direction, player_velocity_x):
        super().__init__()
        self.game = game
        self.image = game.items["fireball"]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.velocity_x = self.base_speed_x + int(abs(player_velocity_x)) // self.speed_bonus_divisor
        if direction == "left":
            self.velocity_x = -self.velocity_x
        self.gravity = self.start_gravity
        self.lifetime = self.lifetime_frames

    def collide_x(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                self.kill()
                return

    def collide_y(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.gravity > 0:
                    self.rect.bottom = block.top
                    self.gravity = -self.bounce_speed
                elif self.gravity < 0:
                    self.kill()
                    return

    def collide_enemies(self):
        def can_hit(fireball, enemy):
            return not enemy.flipped and not (isinstance(enemy, Koomba) and enemy.squished) and fireball.rect.colliderect(enemy.rect)
        hit = pygame.sprite.spritecollideany(self, self.game.enemies, can_hit)
        if hit:
            if isinstance(hit, Powser):
                hit.fireball_hit()
            else:
                self.game.add_score(hit.kill_points, hit.rect.centerx, hit.rect.top)
                hit.knock_out()
            self.kill()

    def update(self, camera_x, level):
        if not self.game.player.dead:
            self.rect.x += self.velocity_x
            self.collide_x(level)
            if not self.alive():
                return
            self.gravity += 1
            self.rect.y += self.gravity
            self.collide_y(level)
            if not self.alive():
                return
            self.collide_enemies()
            if not self.alive():
                return
            self.lifetime -= 1
            if self.lifetime <= 0 or self.rect.top > 600 or self.rect.right < camera_x - 100 or self.rect.left > camera_x + 900:
                self.kill()
                return
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class PowerUp(pygame.sprite.Sprite):
    def __init__(self, game, kind, theme, position):
        super().__init__()
        self.game = game
        self.kind = kind
        self.theme = theme
        self.velocity_x = 0
        self.gravity = 8
        self.animation_index = 0
        self.start_y = position["y"]
        if kind == "mushroom":
            self.image = game.items["mushroom"]["super"]
        elif kind == "fire_flower":
            self.image = game.items["flower"][theme][0]
        else:
            self.image = game.items["mushroom"]["1up"]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.rising = True

    def animate(self):
        self.animation_index += 0.1
        self.image = self.game.items["flower"][self.theme][int(self.animation_index) % 4]

    def check_player_collision(self):
        game = self.game
        player = game.player
        if game.touches_player(self.rect):
            if self.kind == "mushroom":
                if player.size == "normal":
                    player.size = "big"
                if not player.invincible:
                    player.transformation = "big"
                game.add_score(POINTS["power_up"], self.rect.centerx, self.rect.top)
            elif self.kind == "fire_flower":
                player.size = "powerup"
                if not player.invincible:
                    player.transformation = "fire"
                game.add_score(POINTS["power_up"], self.rect.centerx, self.rect.top)
            else:
                game.give_one_up(self.rect.centerx, self.rect.top)
            if self.kind != "one_up":
                game.sounds["power_up"].play()
            player.image = player.sprites[player.size][player.direction]["stand"]
            player.rect = player.image.get_rect(midbottom=player.rect.midbottom)
            self.kill()
        if self.rect.top > 600 or self.rect.right < game.camera_x - 100:
            self.kill()

    def collide_x(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.velocity_x > 0:
                    self.rect.right = block.left
                    self.velocity_x = -4
                elif self.velocity_x < 0:
                    self.rect.left = block.right
                    self.velocity_x = 4

    def collide_y(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block) and self.gravity > 0:
                self.rect.bottom = block.top

    def update(self, camera_x, level):
        if not self.game.player.dead:
            if self.rising:
                if self.rect.y != self.start_y - TILE_HEIGHT:
                    self.rect.y -= 1
                else:
                    self.rising = False
            else:
                if self.kind in ("mushroom", "one_up"):
                    self.velocity_x = -4 if self.velocity_x < 0 else 4
                    self.rect.x += self.velocity_x
                    self.collide_x(level)
                    self.rect.y += self.gravity
                    self.collide_y(level)
                self.check_player_collision()
            if self.kind == "fire_flower":
                self.animate()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Starman(pygame.sprite.Sprite):
    speed = 6
    bounce_speed = 16

    def __init__(self, game, position):
        super().__init__()
        self.game = game
        self.velocity_x = self.speed
        self.gravity = 0
        self.animation_index = 0
        self.start_y = position["y"]
        self.image = game.items["star"][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.rising = True

    def animate(self):
        self.animation_index += 0.1
        self.image = self.game.items["star"][int(self.animation_index) % 3]

    def check_player_collision(self):
        game = self.game
        player = game.player
        if game.touches_player(self.rect):
            player.invincible = True
            player.transformation = "invincible"
            player.transformation_timer = 0
            game.add_score(POINTS["power_up"], self.rect.centerx, self.rect.top)
            game.music_manager.play("invincibility")
            self.kill()
        if self.rect.top > 600 or self.rect.right < game.camera_x - 100:
            self.kill()

    def collide_x(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.velocity_x > 0:
                    self.rect.right = block.left
                elif self.velocity_x < 0:
                    self.rect.left = block.right
                self.velocity_x = -self.velocity_x

    def collide_y(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.gravity > 0:
                    self.rect.bottom = block.top
                    self.gravity = -self.bounce_speed
                elif self.gravity < 0:
                    self.rect.top = block.bottom
                    self.gravity = 0

    def update(self, camera_x, level):
        if not self.game.player.dead:
            if self.rising:
                if self.rect.y != self.start_y - TILE_HEIGHT:
                    self.rect.y -= 1
                else:
                    self.rising = False
            else:
                self.rect.x += self.velocity_x
                self.collide_x(level)
                self.gravity += 1
                self.rect.y += self.gravity
                self.collide_y(level)
                self.check_player_collision()
            self.animate()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class BrickPiece(pygame.sprite.Sprite):
    def __init__(self, game, image, x, y, velocity_x, gravity):
        super().__init__()
        self.game = game
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocity_x = velocity_x
        self.gravity = gravity
        self.despawn_y = y + random.randint(20, 80)

    def update(self, camera_x, level):
        if not self.game.player.dead:
            self.rect.x += self.velocity_x
            self.gravity += 1
            self.rect.y += self.gravity
            if self.rect.top > self.despawn_y:
                self.kill()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class ScorePopup(pygame.sprite.Sprite):
    def __init__(self, game, text, x, y, rise=120, color=WHITE):
        super().__init__()
        self.game = game
        self.image = game.font_score.render(str(text), False, color)
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.rise = rise
        self.rise_speed = 2
        self.risen = 0

    def update(self, camera_x, level):
        if not self.game.player.dead:
            if self.rise is not None:
                self.rect.y -= self.rise_speed
                self.risen += self.rise_speed
                if self.risen >= self.rise:
                    self.kill()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Firework(pygame.sprite.Sprite):
    def __init__(self, game, x, y):
        super().__init__()
        self.game = game
        self.frames = list(game.items["firework"].values())
        self.animation_index = 0
        self.center = (x, y)
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=self.center)

    def update(self, camera_x, level):
        self.animation_index += 0.1
        if self.animation_index >= len(self.frames):
            self.kill()
            return
        self.image = self.frames[int(self.animation_index)]
        self.rect = self.image.get_rect(center=self.center)
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Platform(pygame.sprite.Sprite):
    speed = 2
    vertical_range_tiles = 5
    lateral_range_tiles = 3

    def __init__(self, game, position, moves_vertically):
        super().__init__()
        self.game = game
        self.image = game.items["platform"]["big"]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.start_x = self.rect.x
        self.start_y = self.rect.y
        self.velocity_x = 0
        self.velocity_y = 0
        self.range_x = 0
        self.range_y = 0
        self.delta_x = 0
        self.delta_y = 0
        if moves_vertically:
            self.velocity_y = -self.speed
            self.range_y = self.vertical_range_tiles * TILE_HEIGHT
        else:
            self.velocity_x = self.speed
            self.range_x = self.lateral_range_tiles * TILE_WIDTH

    def move(self, level):
        self.rect.x += self.velocity_x
        self.rect.y += self.velocity_y
        hit_solid_block = self.rect.collidelist(level.solid_rects) != -1
        out_of_range = abs(self.rect.x - self.start_x) > self.range_x or abs(self.rect.y - self.start_y) > self.range_y
        if hit_solid_block or out_of_range:
            self.rect.x -= self.velocity_x
            self.rect.y -= self.velocity_y
            self.velocity_x = -self.velocity_x
            self.velocity_y = -self.velocity_y
            self.delta_x = 0
            self.delta_y = 0
        else:
            self.delta_x = self.velocity_x
            self.delta_y = self.velocity_y

    def carry_player(self):
        player = self.game.player
        if player.riding_platform is self and player.pipe_state is None and player.flag_state is None:
            player.rect.x += self.delta_x
            player.rect.y += self.delta_y

    def update(self, camera_x, level):
        if not self.game.player.dead:
            self.move(level)
            self.carry_player()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class FireString(pygame.sprite.Sprite):
    rotation_speed = 2
    player_hitbox_shrink = (-8, -8)
    frames = []

    def __init__(self, game, position):
        super().__init__()
        self.game = game
        if not FireString.frames:
            FireString.build_frames(game)
        self.pivot = (position["x"] + TILE_WIDTH // 2, position["y"] + TILE_HEIGHT // 2)
        self.angle = 0
        self.image = self.frames[0]["image"]
        self.mask = self.frames[0]["mask"]
        self.rect = self.image.get_rect()
        self.place()

    @classmethod
    def build_frames(cls, game):
        for angle in range(360):
            rotated_image = pygame.transform.rotate(game.items["fire_string"], angle)
            cls.frames.append({"image": rotated_image, "mask": pygame.mask.from_surface(rotated_image)})

    def place(self):
        frame = self.frames[int(self.angle) % 360]
        self.image = frame["image"]
        self.mask = frame["mask"]
        half_length = self.game.items["fire_string"].get_width() / 2
        radians = math.radians(int(self.angle) % 360)
        center_x = self.pivot[0] + half_length * math.cos(radians)
        center_y = self.pivot[1] - half_length * math.sin(radians)
        self.rect = self.image.get_rect(center=(center_x, center_y))

    def check_player_collision(self):
        player = self.game.player
        if self.game.touches_player(self.rect) and not player.invincible:
            player_hitbox = player.rect.inflate(*self.player_hitbox_shrink)
            player_mask = pygame.mask.Mask(player_hitbox.size, fill=True)
            offset = (player_hitbox.x - self.rect.x, player_hitbox.y - self.rect.y)
            if self.mask.overlap(player_mask, offset):
                self.game.hurt_player()

    def update(self, camera_x, level):
        if not self.game.player.dead:
            self.angle = (self.angle + self.rotation_speed) % 360
            self.place()
            self.check_player_collision()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Enemy(pygame.sprite.Sprite):
    kill_points = 100
    no_push = False

    def __init__(self, game):
        super().__init__()
        self.game = game
        self.gravity = 0
        self.velocity_x = 0
        self.squished = False
        self.flipped = False
        self.on_ground = False

    def knock_out(self):
        self.kill()

    def collide_x(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.velocity_x > 0:
                    self.rect.right = block.left
                elif self.velocity_x < 0:
                    self.rect.left = block.right
                self.velocity_x = -self.velocity_x

    def collide_y(self, level):
        self.on_ground = False
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.gravity > 0:
                    self.rect.bottom = block.top
                    self.on_ground = True
                    self.gravity = 0

    def check_player_collision(self):
        game = self.game
        player = game.player
        if game.touches_player(self.rect):
            if player.gravity > 0 and -5 < player.rect.bottom - self.rect.top < 30:
                player.gravity = -10
                self.squished = True
                self.animation_index = 0
                game.chain_score(STOMP_CHAIN, player.stomp_chain, self.rect.centerx, self.rect.top)
                player.stomp_chain += 1
            elif player.invincible:
                game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                game.hurt_player()
        if self.rect.top > 600 or self.rect.right < game.camera_x - 100:
            self.kill()

    def collide_other_enemies(self):
        def can_collide(a, b):
            return a is not b and not b.flipped and not b.no_push and a.rect.colliderect(b.rect)
        hit = pygame.sprite.spritecollideany(self, self.game.enemies, can_collide)
        if hit:
            if self.velocity_x > 0:
                self.rect.right = hit.rect.left
                self.velocity_x = -self.velocity_x
            elif self.velocity_x < 0:
                self.rect.left = hit.rect.right
                self.velocity_x = -self.velocity_x
            if self.gravity > 0:
                self.rect.bottom = hit.rect.top
                self.gravity = 0

    def apply_gravity(self):
        self.gravity += 1
        self.rect.y += self.gravity


class Koomba(Enemy):
    def __init__(self, game, position, theme):
        super().__init__(game)
        self.theme = theme
        self.animation_index = 0
        self.dead_index = 0
        self.image = game.enemy_sprites["koomba"][theme]["walk"][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def update_squish(self):
        if self.squished:
            if self.dead_index == 0:
                self.image = self.game.enemy_sprites["koomba"][self.theme]["squished"]
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            self.dead_index += 1
            if self.dead_index > 10:
                self.kill()

    def knock_out(self):
        self.flipped = True
        self.gravity = -12
        self.image = pygame.transform.flip(self.image, False, True)

    def animate(self):
        self.animation_index += 0.1
        self.image = self.game.enemy_sprites["koomba"][self.theme]["walk"][int(self.animation_index) % 2]

    def move(self):
        self.velocity_x = 3 if self.velocity_x > 0 else -3

    def update(self, camera_x, level):
        if not self.game.player.dead:
            if self.flipped:
                self.apply_gravity()
                if self.rect.top > 600:
                    self.kill()
            else:
                self.update_squish()
                if not self.squished:
                    self.animate()
                    self.move()
                    self.rect.x += self.velocity_x
                    self.collide_x(level)
                    self.apply_gravity()
                    self.collide_y(level)
                    self.collide_other_enemies()
                    self.check_player_collision()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Koopo(Enemy):
    kill_points = 200
    shell_speed = 8

    def __init__(self, game, position, theme):
        super().__init__(game)
        self.theme = theme
        self.direction = "left"
        self.animation_index = 0
        self.shell_chain = 0
        self.kick_grace = 0
        self.image = game.enemy_sprites["koopo"][theme][self.direction][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def animate(self):
        self.animation_index += 0.1
        self.image = self.game.enemy_sprites["koopo"][self.theme][self.direction][int(self.animation_index) % 2]
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def move(self):
        if self.velocity_x > 0:
            self.direction = "right"
            self.velocity_x = 3
        else:
            self.direction = "left"
            self.velocity_x = -3

    def retreat_into_shell(self):
        if self.squished and self.animation_index <= 1.1:
            self.image = self.game.enemy_sprites["koopo"][self.theme]["shell"][int(self.animation_index)]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            self.animation_index += 0.15
            self.velocity_x = 0

    def shell_collision(self):
        game = self.game
        player = game.player
        if not self.squished:
            if self.rect.right < game.camera_x - 100:
                self.kill()
            return
        if self.rect.top > 600 or self.rect.right < game.camera_x - 1000:
            self.kill()
            return
        if self.kick_grace > 0:
            self.kick_grace -= 1
        elif game.touches_player(self.rect):
            stomping = player.gravity > 0 and -5 < player.rect.bottom - self.rect.top < 40
            if self.velocity_x == 0:
                player.gravity = -10
                self.shell_chain = 0
                game.add_score(POINTS["kick_shell"], self.rect.centerx, self.rect.top)
                self.velocity_x = self.shell_speed if player.rect.centerx < self.rect.centerx else -self.shell_speed
                self.kick_grace = 15
            elif stomping:
                player.gravity = -10
                self.velocity_x = 0
                self.kick_grace = 15
                game.chain_score(STOMP_CHAIN, player.stomp_chain, self.rect.centerx, self.rect.top)
                player.stomp_chain += 1
            elif player.invincible:
                game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
                return
            else:
                game.hurt_player()
        if self.velocity_x != 0:
            def can_hit(a, b):
                return a is not b and not b.flipped and not isinstance(b, Powser) and a.rect.colliderect(b.rect)
            hit = pygame.sprite.spritecollideany(self, game.enemies, can_hit)
            if hit:
                game.chain_score(SHELL_CHAIN, self.shell_chain, hit.rect.centerx, hit.rect.top)
                self.shell_chain += 1
                hit.knock_out()

    def update(self, camera_x, level):
        if not self.game.player.dead:
            if not self.squished:
                self.animate()
                self.move()
                self.collide_other_enemies()
                self.check_player_collision()
                if self.squished:
                    self.kick_grace = 15
            self.rect.x += self.velocity_x
            self.collide_x(level)
            self.apply_gravity()
            self.collide_y(level)
            self.retreat_into_shell()
            self.shell_collision()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Paratroopo(Koopo):
    #   "vertical"   (v) red one, flies up and down on the spot
    #   "hop"        (p) green one, walks left while hopping all the time
    #   "horizontal" (h) green one, flies left and right
    kill_points = 200
    hop_speed = 13
    fly_speed = 2
    fly_range_y = 80
    fly_range_x = 150

    def __init__(self, game, position, theme="ground", mode="vertical"):
        super().__init__(game, position, theme)
        self.mode = mode
        self.winged = True
        self.grace = 0
        self.direction = "left"
        self.animation_index = 0
        self.image = game.enemy_sprites["paratroopo"][theme][self.direction][0]
        self.rect = self.image.get_rect(midbottom=(position["x"] + 25, position["y"] + 40))
        self.no_push = mode != "hop"
        self.base_x = self.rect.centerx
        self.base_y = self.rect.centery
        self.offset = 0
        self.fly_direction = -1

    def animate(self):
        if self.winged:
            self.animation_index += 0.1
            self.image = self.game.enemy_sprites["paratroopo"][self.theme][self.direction][int(self.animation_index) % 2]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
        else:
            super().animate()

    def collide_y(self, level):
        self.on_ground = False
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                if self.gravity > 0:
                    self.rect.bottom = block.top
                    self.on_ground = True
                    self.gravity = 0
                elif self.gravity < 0:
                    self.rect.top = block.bottom
                    self.gravity = 0

    def lose_wings(self):
        self.winged = False
        self.no_push = False
        self.grace = 12
        self.gravity = 0
        self.velocity_x = -3 if self.direction == "left" else 3
        self.animation_index = 0
        self.image = self.game.enemy_sprites["koopo"][self.theme][self.direction][0]
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def fly_vertical(self):
        self.offset += self.fly_direction * self.fly_speed
        if abs(self.offset) >= self.fly_range_y:
            self.fly_direction = -self.fly_direction
        self.rect.centery = self.base_y + self.offset
        self.direction = "left" if self.game.player.rect.centerx < self.rect.centerx else "right"

    def fly_horizontal(self):
        self.offset += self.fly_direction * self.fly_speed
        if abs(self.offset) >= self.fly_range_x:
            self.fly_direction = -self.fly_direction
        self.rect.centerx = self.base_x + self.offset
        self.direction = "left" if self.fly_direction < 0 else "right"

    def hop(self, level):
        self.move()
        self.collide_other_enemies()
        self.rect.x += self.velocity_x
        self.collide_x(level)
        self.apply_gravity()
        self.collide_y(level)
        if self.on_ground:
            self.gravity = -self.hop_speed

    def check_player_collision(self):
        game = self.game
        player = game.player
        if self.grace > 0:
            self.grace -= 1
            return
        if not self.winged:
            super().check_player_collision()
            return
        if game.touches_player(self.rect):
            if player.gravity > 0 and -5 < player.rect.bottom - self.rect.top < 30:
                player.gravity = -10
                game.chain_score(STOMP_CHAIN, player.stomp_chain, self.rect.centerx, self.rect.top)
                player.stomp_chain += 1
                self.lose_wings()
            elif player.invincible:
                game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                game.hurt_player()
        if self.rect.top > 600 or self.rect.right < game.camera_x - 100:
            self.kill()

    def update(self, camera_x, level):
        if self.winged:
            if not self.game.player.dead:
                self.animate()
                if self.mode == "hop":
                    self.hop(level)
                elif self.mode == "horizontal":
                    self.fly_horizontal()
                else:
                    self.fly_vertical()
                self.check_player_collision()
            self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))
        else:
            super().update(camera_x, level)


class PiranhoPlant(Enemy):
    kill_points = 200
    no_push = True
    height = 60
    rise_speed = 2
    hidden_frames = 60
    up_frames = 50
    safe_distance = 100

    def __init__(self, game, position, theme="ground"):
        super().__init__(game)
        self.theme = theme
        self.animation_index = 0
        self.image = game.enemy_sprites["piranho"][theme][0]
        self.pipe_top = position["y"] + 40
        self.pipe_center = position["x"] + 50
        self.rect = pygame.Rect(self.pipe_center - 25, self.pipe_top, 50, self.height)
        self.state = "hidden"
        self.timer = self.hidden_frames

    def animate(self):
        self.animation_index += 0.1
        self.image = self.game.enemy_sprites["piranho"][self.theme][int(self.animation_index) % 2]

    def move(self):
        if self.state == "hidden":
            if self.timer > 0:
                self.timer -= 1
            elif abs(self.game.player.rect.centerx - self.pipe_center) >= self.safe_distance:
                self.state = "rising"
        elif self.state == "rising":
            self.rect.y -= self.rise_speed
            if self.rect.y <= self.pipe_top - self.height:
                self.rect.y = self.pipe_top - self.height
                self.state = "up"
                self.timer = self.up_frames
        elif self.state == "up":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "falling"
        elif self.state == "falling":
            self.rect.y += self.rise_speed
            if self.rect.y >= self.pipe_top:
                self.rect.y = self.pipe_top
                self.state = "hidden"
                self.timer = self.hidden_frames

    def check_player_collision(self):
        game = self.game
        if self.rect.right < game.camera_x - 100:
            self.kill()
            return
        if self.state == "hidden":
            return
        if game.touches_player(self.rect.inflate(-16, -4)):
            if game.player.invincible:
                game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                game.hurt_player()

    def update(self, camera_x, level):
        if not self.game.player.dead:
            self.animate()
            self.move()
            self.check_player_collision()
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.bottom - self.image.get_height()))


class PowserFlame(pygame.sprite.Sprite):
    speed = 4
    vertical_speed = 1

    def __init__(self, game, position, direction, target_y):
        super().__init__()
        self.game = game
        self.direction = direction
        self.target_y = target_y
        self.animation_index = 0
        self.velocity_x = -self.speed if direction == "left" else self.speed
        self.image = game.enemy_sprites["powser_flame"][direction][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def animate(self):
        self.animation_index += 0.2
        self.image = self.game.enemy_sprites["powser_flame"][self.direction][int(self.animation_index) % 2]

    def move(self):
        self.rect.x += self.velocity_x
        if self.rect.y < self.target_y:
            self.rect.y = min(self.rect.y + self.vertical_speed, self.target_y)
        elif self.rect.y > self.target_y:
            self.rect.y = max(self.rect.y - self.vertical_speed, self.target_y)

    def check_player_collision(self):
        if self.game.touches_player(self.rect.inflate(-8, -8)) and not self.game.player.invincible:
            self.game.hurt_player()

    def update(self, camera_x, level):
        if not self.game.player.dead:
            self.animate()
            self.move()
            self.check_player_collision()
            if self.rect.right < camera_x - 100 or self.rect.left > camera_x + 900:
                self.kill()
                return
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Powser(Enemy):
    kill_points = 5000
    no_push = True
    max_health = 5
    walk_speed = 1
    jump_power = 11
    breath_frames = 50
    flame_at_frame = 25
    activate_distance = 800
    hitbox_shrink = (-30, -10)

    def __init__(self, game, position, bridge_range):
        super().__init__(game)
        self.direction = "left"
        self.animation_index = 0
        self.health = self.max_health
        self.left_limit, self.right_limit = bridge_range
        self.velocity_x = -self.walk_speed
        self.breath_timer = 0
        self.fire_cooldown = random.randint(90, 180)
        self.jump_cooldown = random.randint(60, 150)
        self.turn_cooldown = random.randint(60, 120)
        self.falling = False
        self.image = game.enemy_sprites["powser"][self.direction][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def animate(self):
        self.animation_index += 0.1
        name = ("fire_" if self.breath_timer > 0 else "") + self.direction
        self.image = self.game.enemy_sprites["powser"][name][int(self.animation_index) % 2]
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def face_player(self):
        self.direction = "left" if self.game.player.rect.centerx < self.rect.centerx else "right"

    def walk(self):
        self.turn_cooldown -= 1
        if self.turn_cooldown <= 0:
            self.turn_cooldown = random.randint(60, 150)
            self.velocity_x = -self.velocity_x
        self.rect.x += self.velocity_x
        if self.rect.left <= self.left_limit:
            self.rect.left = self.left_limit
            self.velocity_x = self.walk_speed
        elif self.rect.right >= self.right_limit:
            self.rect.right = self.right_limit
            self.velocity_x = -self.walk_speed

    def spit_flame(self):
        if self.direction == "left":
            x = self.rect.left - self.game.enemy_sprites["powser_flame"]["left"][0].get_width()
        else:
            x = self.rect.right
        y = self.rect.top + 20
        target_y = self.rect.bottom - random.choice((30, 70, 110))
        self.game.powser_flames.add(PowserFlame(self.game, {"x": x, "y": y}, self.direction, target_y))
        self.game.sounds["fire"].play()

    def act(self):
        self.face_player()
        if self.breath_timer > 0:
            self.breath_timer -= 1
            if self.breath_timer == self.flame_at_frame:
                self.spit_flame()
        else:
            self.walk()
            self.fire_cooldown -= 1
            if self.fire_cooldown <= 0:
                self.breath_timer = self.breath_frames
                self.fire_cooldown = random.randint(120, 240)
            self.jump_cooldown -= 1
            if self.jump_cooldown <= 0:
                self.jump_cooldown = random.randint(90, 200)
                if self.on_ground:
                    self.gravity = -self.jump_power
        self.animate()
        self.check_player_collision()

    def fireball_hit(self):
        if self.flipped or self.falling:
            return
        self.health -= 1
        if self.health <= 0:
            self.game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
            self.knock_out()

    def knock_out(self):
        self.flipped = True
        self.gravity = -10
        self.image = pygame.transform.flip(self.image, False, True)
        self.game.sounds["kick_kill"].play()

    def fall_off_bridge(self):
        if self.flipped or self.falling:
            return
        self.falling = True
        self.gravity = 0
        self.breath_timer = 0
        self.game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
        self.game.sounds["powser_fall"].play()

    def check_player_collision(self):
        if self.game.touches_player(self.rect.inflate(*self.hitbox_shrink)):
            if self.game.player.invincible:
                self.game.add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                self.game.hurt_player()

    def update(self, camera_x, level):
        if not self.game.player.dead:
            if self.flipped or self.falling:
                self.apply_gravity()
                if self.rect.top > 600:
                    self.kill()
            else:
                if self.rect.left < camera_x + self.activate_distance:
                    self.act()
                self.apply_gravity()
                self.collide_y(level)
        self.game.screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


ENEMY_TILES = {
    "g": lambda game, position, theme: Koomba(game, position, theme),
    "t": lambda game, position, theme: Koopo(game, position, theme),
    "v": lambda game, position, theme: Paratroopo(game, position, theme, "vertical"),
    "p": lambda game, position, theme: Paratroopo(game, position, theme, "hop"),
    "h": lambda game, position, theme: Paratroopo(game, position, theme, "horizontal"),
    "q": lambda game, position, theme: PiranhoPlant(game, position, theme),
}


class Level:
    def __init__(self, game, level_name):
        self.game = game
        level_data = LEVELS[level_name]
        self.name = level_name
        self.castle = level_data["castle"]
        self.base_theme = level_data["theme"]
        self.theme = level_data["theme"]
        self.pipe_links = {pipe["entrance"]: pipe for pipe in level_data["pipes"]}
        self.layout = [list(row) for row in level_data["layout"].strip().split("\n")]
        self.pipe_labels = [self.pipe_label_position(pipe) for pipe in level_data["pipes"] if "label" in pipe]
        self.coin_pops = []
        self.flag = None
        self.flag_rect = None
        self.axe_rect = None
        self.prinsess_rect = None
        self.castle_column = 0
        self.flagpole_tiles = []
        self.solid_rects = []
        self.hidden_rects = []
        self.lava_rects = []
        self.bridge_tiles = []
        self.platforms = pygame.sprite.Group()
        self.fire_strings = pygame.sprite.Group()
        self.powser_spawn = None
        self.powser_range = None
        self.powser_spawned = False

        if any("o" in row for row in self.layout):
            self.flag = load_block_sprite(f"{BASE_DIR}/Other/Flag/actual_flag.png", (40, 30))
            self.flag = pygame.transform.flip(self.flag, True, False)

        self.create_platforms()

        for row_index, row in enumerate(self.layout):
            for col_index, tile in enumerate(row):
                x = col_index * TILE_WIDTH
                y = row_index * TILE_HEIGHT
                tile_rect = pygame.Rect(x, y, TILE_WIDTH, TILE_HEIGHT)
                if tile == "o":
                    self.flag_rect = self.flag.get_rect(midtop=(x + 5, y + 5))
                if tile in "Zo":
                    self.flagpole_tiles.append((x, y, tile))
                if tile == "W":
                    self.castle_column = col_index
                if tile == "A":
                    self.axe_rect = tile_rect
                if tile == "w":
                    self.prinsess_rect = game.enemy_sprites["prinses"].get_rect(midbottom=(x + TILE_WIDTH // 2, y + TILE_HEIGHT))
                if tile == "K":
                    self.bridge_tiles.append((col_index, row_index))
                if tile == "N":
                    self.lava_rects.append(tile_rect)
                if tile == "F":
                    self.fire_strings.add(FireString(game, {"x": x, "y": y}))
                if tile == "U":
                    self.hidden_rects.append(tile_rect)
                elif tile in SOLID_TILES:
                    self.solid_rects.append(tile_rect)

        if self.bridge_tiles:
            first_bridge_col = min(col for col, row in self.bridge_tiles)
            last_bridge_col = max(col for col, row in self.bridge_tiles)
            bridge_row = self.bridge_tiles[0][1]
            powser_width = game.enemy_sprites["powser"]["left"][0].get_width()
            powser_height = game.enemy_sprites["powser"]["left"][0].get_height()
            bridge_left = first_bridge_col * TILE_WIDTH
            bridge_right = (last_bridge_col + 1) * TILE_WIDTH
            self.powser_range = (bridge_left, bridge_right)
            self.powser_spawn = {"x": bridge_right - powser_width - TILE_WIDTH, "y": bridge_row * TILE_HEIGHT - powser_height}

        if self.castle == "small":
            self.castle_bottom = load_block_sprite(f"{BASE_DIR}/Other/castle_castle/castle_castle/small/layer2_bottom.png", (250, 120))
            self.castle_top = load_block_sprite(f"{BASE_DIR}/Other/castle_castle/castle_castle/small/layer1_top.png", (150, 80))
        if self.castle == "big":
            self.castle_bottom = load_block_sprite(f"{BASE_DIR}/Other/castle_castle/castle_castle/big/layer3_bottom.png", (420, 180))
            self.castle_mid = load_block_sprite(f"{BASE_DIR}/Other/castle_castle/castle_castle/big/layer2_middle.png", (250, 120))
            self.castle_top = load_block_sprite(f"{BASE_DIR}/Other/castle_castle/castle_castle/big/layer1_top.png", (150, 80))

    @property
    def sprite_theme(self):
        return THEMES[self.theme]["sprite_theme"]

    def tile_at(self, rect):
        return self.layout[rect.y // TILE_HEIGHT][rect.x // TILE_WIDTH]

    def pipe_label_position(self, pipe):
        column, row = pipe["entrance"]
        if pipe["type"] == "down":
            top = row * TILE_HEIGHT
            if row > 0 and self.layout[row - 1][column] == "q":
                top -= PiranhoPlant.height
        else:
            top = (row - 1) * TILE_HEIGHT
        return pipe["label"], column * TILE_WIDTH + TILE_WIDTH, top

    def draw_pipe_labels(self):
        for text, center_x, top in self.pipe_labels:
            image = self.game.pipe_label_image(text)
            self.game.screen.blit(image, image.get_rect(midbottom=(center_x - self.game.camera_x, top - 6)))

    def create_platforms(self):
        for row_index, row in enumerate(self.layout):
            for col_index, tile in enumerate(row):
                if tile not in LATERAL_PIPE_LEFT_NEIGHBOR:
                    continue
                is_pipe_part = col_index > 0 and row[col_index - 1] == LATERAL_PIPE_LEFT_NEIGHBOR[tile]
                if is_pipe_part:
                    continue
                position = {"x": col_index * TILE_WIDTH, "y": row_index * TILE_HEIGHT}
                self.platforms.add(Platform(self.game, position, tile == VERTICAL_PLATFORM_TILE))
                row[col_index] = "."

    def draw_coin_pops(self):
        game = self.game
        for coin in self.coin_pops[:]:
            coin["velocity_y"] += 0.9
            coin["y"] += coin["velocity_y"]
            coin["animation_index"] += 0.2
            image = game.items["coin"][int(coin["animation_index"]) % 4]
            game.screen.blit(image, (coin["x"] + 4 - game.camera_x, coin["y"]))
            if coin["velocity_y"] > 9:
                self.coin_pops.remove(coin)

    def display_level(self, layer):
        game = self.game
        camera_x = game.camera_x
        first_col = max(0, camera_x // TILE_WIDTH)
        last_col = first_col + game.screen_rect.width // TILE_WIDTH + 1
        for row_index, row in enumerate(self.layout):
            for col_index in range(first_col, min(last_col, len(row) - 1) + 1):
                tile = row[col_index]
                if tile in "Zo":
                    continue
                if (tile in BEHIND_PLAYER_TILES) != (layer == "back"):
                    continue
                sprite = game.blocks[self.theme].get(tile)
                if sprite is None:
                    continue
                game.screen.blit(sprite, (col_index * TILE_WIDTH - camera_x, row_index * TILE_HEIGHT))
        if layer == "back":
            if self.prinsess_rect:
                game.screen.blit(game.enemy_sprites["prinses"], (self.prinsess_rect.x - camera_x, self.prinsess_rect.y))
        elif self.flag_rect:
            game.screen.blit(self.flag, (self.flag_rect.x - camera_x, self.flag_rect.y))

    def spawn_enemies(self):
        camera_x = self.game.camera_x
        first_col = camera_x // TILE_WIDTH
        last_col = (camera_x + self.game.screen_rect.width) // TILE_WIDTH
        for row_index, row in enumerate(self.layout):
            for col_index in range(first_col, min(last_col, len(row) - 1) + 1):
                build_enemy = ENEMY_TILES.get(row[col_index])
                if build_enemy:
                    row[col_index] = "."
                    position = {"x": col_index * TILE_WIDTH, "y": row_index * TILE_HEIGHT}
                    self.game.enemies.add(build_enemy(self.game, position, self.sprite_theme))

    def spawn_powser(self):
        if self.powser_spawn is None or self.powser_spawned:
            return
        half_level = len(self.layout[0]) * TILE_WIDTH // 2
        if self.game.player.rect.centerx >= half_level:
            self.powser_spawned = True
            self.game.enemies.add(Powser(self.game, self.powser_spawn, self.powser_range))

    def break_brick(self, brick_x, brick_y):
        brick_sprite = self.game.blocks[self.theme]["B"]
        piece_width = brick_sprite.get_width() // 2
        piece_height = brick_sprite.get_height() // 2
        pieces = [
            (0, 0, -4, -14),
            (piece_width, 0, 4, -14),
            (0, piece_height, -3, -9),
            (piece_width, piece_height, 3, -9),
        ]
        for offset_x, offset_y, velocity_x, gravity in pieces:
            piece_image = brick_sprite.subsurface((offset_x, offset_y, piece_width, piece_height))
            self.game.brick_pieces.add(BrickPiece(self.game, piece_image, brick_x + offset_x, brick_y + offset_y, velocity_x, gravity))
        above_brick = pygame.Rect(brick_x, brick_y - 10, TILE_WIDTH, 10)
        for enemy in self.game.enemies:
            if isinstance(enemy, Koomba) and not enemy.squished and not enemy.flipped:
                if enemy.rect.colliderect(above_brick):
                    enemy.knock_out()

    def remove_bridge(self):
        self.solid_rects = [rect for rect in self.solid_rects if self.tile_at(rect) != "K"]
        for row in self.layout:
            for col_index, tile in enumerate(row):
                if tile == "K":
                    row[col_index] = "."
        self.game.powser_flames.empty()
        for enemy in self.game.enemies:
            if isinstance(enemy, Powser):
                enemy.fall_off_bridge()

    def update(self):
        game = self.game
        camera_x = game.camera_x
        self.draw_coin_pops()
        self.spawn_enemies()
        self.spawn_powser()
        game.enemies.update(camera_x, self)
        game.powser_flames.update(camera_x, self)
        game.power_ups.update(camera_x, self)
        game.starmen.update(camera_x, self)
        game.fireballs.update(camera_x, self)
        game.brick_pieces.update(camera_x, self)
        self.platforms.update(camera_x, self)
        self.display_level("front")
        self.draw_pipe_labels()
        self.fire_strings.update(camera_x, self)
        game.firework_sprites.update(camera_x, self)
        game.score_popups.update(camera_x, self)


def load_player_sprites():
    sprite_sets = {
        "normal": ("Normal", (38, 40), ["grab", "jump", "stand"]),
        "big": ("Big", (50, 80), ["grab", "jump", "stand"]),
        "powerup": ("PowerUp", (50, 80), ["attack", "grab", "jump", "stand"]),
    }
    sprites = {}
    for size, (folder, dimensions, states) in sprite_sets.items():
        prefix = f"player_{size}"
        base_path = f"{BASE_DIR}/Sprites/Player/{folder}"
        sprites[size] = {}
        for direction in ("left", "right"):
            direction_sprites = {}
            for state in states:
                direction_sprites[state] = load_item(f"{base_path}/{prefix}_{direction}_{state}.png", dimensions)
            if size != "normal":
                direction_sprites["crouch"] = load_item(f"{base_path}/{prefix}_{direction}_crouch.png", (50, 40))
            direction_sprites["walk"] = [
                load_item(f"{base_path}/{prefix}_{direction}_walk_frame{frame}.png", dimensions) for frame in (1, 2, 3)
            ]
            direction_sprites["turning"] = load_item(f"{base_path}/{prefix}_turning_{direction}.png", dimensions)
            sprites[size][direction] = direction_sprites
    sprites["normal"]["squished"] = load_item(f"{BASE_DIR}/Sprites/Player/Normal/player_squished.png", (38, 40))
    return sprites


class Player(pygame.sprite.Sprite):
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.sprites = load_player_sprites()

        self.size = "normal"
        self.state = "stand"
        self.direction = "right"
        self.animation_index = 0
        self.transformation_timer = 0

        self.image = self.sprites[self.size][self.direction][self.state]
        self.rect = self.image.get_rect(midbottom=(80, 180))
        self.gravity = 0
        self.velocity_x = 0
        self.dead = False
        self.lives = 3
        self.transformation = None

        self.pipe_state = None
        self.pipe_timer = 0
        self.pipe_destination = None
        self.pipe_exit_top = 0
        self.return_pipe = None
        self.return_theme = None
        self.camera_locked = False

        self.flag_state = None
        self.flag_timer = 0
        self.pole_x = 0
        self.pole_bottom = 0
        self.flag_popup = None
        self.flag_start_bottom = 0
        self.fireworks = 0

        self.stomp_chain = 0
        self.attack_timer = 0
        self.fire_button_held = False
        self.damage_timer = 0
        self.damage_invincible = False
        self.death_sound_played = False
        self.invincible = False
        self.on_ground = False
        self.riding_platform = None

    def shoot_fireball(self):
        game = self.game
        fireball_width = game.items["fireball"].get_width()
        if self.direction == "right":
            fireball_x = self.rect.right
        else:
            fireball_x = self.rect.left - fireball_width
        game.fireballs.add(Fireball(game, {"x": fireball_x, "y": self.rect.top + 30}, self.direction, self.velocity_x))
        game.sounds["fireball"].play()
        self.attack_timer = 8

    def player_input(self):
        keys = pygame.key.get_pressed()
        run_pressed = keys[pygame.K_RSHIFT] or keys[pygame.K_LSHIFT]

        if run_pressed and not self.fire_button_held and self.size == "powerup" and not keys[pygame.K_DOWN]:
            if len(self.game.fireballs) < Fireball.max_on_screen:
                self.shoot_fireball()
        self.fire_button_held = run_pressed

        if keys[pygame.K_DOWN] and self.size != "normal" and self.on_ground:
            self.state = "crouch"
            self.image = self.sprites[self.size][self.direction][self.state]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            return

        if self.state == "crouch":
            self.state = "stand"
            self.image = self.sprites[self.size][self.direction]["stand"]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

        if self.on_ground:
            self.state = "stand"

        if keys[pygame.K_UP] and self.on_ground:
            self.gravity -= 20
            self.game.sounds["small_jump"].play()
        elif self.gravity < 0 and not keys[pygame.K_UP]:
            self.gravity += 1

        if keys[pygame.K_RIGHT] and keys[pygame.K_LEFT]:
            pass
        elif keys[pygame.K_RIGHT]:
            self.direction = "right"
            if self.velocity_x >= 0:
                if self.on_ground:
                    self.state = "walk"
                self.velocity_x += 0.8
                if run_pressed:
                    self.velocity_x += 0.3
                    self.velocity_x = min(self.velocity_x, 12)
                else:
                    self.velocity_x = min(self.velocity_x, 10)
            else:
                if self.on_ground:
                    self.state = "turning"
                self.velocity_x += 0.15
        elif keys[pygame.K_LEFT]:
            self.direction = "left"
            if self.velocity_x <= 0:
                if self.on_ground:
                    self.state = "walk"
                self.velocity_x -= 0.8
                if run_pressed:
                    self.velocity_x -= 0.3
                    self.velocity_x = max(self.velocity_x, -12)
                else:
                    self.velocity_x = max(self.velocity_x, -10)
            else:
                if self.on_ground:
                    self.state = "turning"
                self.velocity_x -= 0.15

        if self.attack_timer > 0:
            self.attack_timer -= 1
            if self.size == "powerup" and self.on_ground:
                self.state = "attack"

    def death(self):
        if self.rect.top >= 540 and not self.death_sound_played and self.pipe_state is None:
            self.size = "normal"
            self.dead = True
        if self.dead and not self.death_sound_played:
            self.size = "normal"
            self.gravity = -15
            self.game.sounds["death"].play()
            self.game.music_manager.stop()
            self.death_sound_played = True
            self.image = self.sprites[self.size]["squished"]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def animate_transformation(self):
        if self.transformation is None:
            return
        game = self.game
        blank_size = (50, 40) if self.size == "normal" else (50, 80)
        if self.transformation == "invincible":
            self.transformation_timer += 1
            if self.transformation_timer <= 500:
                if self.transformation_timer % 10 > 5:
                    self.image = pygame.Surface(blank_size, pygame.SRCALPHA)
            elif 500 < self.transformation_timer < 700:
                if self.transformation_timer % 24 > 12:
                    self.image = pygame.Surface(blank_size, pygame.SRCALPHA)
            elif self.transformation_timer >= 700:
                self.transformation_timer = 0
                self.transformation = None
                self.invincible = False
                if game.music_manager.current_track_name != "course_clear":
                    game.music_manager.play(game.current_music)
        elif self.transformation == "small_inv":
            self.transformation_timer += 1
            if self.transformation_timer % 10 > 5:
                if self.size == "normal":
                    self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
            if self.transformation_timer > 120:
                self.transformation = None
                self.transformation_timer = 0
        elif self.transformation == "big":
            self.transformation_timer += 0.1
            if int(self.transformation_timer) % 2 == 0:
                self.image = pygame.Surface((50, 80), pygame.SRCALPHA)
            if self.transformation_timer >= 5:
                self.transformation_timer = 0
                self.transformation = None
        elif self.transformation == "fire":
            self.transformation_timer += 0.1
            self.size = "powerup" if int(self.transformation_timer) % 2 == 1 else "big"
            if self.transformation_timer >= 5:
                self.size = "powerup"
                self.transformation_timer = 0
                self.transformation = None

    def animate(self):
        if self.state not in self.sprites[self.size][self.direction]:
            self.state = "stand"
        if self.state == "walk":
            increment = min(0.20, 0.05 + (0.01 * abs(self.velocity_x)))
            self.animation_index += increment
            if self.animation_index >= 3:
                self.animation_index = 0
            self.image = self.sprites[self.size][self.direction][self.state][int(self.animation_index)]
        else:
            self.image = self.sprites[self.size][self.direction][self.state]
            self.animation_index = 0

    def update_damage_invincibility(self):
        if self.damage_invincible:
            self.damage_timer += 1
            if self.damage_timer > 120:
                self.damage_invincible = False
                self.damage_timer = 0

    def start_pipe(self, direction, destination):
        self.pipe_state = direction
        self.pipe_destination = destination
        self.pipe_timer = 0
        self.velocity_x = 0
        self.gravity = 0
        self.riding_platform = None
        self.state = "stand" if direction == "down" else "walk"
        if direction == "lateral":
            self.direction = "right"
        self.game.sounds["pipe"].play()
        self.game.music_manager.stop()

    def try_enter_down_pipe(self, level, block, tile):
        left_column = block.x // TILE_WIDTH - (1 if tile == ")" else 0)
        pipe = level.pipe_links.get((left_column, block.y // TILE_HEIGHT))
        if pipe and pipe["type"] == "down":
            mouth_left = left_column * TILE_WIDTH
            if mouth_left + 15 <= self.rect.centerx <= mouth_left + 85:
                self.return_pipe = (left_column, block.y // TILE_HEIGHT)
                self.return_theme = level.theme
                self.start_pipe("down", pipe["destination"])

    def try_enter_lateral_pipe(self, level, block, tile):
        row = block.y // TILE_HEIGHT + (1 if tile == ":" else 0)
        pipe = level.pipe_links.get((block.x // TILE_WIDTH, row))
        if pipe and pipe["type"] == "lateral" and self.on_ground:
            self.start_pipe("lateral", pipe["destination"])
            return True
        return False

    def update_pipe(self, level):
        if self.pipe_state == "emerge":
            self.rect.y -= PIPE_SPEED
            if self.rect.bottom <= self.pipe_exit_top:
                self.rect.bottom = self.pipe_exit_top
                self.pipe_state = None
            return
        if self.pipe_state == "down":
            self.rect.y += PIPE_SPEED
        else:
            self.rect.x += PIPE_SPEED
        self.animate()
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
        self.pipe_timer += 1
        if self.pipe_timer >= PIPE_TRAVEL_FRAMES:
            self.arrive_from_pipe(level)

    def arrive_from_pipe(self, level):
        game = self.game
        destination = self.pipe_destination
        if "level" in destination:
            game.load_level(destination["level"])
            return
        theme_name = self.return_theme if destination["theme"] == "return" else destination["theme"]
        theme = THEMES[theme_name]
        level.theme = theme_name
        game.sky.fill(theme["sky_color"])
        game.current_music = theme["music"]
        game.music_manager.play("invincibility" if self.invincible else game.current_music)
        game.enemies.empty()
        game.fireballs.empty()
        self.camera_locked = destination.get("lock_camera", False)
        self.direction = "right"
        self.state = "stand"
        self.image = self.sprites[self.size]["right"]["stand"]
        self.velocity_x = 0
        self.gravity = 0
        self.on_ground = False
        if "emerge_from" in destination:
            column, row = self.return_pipe if destination["emerge_from"] == "return" else destination["emerge_from"]
            self.rect = self.image.get_rect(midtop=(column * TILE_WIDTH + TILE_WIDTH, row * TILE_HEIGHT))
            self.pipe_exit_top = row * TILE_HEIGHT
            self.pipe_state = "emerge"
            game.camera_x = destination.get("camera_x", max(0, self.rect.centerx - 400))
        else:
            self.rect = self.image.get_rect(midbottom=destination["spawn"])
            self.pipe_state = None
            game.camera_x = destination.get("camera_x", max(0, self.rect.centerx - 400))

    def collide_x(self, level):
        for block in level.solid_rects:
            if self.rect.colliderect(block):
                tile = level.tile_at(block)
                if self.velocity_x > 0:
                    if tile in ":;" and self.try_enter_lateral_pipe(level, block, tile):
                        return
                    self.rect.right = block.left
                elif self.velocity_x < 0:
                    self.rect.left = block.right
                self.velocity_x = 0

    def update_coin_brick_timer(self, level):
        game = self.game
        if game.hit_coin_brick:
            game.coin_brick_timer += 1
            if game.coin_brick_timer >= 240:
                game.hit_coin_brick = False
                game.coin_brick_timer = 0
                for block_x, block_y in game.coin_bricks:
                    level.layout[block_y // TILE_HEIGHT][block_x // TILE_WIDTH] = "D"
                game.coin_bricks.clear()

    def coin_collect(self, level):
        # col = self.rect.centerx // 50
        # row = self.rect.centery // 40
        # if 0 <= row < len(level.level_layout) and 0 <= col < len(level.level_layout[row]):
        layout = level.layout
        first_col = max(0, self.rect.left // TILE_WIDTH)
        last_col = (self.rect.right - 1) // TILE_WIDTH
        first_row = max(0, self.rect.top // TILE_HEIGHT)
        last_row = min(len(layout) - 1, (self.rect.bottom - 1) // TILE_HEIGHT)
        for row in range(first_row, last_row + 1):
            for col in range(first_col, min(last_col, len(layout[row]) - 1) + 1):
                if layout[row][col] == "*":
                    layout[row][col] = "."
                    self.game.collect_coin()
                    self.game.sounds["coin"].play()

    def hit_block_from_below(self, level, block, tile):
        game = self.game
        column = block.x // TILE_WIDTH
        row = block.y // TILE_HEIGHT
        position = {"x": block.x, "y": block.y}
        if tile in "?MU":
            level.layout[row][column] = "D"
            if tile == "U":
                level.hidden_rects.remove(block)
                level.solid_rects.append(block)
                game.power_ups.add(PowerUp(game, "one_up", level.sprite_theme, position))
                game.sounds["item"].play()
            elif tile == "?":
                game.sounds["coin"].play()
                level.coin_pops.append({"x": block.x + 13, "y": block.y - 40, "velocity_y": -12, "animation_index": 0.0})
                game.collect_coin(block.centerx, block.top)
            else:
                kind = "fire_flower" if self.size in BIG_SIZES else "mushroom"
                game.sounds["item"].play()
                game.power_ups.add(PowerUp(game, kind, level.sprite_theme, position))
        elif tile == "S":
            level.layout[row][column] = "D"
            game.starmen.add(Starman(game, position))
            game.sounds["item"].play()
        elif tile == "B" and self.size in BIG_SIZES:
            level.layout[row][column] = "."
            level.solid_rects.remove(block)
            level.break_brick(block.x, block.y)
            game.add_score(POINTS["brick"], 0, 0, popup=False)
            game.sounds["brick"].play()
        elif tile == "C" and game.coin_brick_timer < 240:
            game.hit_coin_brick = True
            game.sounds["coin"].play()
            level.coin_pops.append({"x": block.x + 13, "y": block.y - 40, "velocity_y": -12, "animation_index": 0.0})
            game.collect_coin(block.centerx, block.top)
            game.coin_bricks.append([block.x, block.y])

    def collide_platforms(self, level):
        if self.gravity <= 0:
            return
        previous_bottom = self.rect.bottom - self.gravity
        for platform in level.platforms:
            came_from_above = previous_bottom <= platform.rect.top + Platform.speed
            if self.rect.colliderect(platform.rect) and came_from_above:
                self.rect.bottom = platform.rect.top
                self.gravity = 0
                self.on_ground = True
                self.riding_platform = platform
                return

    def collide_y(self, level):
        self.on_ground = False
        self.riding_platform = None
        keys = pygame.key.get_pressed()
        for block in list(level.solid_rects) + list(level.hidden_rects):
            if self.rect.colliderect(block):
                tile = level.tile_at(block)
                if tile == "U" and not (self.gravity < 0 and self.rect.top > block.centery):
                    continue
                if self.gravity > 0:
                    self.rect.bottom = block.top
                    self.on_ground = True
                    if tile in "()" and keys[pygame.K_DOWN]:
                        self.try_enter_down_pipe(level, block, tile)
                elif self.gravity < 0:
                    self.rect.top = block.bottom
                    self.hit_block_from_below(level, block, tile)
                self.gravity = 0
        self.collide_platforms(level)

    def check_lava(self, level):
        hitbox = self.rect.inflate(-10, -10)
        for lava in level.lava_rects:
            if hitbox.colliderect(lava):
                self.dead = True
                return

    def check_axe(self, level):
        if level.axe_rect and self.rect.colliderect(level.axe_rect):
            level.layout[level.axe_rect.y // TILE_HEIGHT][level.axe_rect.x // TILE_WIDTH] = "."
            level.axe_rect = None
            level.remove_bridge()
            self.flag_state = "axe"
            self.flag_timer = 0
            self.velocity_x = 0
            self.gravity = max(self.gravity, 0)
            self.fireworks = 0
            self.invincible = False
            self.transformation = None
            self.game.music_manager.stop()
            self.game.music_manager.play("world_clear", 0)

    def move_camera(self):
        game = self.game
        if self.rect.centerx - game.camera_x > 400 and not self.camera_locked:
            game.camera_x = self.rect.centerx - 400

    def apply_friction(self):
        deceleration = 0.3 if self.state == "crouch" else 0.5
        if self.velocity_x >= deceleration:
            self.velocity_x -= deceleration
        elif self.velocity_x <= -deceleration:
            self.velocity_x += deceleration
        else:
            self.velocity_x = 0

    def apply_gravity(self):
        self.gravity += 1
        self.rect.y += self.gravity

    def flag_pole_check(self, level):
        game = self.game
        layout = level.layout
        col = self.rect.centerx // TILE_WIDTH
        row = self.rect.centery // TILE_HEIGHT
        if 0 <= row < len(layout) and 0 <= col < len(layout[row]):
            if layout[row][col] in "Zo":
                rows = [r for r in range(len(layout)) if col < len(layout[r]) and layout[r][col] in "Zo"]
                self.pole_x = col * TILE_WIDTH + 25
                self.pole_bottom = (max(rows) + 1) * TILE_HEIGHT

                points = flag_points(self.pole_bottom - self.rect.bottom)
                game.add_score(points, 0, 0, popup=False)
                self.flag_start_bottom = level.flag_rect.bottom
                self.flag_popup = ScorePopup(game, points, self.pole_x + 55, self.pole_bottom, rise=None)
                game.score_popups.add(self.flag_popup)
                self.fireworks = game.time % 10 if game.time % 10 in (1, 3, 6) else 0

                self.flag_state = "slide"
                self.velocity_x = 0
                self.gravity = 0
                self.invincible = False
                self.transformation = None
                self.transformation_timer = 0
                self.direction = "right"
                self.state = "grab"
                self.image = self.sprites[self.size]["right"]["grab"]
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
                self.rect.right = self.pole_x + 5

                game.music_manager.stop()
                game.sounds["flagpole"].play()

    def flag_cutscene(self, level):
        game = self.game
        if self.flag_state == "slide":
            self.rect.bottom = min(self.rect.bottom + 4, self.pole_bottom)
            level.flag_rect.bottom = min(level.flag_rect.bottom + 4, self.pole_bottom)
            travel = level.flag_rect.bottom - self.flag_start_bottom
            self.flag_popup.rect.bottom = self.pole_bottom - travel
            if self.rect.bottom >= self.pole_bottom and level.flag_rect.bottom >= self.pole_bottom:
                self.flag_state = "off"
                self.flag_timer = 0

        elif self.flag_state == "off":
            self.flag_timer += 1
            if self.flag_timer == 20:
                self.direction = "left"
                self.image = self.sprites[self.size]["left"]["grab"]
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
                self.rect.left = self.pole_x - 5
            elif self.flag_timer == 40:
                game.music_manager.play("course_clear", 0)
                self.direction = "right"
                self.velocity_x = 4
                self.gravity = 0
                self.flag_state = "walk"
                self.flag_popup.kill()

        elif self.flag_state == "walk":
            self.rect.x += 4
            self.apply_gravity()
            self.collide_y(level)
            self.state = "walk" if self.on_ground else "jump"
            self.animate()
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            self.move_camera()
            if self.rect.centerx >= level.castle_column * TILE_WIDTH + level.castle_bottom.get_width() // 2:
                self.flag_state = "done"
                self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

            if self.rect.top > 540:
                self.flag_state = "done"
                self.image = pygame.Surface((1, 1), pygame.SRCALPHA)
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

        elif self.flag_state == "axe":
            self.flag_timer += 1
            self.apply_gravity()
            self.collide_y(level)
            self.state = "stand" if self.on_ground else "jump"
            self.animate()
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            if self.flag_timer >= AXE_PAUSE_FRAMES:
                self.flag_timer = 0
                self.direction = "right"
                self.velocity_x = 4
                self.flag_state = "axe_walk"

        elif self.flag_state == "axe_walk":
            self.rect.x += 4
            self.apply_gravity()
            self.collide_y(level)
            self.state = "walk" if self.on_ground else "jump"
            self.animate()
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            self.move_camera()
            if self.on_ground and (level.prinsess_rect is None or self.rect.right >= level.prinsess_rect.left - PRINSESS_STOP_GAP):
                self.velocity_x = 0
                self.state = "stand"
                self.animate()
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
                self.flag_state = "prinsess"

    def update(self, level):
        if self.flag_state is not None:
            self.flag_cutscene(level)
            return
        if not self.dead:
            if self.pipe_state:
                self.update_pipe(level)
            else:
                self.player_input()

                self.rect.x += self.velocity_x
                self.collide_x(level)

                if not self.pipe_state:
                    self.apply_gravity()
                    self.collide_y(level)
                    self.apply_friction()
                    if not self.on_ground:
                        self.state = "jump"
                    elif self.state == "jump":
                        self.state = "stand"
                    if self.on_ground:
                        self.stomp_chain = 0

                    self.coin_collect(level)
                    self.update_coin_brick_timer(level)
                    self.animate()
                    self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
                    self.update_damage_invincibility()
                    self.animate_transformation()
                    self.move_camera()
                    self.flag_pole_check(level)
                    self.check_lava(level)
                    self.check_axe(level)
        else:
            self.apply_gravity()
        self.death()
        if self.rect.left < self.game.camera_x:
            self.rect.left = self.game.camera_x


class MusicManager:
    def __init__(self, game):
        self.game = game
        music_folder = f"{BASE_DIR}/Audio/music"
        self.tracks = {
            "ground": f"{music_folder}/01. Ground BGM.mp3",
            "ground_hurry": f"{music_folder}/03. Ground BGM (Hurry Up!).mp3",
            "underground": f"{music_folder}/06. Underground BGM.mp3",
            "underground_hurry": f"{music_folder}/07. Underground BGM (Hurry Up!).mp3",
            "underwater": f"{music_folder}/12. Underwater BGM.mp3",
            "underwater_hurry": f"{music_folder}/13. Underwater BGM (Hurry Up!).mp3",
            "castle": f"{music_folder}/14. Castle BGM.mp3",
            "castle_hurry": f"{music_folder}/15. Castle BGM (Hurry Up!).mp3",
            "invincibility": f"{music_folder}/08. Invincibility BGM.mp3",
            "invincibility_hurry": f"{music_folder}/09. Invincibility BGM (Hurry Up!).mp3",
            "scene_change": f"{music_folder}/05. Scene Change.mp3",
            "course_clear": f"{music_folder}/04. Course Clear.mp3",
            "world_clear": f"{music_folder}/16. World Clear.mp3",
            "ending": f"{music_folder}/17. Ending.mp3",
            "ending_lost_levels": f"{music_folder}/18. Ending (The Lost Levels).mp3",
            "player_name_entry": f"{music_folder}/19. Name Entry.mp3",
        }
        self.current_track_name = None

    def play(self, track_name, loops=-1):
        if track_name not in self.tracks:
            return
        key = track_name + self.game.hurry_suffix
        if key not in self.tracks:
            key = track_name
        if self.current_track_name != key:
            pygame.mixer.music.load(self.tracks[key])
            pygame.mixer.music.play(loops=loops)
            self.current_track_name = key

    def stop(self):
        pygame.mixer.music.stop()
        self.current_track_name = None


layout_level1_1 = r"""            
......................................................................................................................................................................................................................................................
......................................................................................................................................................................................................o...............................B...BBBBBBB....{
......................................................................................................................................................................................................Z...............................B..............{
.................................................................................g.g.........................................................................................................=........Z...............................B..............{
......................?.........................................................BBBBBBBB...BBB?..............M...........BBB....B??B........................................................==........Z...............................B....*****.....{
...........................................................................................................................................................................................===........Z...............................B..............{
..........................................................................................................................................................................................====........Z...............................B...*******....{
.........................................................................................................................................................................................=====........Z...............................B..............{
................?...BMB?B.....................[].........().....U............BMB..............C.....BS....?..?..?.....B..........BB......=..=..........==..=............BB?B............======........Z...............................B...*******....{
......................................[]......{}.........{}.............................................................................==..==........===..==..........................=======........Z...............................B...BBBBBBB....{
............................[]........{}......{}.........{}............................................................................===..===......====..===.....[]..............[].========........Z...............................B...BBBBBBB..:-/
.....................g......{}........{}...g..{}...g.g...{}.......................................gg.......t.......gg......gg....gg...====..====....=====..====....{}.........gg...{}=========........=......W........................B...BBBBBBB..;_|
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX..XXXXXXXXXXXXXXX...XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX..XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX..XXXXXXXXXXXXXXX...XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX..XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
"""

layout_level1_2 = r"""
.....................................................................................................................................................................................................................................................................................
....................B.....BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB........................BBBBBBBB{}BBBBBBBBBBBBBBBBB...BB.............................o..................B..BBBBBBBBBBBB{
....................B......................................................BB..BBBBBB..BBBB......BBBB........................................................................................{}BBBBBBB.............BB.............................Z..................B..BBBBBBBBBBBB{
....................B......................................................BB..BBBBBB..BBBB...g..BBBB........................................................................................{}BBBBBBB.............BB.............................Z..................B..BBBBBBBBBBBB{
....................B........................................****.......BBB........BB...B....BBB...........******............................................................................{}BBBBBBB.............BB..................==.........Z..................B..BBBBBBBBBBBB{
....................B...................................................BBB........BB...B....BBB.............................................................................................{}BBBBBBB.............BB.................===.........Z..................B............BB{
....................B......................................B.BBBB.S.....BBB........BB...B....BBB...........BBBBBB............................................................................{}BBBBBBB.............BB................====.........Z..................B............BB{
....................B............................B.........B*B..B*B.....BBB....****BB...B*B..BBB...g.g.....BBBBBB.................q..........................g..-.......BBBBBB.-...........:-/}BBBBBBB.............BB...............=====.........Z..................B...********.BB{
............[]......B.........M????........=.=.............BBB..BBB.....BBBBB..BBBBBB...BBB..BBB..BBBB......................q.....[]........................g==............................;_|}BBBBBBB.............BB..............======.........Z..................B..BBBBBBBBBBBB{
............{}......B....................=.=.=.=...=......................BBB...............................................()....{}...........BB...........===......................BBBBBBBBBBBBBBBBB.()..()..()..BB.........q...=======.........Z..................B............BB{
..........:-/}......B..................=.=.=.=.=...=.=....................BBB...............................................{}....{}....().....BB..........====......................BBBBBBBBBBBBBBBBB.{}..{}..{}..BB.........().========.........Z..................B............:-/
..........;_|}......B............gg..=.=.=.=.=.=.g.=.=..........t.t......t......g..g...............................g.g.g....{}....{}....{}.....BB.........=====...........p..........BBBBBBBBBBBBBBBBB.{}..{}..{}..BB.........{}=========.........=.....W............B..*********.;_|
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX...XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX..XX..XXXXXXXXXXXX.......XXXXXXXX.......XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX...XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX..XX..XXXXXXXXXXXX.......XXXXXXXX.......XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
"""

layout_level1_3 = r"""
..............................................................................................................................................................................
.....................................**.................................................................................................................o.....................
..........................................g.g...........................................................................................................Z.....................
...........................***k.........LLLLLLL.............****.............................**..**.....................................................Z.....................
..........................LLLLL..........TTTTT..............LLLL................g....**.................................**....................==........Z.....................
...........................TTT...........TTTTT....**.........TT.............LLLLLL..........................k.................................==........Z.....................
...........................TTT...........TTTTT...............TT..............TTTT...._......._..........LLLLLLLL..v................_........====........Z.....................
...........................TTT.....LLLLL.TTTTT.........-.....TT..............TTTT........................TTTTTT.............................====........Z.....................
........................LLLLLLLL....TTT..TTTTT...............TT.......LLL.v..TTTT........................TTTTTT.....LLLL..LLLL............======........Z.....................
.........................TTTTTT.....TTT..TTTTT.............M.TT........T.....TTTT........................TTTTTT......TT....TT.............======........Z.....................
.........................TTTTTT..*..TTT..TTTTT...............TT........T.....TTTT.................LLLL...TTTTTT......TT....TT.............======........Z.....................
..................LLLL...TTTTTT.LLL.TTT..TTTTT...............TT........T.....TTTT..................TT....TTTTTT..***.TT....TT........k....======........=......W..............
XXXXXXXXXXXXXXXX...TT....TTTTTT..T..TTT..TTTTT....LLLL.....LLLLL.LLLLL.T.....TTTT..................TT....TTTTTT..LLL.TT....TT....XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
XXXXXXXXXXXXXXXX...TT....TTTTTT..T..TTT..TTTTT.....TT.......TTT...TTT..T.....TTTT..................TT....TTTTTT...T..TT....TT....XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
"""

layout_level1_4 = r"""
.....................................................................................................................................................................
QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ
QQQQQQQQQQQQQQQQQQQQQQQQ.............QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ........Q.......Q........QQQQQQQ...................QQQQQ.............QQ................
QQQQQQQQQQQQQQQQQQQQQQQQ.............QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ........F.......F........QQQQQQQ...................QQQQQ.............QQ................
.......................Q.............QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ.....................................................................QQ................
.......................F......?......F...........F..........F......F.................................................................................................
QQQ..................................................................................................................................................................
QQQQ.............................................................................................................................................A...................
QQQQQ..............................QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ....F.......F.......F.............................................QQQ..................
QQQQQQQQQQQQQ..QQQQQQQQQQQ...QDQ...QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ............QQQQ...QQQQQKKKKKKKKKKKKKQQQ..................
QQQQQQQQQQQQQ..QQQQQQQQQQQ...QQQ...QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ............QQQQ...QQQQQ.............QQQ..................
QQQQQQQQQQQQQ..QQQQQQQQQQQ...QQQ...QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ............QQQQ...QQQQQ.............QQQ..........w.......
QQQQQQQQQQQQQ..QQQQQQQQQQQ...QQQ...QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ.............QQQQQQQQQQQQQQQQQQQQQ
QQQQQQQQQQQQQ..QQQQQQQQQQQ...QQQ...QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ.............QQQQQQQQQQQQQQQQQQQQQ
"""

PIPES_1_1 = [
    {"entrance": (57, 8), "type": "down", "destination": {"theme": "underground", "spawn": (11600, 120), "camera_x": 11500, "lock_camera": True}},
    {"entrance": (243, 11), "type": "lateral", "destination": {"theme": "return", "emerge_from": "return"}},
]

COIN_ROOM_1_2 = {"theme": "underground", "spawn": (13125, 120), "camera_x": 13050, "lock_camera": True}
WARP_ROOM_1_2 = {"theme": "underground", "spawn": (9925, 160), "camera_x": 9850, "lock_camera": True}
PIPES_1_2 = [
    {"entrance": (10, 11), "type": "lateral", "destination": {"theme": "underground", "spawn": (1125, 120), "camera_x": 1000}},
    {"entrance": (187, 8), "type": "lateral", "destination": {"theme": "ground", "emerge_from": (222, 10)}},
    {"entrance": (124, 9), "type": "down", "destination": WARP_ROOM_1_2},
    {"entrance": (136, 10), "type": "down", "destination": COIN_ROOM_1_2},
    {"entrance": (222, 10), "type": "down", "destination": COIN_ROOM_1_2},
    {"entrance": (274, 11), "type": "lateral", "destination": {"theme": "return", "emerge_from": "return"}},
    {"entrance": (199, 9), "type": "down", "label": "1-3", "destination": {"level": "1-3"}},
    {"entrance": (203, 9), "type": "down", "label": "1-4", "destination": {"level": "1-4"}},
    {"entrance": (207, 9), "type": "down", "label": "1-4", "destination": {"level": "1-4"}},
]

PIPES_1_3 = []
PIPES_1_4 = []

LEVELS = {
    "1-1": {"layout": layout_level1_1, "castle": "small", "theme": "ground", "start_position": (80, 180), "pipes": PIPES_1_1},
    "1-2": {"layout": layout_level1_2, "castle": "small", "theme": "ground", "start_position": (80, 180), "pipes": PIPES_1_2},
    "1-3": {"layout": layout_level1_3, "castle": "big", "theme": "ground", "start_position": (80, 180), "pipes": PIPES_1_3},
    "1-4": {"layout": layout_level1_4, "castle": None, "theme": "castle", "start_position": (80, 240), "pipes": PIPES_1_4},
}

NEXT_LEVEL = {
    "1-1": "1-2",
    "1-2": "1-3",
    "1-3": "1-4",
    "1-4": None,
}

FIRST_LEVEL_NAME = "1-1"

SOUND_FILES = {
    "one_up": "sound1.wav",
    "beep": "sound2.wav",
    "firework": "sound3.wav",
    "powser_fall": "sound4.wav",
    "brick": "sound5.wav",
    "bump": "sound6.wav",
    "coin": "sound7.wav",
    "death": "sound8.wav",
    "fire": "sound9.wav",
    "fireball": "sound10.wav",
    "flagpole": "sound11.wav",
    "game_over": "sound12.wav",
    "hurry_up": "sound13.wav",
    "item": "sound14.wav",
    "jump": "sound15.wav",
    "small_jump": "sound16.wav",
    "kick_kill": "sound17.wav",
    "pause": "sound18.wav",
    "pipe": "sound19.wav",
    "power_up": "sound20.wav",
    "stomp": "sound21.wav",
    "vine": "sound22.wav",
}


def load_items():
    base = f"{BASE_DIR}/Items"
    return {
        "mushroom": {
            "super": load_item(f"{base}/Mushroom/super.png", (50, 40)),
            "1up": load_item(f"{base}/Mushroom/1up.png", (50, 40)),
        },
        "flower": {
            "ground": [
                load_item(f"{base}/Flower/Ground/flower1.png", (50, 40)),
                load_item(f"{base}/Flower/Ground/flower2.png", (50, 40)),
                load_item(f"{base}/Flower/Ground/flower3.png", (50, 40)),
                load_item(f"{base}/Flower/Ground/flower4.png", (50, 40)),
            ],
            "underground": [
                load_item(f"{base}/Flower/Underground/flow1.png", (50, 40)),
                load_item(f"{base}/Flower/Underground/flow2.png", (50, 40)),
                load_item(f"{base}/Flower/Underground/flow3.png", (50, 40)),
                load_item(f"{base}/Flower/Underground/flow4.png", (50, 40)),
            ],
        },
        "star": [
            load_item(f"{base}/Star/star1.png", (50, 40)),
            load_item(f"{base}/Star/star2.png", (50, 40)),
            load_item(f"{base}/Star/star3.png", (50, 40)),
            load_item(f"{base}/Star/star4.png", (50, 40)),
        ],
        "coin": [
            load_item(f"{base}/Coins/coin1.png", (24, 40)),
            load_item(f"{base}/Coins/coin2.png", (12, 40)),
            load_item(f"{base}/Coins/coin3.png", (4, 40)),
            load_item(f"{base}/Coins/coin4.png", (11, 40)),
        ],
        "axe": load_item(f"{base}/Axe/axe1.png", (50, 40)),
        "spring": {
            "down": load_item(f"{base}/Spring/down.png", (50, 20)),
            "mid": load_item(f"{base}/Spring/midsping.png", (50, 40)),
            "up": load_item(f"{base}/Spring/up.png", (50, 60)),
        },
        "platform": {
            "big": load_item(f"{base}/Platform/big.png", (150, 20)),
            "mid": load_item(f"{base}/Platform/mid.png", (100, 20)),
            "small": load_item(f"{base}/Platform/small.png", (75, 20)),
        },
        "firework": {
            "frame1": load_item(f"{BASE_DIR}/Other/Fireworks/small_firework.png", (20, 20)),
            "frame2": load_item(f"{BASE_DIR}/Other/Fireworks/mid_firework.png", (30, 30)),
            "frame3": load_item(f"{BASE_DIR}/Other/Fireworks/full_firework.png", (40, 40)),
        },
        "fireball": load_item(f"{BASE_DIR}/Other/Fire/fire.png", (15, 15)),
        "fire_string": load_item(f"{BASE_DIR}/Other/Fire/fire_string.png", (150, 30)),
        "arrow_l": load_item(f"{BASE_DIR}/Other/arrow_left.png", FNF_ARROW_SIZE),
        "arrow_r": load_item(f"{BASE_DIR}/Other/arrow_right.png", FNF_ARROW_SIZE),
        "arrow_u": load_item(f"{BASE_DIR}/Other/arrow_up.png", FNF_ARROW_SIZE),
        "arrow_d": load_item(f"{BASE_DIR}/Other/arrow_down.png", FNF_ARROW_SIZE),
    }


def load_enemy_sprites():
    ebase = f"{BASE_DIR}/Sprites/Enemies"
    return {
        "koomba": {
            "ground": {
                "walk": [
                    load_item(f"{ebase}/Koomba/Ground/koomba_ground_frame1.png", (50, 40)),
                    load_item(f"{ebase}/Koomba/Ground/koomba_ground_frame2.png", (50, 40)),
                ],
                "squished": load_item(f"{ebase}/Koomba/Ground/koomba_ground_squished.png", (50, 20)),
            },
            "underground": {
                "walk": [
                    load_item(f"{ebase}/Koomba/Underground/koomba_under_frame1.png", (50, 40)),
                    load_item(f"{ebase}/Koomba/Underground/koomba_under_frame2.png", (50, 40)),
                ],
                "squished": load_item(f"{ebase}/Koomba/Underground/koomba_under_squished.png", (50, 20)),
            },
        },
        "koopo": {
            "ground": {
                "left": [
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Troopo/koopo_ground_left_frame1.png", (40, 48)),
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Troopo/koopo_ground_left_frame2.png", (40, 46)),
                ],
                "right": [
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Troopo/koopo_ground_right_frame1.png", (40, 48)),
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Troopo/koopo_ground_right_frame2.png", (40, 46)),
                ],
                "shell": [
                    load_item(f"{ebase}/Koopo/Ground/koopo_ground_destroyed_frame1.png", (50, 40)),
                    load_item(f"{ebase}/Koopo/Ground/koopo_ground_destroyed_frame2.png", (50, 36)),
                ],
            },
            "underground": {
                "left": [
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Troopo/koopo_under_left_frame1.png", (48, 60)),
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Troopo/koopo_under_left_frame2.png", (50, 60)),
                ],
                "right": [
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Troopo/koopo_under_right_frame1.png", (48, 60)),
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Troopo/koopo_under_right_frame2.png", (50, 58)),
                ],
                "shell": [
                    load_item(f"{ebase}/Koopo/Underground/koopo_under_destroyed_frame1.png", (50, 38)),
                    load_item(f"{ebase}/Koopo/Underground/koopo_under_destroyed_frame2.png", (50, 36)),
                ],
            },
        },
        "paratroopo": {
            "ground": {
                "left": [
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Paratroopo/paratroopo_ground_left_frame1.png", (50, 60)),
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Paratroopo/paratroopo_ground_left_frame2.png", (50, 57)),
                ],
                "right": [
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Paratroopo/paratroopo_ground_right_frame1.png", (52, 60)),
                    load_item(f"{ebase}/Koopo/Ground/Koopo_Paratroopo/paratroopo_ground_right_frame2.png", (50, 57)),
                ],
            },
            "underground": {
                "left": [
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Paratroopo/paratroopo_under_left_frame1.png", (50, 60)),
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Paratroopo/paratroopo_under_left_frame2.png", (50, 58)),
                ],
                "right": [
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Paratroopo/paratroopo_under_right_frame1.png", (50, 60)),
                    load_item(f"{ebase}/Koopo/Underground/Koopo_Paratroopo/paratroopo_under_right_frame2.png", (50, 58)),
                ],
            },
        },
        "piranho": {
            "ground": [
                load_item(f"{ebase}/Piranho_Plant/Ground/plant_ground_frame1.png", (50, 60)),
                load_item(f"{ebase}/Piranho_Plant/Ground/plant_ground_frame2.png", (50, 60)),
            ],
            "underground": [
                load_item(f"{ebase}/Piranho_Plant/Underground/plant_under_frame1.png", (50, 60)),
                load_item(f"{ebase}/Piranho_Plant/Underground/plant_under_frame2.png", (50, 58)),
            ],
        },
        "powser": {
            "left": [
                load_item(f"{ebase}/Powser/powser_left_frame1.png", (100, 80)),
                load_item(f"{ebase}/Powser/powser_left_frame2.png", (100, 80)),
            ],
            "right": [
                load_item(f"{ebase}/Powser/powser_right_frame1.png", (100, 80)),
                load_item(f"{ebase}/Powser/powser_right_frame2.png", (100, 80)),
            ],
            "fire_left": [
                load_item(f"{ebase}/Powser/powser_fire_left_frame1.png", (100, 80)),
                load_item(f"{ebase}/Powser/powser_fire_left_frame2.png", (100, 80)),
            ],
            "fire_right": [
                load_item(f"{ebase}/Powser/powser_fire_right_frame1.png", (100, 80)),
                load_item(f"{ebase}/Powser/powser_fire_right_frame2.png", (100, 80)),
            ],
        },
        "powser_flame": {
            "left": [
                load_item(f"{ebase}/Powser/fire_left_frame1.png", (75, 20)),
                load_item(f"{ebase}/Powser/fire_left_frame2.png", (76, 20)),
            ],
            "right": [
                load_item(f"{ebase}/Powser/fire_right_frame1.png", (76, 20)),
                load_item(f"{ebase}/Powser/fire_right_frame2.png", (76, 20)),
            ],
        },
        "prinses": load_item(f"{BASE_DIR}/Sprites/prinses.png", (50, 60))
    }


def load_blocks(items):
    blocks = {
        "ground": {
            ".": None,
            "=": load_block_sprite(f"{BASE_DIR}/Blocks/Stone/Ground/stone.png", (50, 40)),
            "X": load_block_sprite(f"{BASE_DIR}/Blocks/Block/Ground/floor.png", (50, 40)),
            "B": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Ground/brick.png", (50, 40)),
            "S": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Ground/brick.png", (50, 40)),
            "C": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Ground/brick.png", (50, 40)),
            "?": load_block_sprite(f"{BASE_DIR}/Blocks/Question/question_ground_1.png", (50, 40)),
            "M": load_block_sprite(f"{BASE_DIR}/Blocks/Question/question_ground_1.png", (50, 40)),
            "D": load_block_sprite(f"{BASE_DIR}/Blocks/Question/empty_ground.png", (50, 40)),
            "F": load_block_sprite(f"{BASE_DIR}/Blocks/Question/empty_ground.png", (50, 40)),
            "T": load_block_sprite(f"{BASE_DIR}/Blocks/Tree/tree_base.png", (50, 40)),
            "L": load_block_sprite(f"{BASE_DIR}/Blocks/Tree/tree_leaf2_mid.png", (50, 40)),
            "U": None,
            "W": None,
            "[": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p1.png", (50, 40)),
            "]": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p2.png", (50, 40)),
            "(": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p1.png", (50, 40)),
            ")": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p2.png", (50, 40)),
            "{": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p3.png", (50, 40)),
            "}": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p4.png", (50, 40)),
            "o": load_block_sprite(f"{BASE_DIR}/Other/Flag/flag_pipe.png", (50, 40)),
            "Z": load_block_sprite(f"{BASE_DIR}/Other/Flag/pipe_flag.png", (50, 40)),
            "/": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p5_lateral.png", (50, 40)),
            "|": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p6_lateral.png", (50, 40)),
            "-": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p7_lateral.png", (50, 40)),
            "_": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p8_lateral.png", (50, 40)),
            ":": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p9_lateral.png", (50, 40)),
            ";": load_block_sprite(f"{BASE_DIR}/Blocks/Pipes/p10_lateral.png", (50, 40)),
            "*": load_block_sprite(f"{BASE_DIR}/Items/Coins/coin.png", (50, 40)),
        },
    }
    blocks["underground"] = {
        **blocks["ground"],
        "=": load_block_sprite(f"{BASE_DIR}/Blocks/Stone/Under/stone.png", (50, 40)),
        "X": load_block_sprite(f"{BASE_DIR}/Blocks/Block/Under/floor.png", (50, 40)),
        "B": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Under/brick.png", (50, 40)),
        "Q": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Castle/brick.png", (50, 40)),
        "S": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Under/brick.png", (50, 40)),
        "C": load_block_sprite(f"{BASE_DIR}/Blocks/Brick/Under/brick.png", (50, 40)),
        "?": load_block_sprite(f"{BASE_DIR}/Blocks/Question/question_under_1.png", (50, 40)),
        "M": load_block_sprite(f"{BASE_DIR}/Blocks/Question/question_under_1.png", (50, 40)),
        "K": load_block_sprite(f"{BASE_DIR}/Blocks/Bridge/bridge.png", (50, 40)),
    }

    lava_sprite = pygame.Surface((50, 40))
    lava_sprite.fill((200, 40, 0))
    pygame.draw.rect(lava_sprite, (255, 150, 0), (0, 0, 50, 8))
    bridge_sprite = pygame.Surface((50, 40))
    bridge_sprite.fill((150, 95, 45))
    pygame.draw.rect(bridge_sprite, (90, 55, 25), (0, 0, 50, 40), 3)
    pygame.draw.line(bridge_sprite, (90, 55, 25), (25, 0), (25, 40), 3)
    castle_gray = (170, 170, 170)
    blocks["castle"] = {
        **blocks["underground"],
        "=": tint_surface(blocks["underground"]["="], castle_gray),
        "X": tint_surface(blocks["underground"]["X"], castle_gray),
        "B": tint_surface(blocks["underground"]["B"], castle_gray),
        "S": tint_surface(blocks["underground"]["S"], castle_gray),
        "C": tint_surface(blocks["underground"]["C"], castle_gray),
        "N": lava_sprite,
        "A": items["axe"],
    }
    return blocks


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((800, 560))
        self.screen_rect = self.screen.get_rect()
        self.clock = pygame.time.Clock()

        self.hurry_suffix = ""
        self.music_manager = MusicManager(self)

        self.sounds = {name: pygame.mixer.Sound(f"{BASE_DIR}/Audio/sound_effects1/{file}") for name, file in SOUND_FILES.items()}
        self.sounds["item"].set_volume(1.5)
        self.sounds["pipe"].set_volume(1.5)

        icon = pygame.image.load(f"{BASE_DIR}/Audio/Images/Cover.jpeg").convert()
        self.play_button = pygame.image.load(f"{BASE_DIR}/Background/button.png").convert()
        self.title_screen = load_item(f"{BASE_DIR}/Audio/Images/title_screen.png", (600, 170))
        self.play_button = pygame.transform.scale(self.play_button, (500, 50))
        self.small_bush = load_item(f"{BASE_DIR}/Background/Bush/small_bush.png", (130, 60))
        self.big_bush = load_item(f"{BASE_DIR}/Background/Bush/big_bush.png", (250, 60))
        recolor_surface(self.small_bush, self.small_bush.get_at((1, 1)))
        recolor_surface(self.big_bush, self.big_bush.get_at((1, 1)))
        recolor_surface(self.play_button, self.play_button.get_at((1, 1)))
        pygame.display.set_icon(icon)
        pygame.display.set_caption("2D Platformer")

        self.camera_x = 0
        self.playing = False
        self.free_mode = False
        self.paused = False
        self.pause_selected = 0
        self.pause_background = None

        self.fnf_active = False
        self.fnf_arrows = []
        self.fnf_misses = 0
        self.fnf_spawn_timer = 0
        self.fnf_shake_timer = 0
        self.fnf_crouch_timer = 0
        self.fnf_saved_size = "normal"
        self.fnf_target_flash_timers = [0, 0, 0, 0]
        self.fnf_score = 0
        self.fnf_combo = 0
        self.fnf_max_combo = 0
        self.fnf_judgement = ""
        self.fnf_judgement_timer = 0
        self.fnf_last_result = None

        self.hit_coin_brick = False
        self.coin_brick_timer = 0
        self.coin_bricks = []

        self.items = load_items()
        self.enemy_sprites = load_enemy_sprites()
        self.blocks = load_blocks(self.items)

        self.player = Player(self)
        self.player_group = pygame.sprite.GroupSingle(self.player)

        self.current_level_name = FIRST_LEVEL_NAME
        self.current_level = Level(self, self.current_level_name)

        self.power_ups = pygame.sprite.Group()
        self.starmen = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.powser_flames = pygame.sprite.Group()
        self.fireballs = pygame.sprite.Group()
        self.brick_pieces = pygame.sprite.Group()
        self.score_popups = pygame.sprite.Group()
        self.firework_sprites = pygame.sprite.Group()

        self.sky = pygame.image.load(f"{BASE_DIR}/Background/sky.png").convert()
        recolor_surface(self.sky, self.sky.get_at((1, 1)))
        self.sky = pygame.transform.scale(self.sky, self.screen.get_size())
        self.menu_sky = self.sky.copy()

        self.current_music = "ground"
        self.coins = 0
        self.firework_timer = 0
        self.fireworks_launched = 0
        self.level_end_timer = 0
        self.ending_timer = 0

        self.font = pygame.font.Font(FONT_PATH, 30)
        self.font_score = pygame.font.Font(FONT_PATH, 20)
        self.font_label = pygame.font.Font(FONT_PATH, 16)
        self.pipe_label_images = {}

        ending_font_size = 17
        self.font_ending = pygame.font.Font(FONT_PATH, ending_font_size)
        self.font_free = self.fit_font(FREE_MODE_LINES)

        self.free_mode_collectable_rect = self.items["mushroom"]["1up"].get_rect(midbottom=FREE_MODE_COLLECTABLE_POSITION)
        self.fnf_arrow_images = [self.items[arrow_name] for arrow_name in FNF_LANE_ARROW_NAMES]
        self.fnf_ghost_arrow_images = [make_arrow_variant(image, color, FNF_GHOST_ALPHA) for image, color in zip(self.fnf_arrow_images, FNF_LANE_COLORS)]
        self.fnf_pressed_arrow_images = [make_arrow_variant(image, color, 255) for image, color in zip(self.fnf_arrow_images, FNF_LANE_COLORS)]
        self.font_pause_selected = pygame.font.Font(FONT_PATH, PAUSE_SELECTED_FONT_SIZE)
        self.pause_overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        self.pause_overlay.fill((0, 0, 0, PAUSE_OVERLAY_ALPHA))
        self.pause_arrow_image = pygame.transform.scale(self.fnf_pressed_arrow_images[3], PAUSE_ARROW_SIZE)

        self.score = 0
        self.time = 400
        self.time_counter = 0
        self.world_name = self.current_level_name
        self.ui_coin = pygame.transform.scale(self.items["coin"][0], (12, 20))

        self.fall_timer = 0
        self.death_screen_timer = 0
        self.showing_death_screen = False

    def touches_player(self, rect):
        player = self.player
        return player.flag_state is None and player.pipe_state is None and rect.colliderect(player.rect)

    def draw_pipe_labels_placeholder(self):
        pass

    def display_castle(self, level):
        if level.castle not in ("small", "big"):
            return
        block_x = level.castle_column * TILE_WIDTH
        bottom_rect = level.castle_bottom.get_rect(bottomleft=(block_x, 480))
        layers = [(level.castle_bottom, bottom_rect)]
        below_top = bottom_rect
        if level.castle == "big":
            mid_rect = level.castle_mid.get_rect(midbottom=bottom_rect.midtop)
            layers.append((level.castle_mid, mid_rect))
            below_top = mid_rect
        top_rect = level.castle_top.get_rect(midbottom=below_top.midtop)
        layers.append((level.castle_top, top_rect))
        for image, rect in layers:
            self.screen.blit(image, (rect.x - self.camera_x, rect.y))

    def display_flagpole(self, level):
        for x, y, tile in level.flagpole_tiles:
            self.screen.blit(self.blocks["ground"][tile], (x - self.camera_x, y))

    def draw_ui(self, show_time=True):
        player_txt = self.font.render("PLAYER", False, WHITE)
        score_txt = self.font.render(f"{self.score:06d}", False, WHITE)
        coins_txt = self.font.render(f"x{self.coins:02d}", False, WHITE)
        world_txt = self.font.render("WORLD", False, WHITE)
        world_num = self.font.render(self.world_name, False, WHITE)
        time_txt = self.font.render("TIME", False, WHITE)
        time_num = self.font.render(f"{self.time:03d}" if show_time else "", False, WHITE)

        self.screen.blit(player_txt, (60, 15))
        self.screen.blit(score_txt, (60, 45))
        self.screen.blit(self.ui_coin, (270, 52))
        self.screen.blit(coins_txt, (290, 45))
        self.screen.blit(world_txt, (440, 15))
        self.screen.blit(world_num, (465, 45))
        self.screen.blit(time_txt, (620, 15))
        self.screen.blit(time_num, (635, 45))

    def tick_time(self):
        player = self.player
        if player.dead or player.flag_state is not None:
            return
        self.time_counter += 1
        if self.time_counter >= 24:
            self.time_counter = 0
            self.time -= 1
            if self.time <= 100 and self.hurry_suffix == "":
                self.hurry_suffix = "_hurry"
                self.sounds["hurry_up"].play()
                self.music_manager.stop()
            if self.time < 95 and player.pipe_state is None:
                self.music_manager.play("invincibility" if player.invincible else self.current_music)
            if self.time <= 0:
                self.time = 0
                player.dead = True

    def add_score(self, points, x, y, popup=True):
        self.score += points
        if popup:
            self.score_popups.add(ScorePopup(self, points, x, y))

    def hurt_player(self):
        player = self.player
        if not player.damage_invincible:
            if player.size in BIG_SIZES:
                player.size = "normal"
                player.state = "stand"
                player.damage_invincible = True
                player.transformation = "small_inv"
                player.transformation_timer = 0
            else:
                player.dead = True

    def give_one_up(self, x, y):
        self.player.lives += 1
        self.sounds["one_up"].play()
        self.score_popups.add(ScorePopup(self, "1UP", x, y, color=(0, 255, 0)))

    def chain_score(self, chain, step, x, y):
        if step < len(chain):
            self.add_score(chain[step], x, y)
        else:
            self.give_one_up(x, y)

    def collect_coin(self, x=None, y=None):
        self.coins += 1
        self.add_score(POINTS["coin"], x, y, popup=x is not None)
        if self.coins >= 100:
            self.coins = 0
            self.give_one_up(self.player.rect.centerx, self.player.rect.top)

    def tally_time(self):
        if self.player.flag_state == "done" and self.time > 0:
            self.time_counter += 1
            if self.time_counter >= 2:
                self.time_counter = 0
                self.time -= 1
                self.add_score(POINTS["time_second"], 0, 0, popup=False)
                self.sounds["beep"].play()

    def draw_death_screen(self):
        player = self.player
        self.screen.fill((0, 0, 0))
        self.draw_ui(show_time=False)
        if player.lives > 0:
            world_txt = self.font.render(f"WORLD {self.world_name}", False, WHITE)
            self.screen.blit(world_txt, world_txt.get_rect(center=(400, 230)))
            player_img = player.sprites["normal"]["right"]["stand"]
            self.screen.blit(player_img, player_img.get_rect(center=(335, 310)))
            lives_txt = self.font.render(f"x   {player.lives}", False, WHITE)
            self.screen.blit(lives_txt, lives_txt.get_rect(midleft=(380, 310)))
        else:
            over_txt = self.font.render("GAME OVER", False, WHITE)
            self.screen.blit(over_txt, over_txt.get_rect(center=(400, 280)))

    def pause_available(self):
        return self.playing and not self.free_mode and not self.showing_death_screen and not self.player.dead and self.player.rect.y < 1000

    def start_pause(self):
        self.pause_background = self.screen.copy()
        self.paused = True
        self.pause_selected = 0

    def resume_game(self):
        self.paused = False

    def exit_to_main_menu(self):
        self.paused = False
        self.playing = False
        pygame.mixer.stop()
        pygame.mixer.music.unpause()
        self.music_manager.stop()

    def handle_pause_key(self, key):
        if key == pygame.K_UP:
            self.pause_selected = (self.pause_selected - 1) % len(PAUSE_OPTIONS)
        elif key == pygame.K_DOWN:
            self.pause_selected = (self.pause_selected + 1) % len(PAUSE_OPTIONS)
        elif key == pygame.K_ESCAPE:
            self.resume_game()
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.pause_selected == 0:
                self.resume_game()
            else:
                self.exit_to_main_menu()

    def draw_pause(self):
        self.screen.blit(self.pause_background, (0, 0))
        self.screen.blit(self.pause_overlay, (0, 0))
        for index, label in enumerate(PAUSE_OPTIONS):
            selected = index == self.pause_selected
            text = (self.font_pause_selected if selected else self.font).render(label, False, WHITE)
            text_rect = text.get_rect(center=(self.screen_rect.centerx, PAUSE_OPTION_Y[index]))
            self.screen.blit(text, text_rect)
            if selected:
                self.screen.blit(self.pause_arrow_image, self.pause_arrow_image.get_rect(midright=(text_rect.left - PAUSE_ARROW_GAP, text_rect.centery)))

    def load_level(self, level_name):
        player = self.player
        level_data = LEVELS[level_name]
        self.current_level_name = level_name
        self.world_name = level_name

        player.state = "stand"
        player.direction = "right"
        player.animation_index = 0
        player.transformation_timer = 0
        player.image = player.sprites[player.size]["right"]["stand"]
        player.rect = player.image.get_rect(midbottom=level_data["start_position"])
        player.gravity = 0
        player.velocity_x = 0
        player.dead = False
        player.transformation = None
        player.pipe_state = None
        player.pipe_timer = 0
        player.camera_locked = False
        player.damage_timer = 0
        player.flag_state = None
        player.flag_timer = 0
        player.stomp_chain = 0
        player.flag_popup = None
        player.damage_invincible = False
        player.death_sound_played = False
        player.invincible = False
        player.on_ground = False
        player.riding_platform = None
        player.attack_timer = 0
        player.fire_button_held = False
        player.fireworks = 0

        self.firework_sprites.empty()
        self.firework_timer = 0
        self.fireworks_launched = 0
        self.level_end_timer = 0
        self.ending_timer = 0
        self.hurry_suffix = ""
        self.hit_coin_brick = False
        self.coin_brick_timer = 0
        self.coin_bricks.clear()

        self.current_level = Level(self, level_name)
        self.enemies.empty()
        self.powser_flames.empty()
        self.power_ups.empty()
        self.starmen.empty()
        self.fireballs.empty()
        self.brick_pieces.empty()
        self.score_popups.empty()

        self.camera_x = 0
        theme = THEMES[level_data["theme"]]
        self.sky.fill(theme["sky_color"])
        self.time = 400
        self.time_counter = 0
        self.current_music = theme["music"]
        self.music_manager.play(self.current_music)

    def reset_game(self):
        if self.player.lives <= 0:
            self.player.lives = 3
            self.coins = 0
            self.score = 0
        self.player.size = "normal"
        self.load_level(self.current_level_name)

    def check_level_end(self):
        if self.player.flag_state == "done" and self.time == 0 and self.fireworks_launched >= self.player.fireworks:
            self.level_end_timer += 1
            if self.level_end_timer >= LEVEL_END_DELAY_FRAMES:
                next_level_name = NEXT_LEVEL[self.current_level_name]
                if next_level_name is None:
                    self.music_manager.stop()
                    self.playing = False
                else:
                    self.load_level(next_level_name)

    def pipe_label_image(self, text):
        if text not in self.pipe_label_images:
            white = self.font_label.render(text, False, WHITE)
            shadow = self.font_label.render(text, False, BLACK)
            image = pygame.Surface((white.get_width() + 2, white.get_height() + 2), pygame.SRCALPHA)
            image.blit(shadow, (2, 2))
            image.blit(white, (0, 0))
            self.pipe_label_images[text] = image
        return self.pipe_label_images[text]

    def draw_ending_message(self):
        lines = [self.font_ending.render(line, False, WHITE) for line in ENDING_LINES]
        line_gap = 20
        padding = 20
        text_height = sum(line.get_height() for line in lines) + line_gap * (len(lines) - 1)
        text_width = max(line.get_width() for line in lines)
        box = pygame.Rect(0, 0, text_width + padding * 2, text_height + padding * 2)
        box.center = (self.screen_rect.centerx, 200)
        pygame.draw.rect(self.screen, BLACK, box)
        y = box.top + padding
        for line in lines:
            self.screen.blit(line, line.get_rect(midtop=(self.screen_rect.centerx, y)))
            y += line.get_height() + line_gap

    def update_ending(self):
        if self.player.flag_state != "prinsess":
            return
        self.ending_timer += 1
        if self.ending_timer >= ENDING_DELAY_FRAMES:
            self.draw_ending_message()
        if self.ending_timer >= ENDING_DELAY_FRAMES + ENDING_MESSAGE_FRAMES:
            self.music_manager.stop()
            self.playing = False

    def fit_font(self, lines, max_size=30):
        size = max_size
        while size > 8 and max(pygame.font.Font(FONT_PATH, size).size(line)[0] for line in lines) > self.screen_rect.width - 80:
            size -= 1
        return pygame.font.Font(FONT_PATH, size)

    def ending_accepts_key(self):
        return self.playing and not self.free_mode and not self.showing_death_screen and self.player.flag_state == "prinsess" and self.ending_timer >= ENDING_DELAY_FRAMES + FREE_MODE_UNLOCK_FRAMES

    def start_free_mode(self):
        player = self.player
        self.free_mode = True
        self.ending_timer = 0
        self.camera_x = 0
        self.enemies.empty()
        self.powser_flames.empty()
        self.fireballs.empty()
        player.velocity_x = 0
        player.gravity = 0
        player.direction = "right"
        player.state = "stand"
        player.attack_timer = 0
        player.invincible = False
        player.transformation = None
        player.damage_invincible = False
        player.image = player.sprites[player.size]["right"]["stand"]
        player.rect = player.image.get_rect(midbottom=(self.screen_rect.centerx, FREE_MODE_FLOOR_Y))
        player.on_ground = True
        self.music_manager.play("player_name_entry")

    def leave_free_mode(self):
        self.free_mode = False
        self.playing = False
        self.fireballs.empty()
        self.music_manager.stop()

    def set_free_mode_size(self, size):
        player = self.player
        player.size = size
        player.state = "stand"
        player.image = player.sprites[size][player.direction]["stand"]
        player.rect = player.image.get_rect(midbottom=player.rect.midbottom)

    def update_free_mode(self):
        player = self.player
        player.player_input()
        player.rect.x += player.velocity_x
        if player.rect.left < 0:
            player.rect.left = 0
            player.velocity_x = 0
        elif player.rect.right > self.screen_rect.width:
            player.rect.right = self.screen_rect.width
            player.velocity_x = 0
        player.apply_gravity()
        if player.rect.bottom >= FREE_MODE_FLOOR_Y:
            player.rect.bottom = FREE_MODE_FLOOR_Y
            player.gravity = 0
            player.on_ground = True
        else:
            player.on_ground = False
        player.apply_friction()
        if not player.on_ground:
            player.state = "jump"
        elif player.state == "jump":
            player.state = "stand"
        player.animate()
        player.rect = player.image.get_rect(midbottom=player.rect.midbottom)
        if player.rect.colliderect(self.free_mode_collectable_rect):
            self.start_fnf()

    def draw_free_mode(self):
        self.screen.fill(BLACK)
        y = 30
        for line in FREE_MODE_LINES:
            text = self.font_free.render(line, False, WHITE)
            self.screen.blit(text, text.get_rect(midtop=(self.screen_rect.centerx, y)))
            y += text.get_height() + 15
        if self.fnf_last_result:
            result_text = self.font_score.render(f"LAST: {self.fnf_last_result[0]}  BEST COMBO: {self.fnf_last_result[1]}", False, WHITE)
            self.screen.blit(result_text, result_text.get_rect(midtop=(self.screen_rect.centerx, y + 5)))
        self.screen.blit(self.items["mushroom"]["1up"], self.free_mode_collectable_rect)
        self.screen.blit(self.player.image, self.player.rect)
        self.fireballs.update(0, FreeRoom)

    def start_fnf(self):
        player = self.player
        self.fnf_active = True
        self.fnf_saved_size = player.size
        self.fnf_arrows.clear()
        self.fnf_target_flash_timers[:] = [0, 0, 0, 0]
        self.fnf_misses = 0
        self.fnf_score = 0
        self.fnf_combo = 0
        self.fnf_max_combo = 0
        self.fnf_judgement_timer = 0
        self.fnf_spawn_timer = FNF_START_DELAY_FRAMES
        self.fnf_shake_timer = 0
        self.fnf_crouch_timer = 0
        self.fireballs.empty()
        player.size = "big"
        player.direction = "right"
        player.state = "stand"
        player.velocity_x = 0
        player.gravity = 0
        player.on_ground = True
        player.attack_timer = 0
        player.image = player.sprites["big"]["right"]["stand"]
        player.rect = player.image.get_rect(midbottom=(FNF_PLAYER_X, FNF_FLOOR_Y))
        self.hurry_suffix = ""
        self.music_manager.stop()
        self.music_manager.play(random.choice(FNF_MUSIC_CHOICES), 0)

    def end_fnf(self):
        player = self.player
        self.fnf_active = False
        self.fnf_last_result = (self.fnf_score, self.fnf_max_combo)
        self.fnf_arrows.clear()
        player.direction = "right"
        self.set_free_mode_size(self.fnf_saved_size)
        player.rect = player.image.get_rect(midbottom=(self.screen_rect.centerx, FREE_MODE_FLOOR_Y))
        player.velocity_x = 0
        player.gravity = 0
        player.on_ground = True
        self.music_manager.stop()
        self.music_manager.play("player_name_entry")

    def show_judgement(self, text):
        self.fnf_judgement = text
        self.fnf_judgement_timer = FNF_JUDGEMENT_FRAMES

    def register_fnf_miss(self):
        self.fnf_misses += 1
        self.fnf_combo = 0
        self.fnf_arrows.clear()
        self.fnf_shake_timer = FNF_SHAKE_FRAMES
        self.fnf_spawn_timer = FNF_RESET_DELAY_FRAMES
        self.show_judgement("MISS")
        self.sounds["bump"].play()
        if self.fnf_misses >= FNF_MAX_MISSES:
            self.end_fnf()

    def register_fnf_wrong_key(self):
        self.fnf_misses += FNF_WRONG_KEY_MISS_COST
        self.fnf_combo = 0
        self.fnf_score = max(0, self.fnf_score - FNF_WRONG_KEY_PENALTY)
        self.fnf_shake_timer = FNF_SHAKE_FRAMES
        self.show_judgement("WRONG KEY")
        self.sounds["bump"].play()
        if self.fnf_misses >= FNF_MAX_MISSES:
            self.end_fnf()

    def catch_arrow(self, lane):
        self.fnf_target_flash_timers[lane] = FNF_FLASH_FRAMES
        arrows_in_window = [arrow for arrow in self.fnf_arrows if arrow["lane"] == lane and abs(arrow["y"] - FNF_TARGET_Y) <= FNF_HIT_WINDOW]
        if not arrows_in_window:
            self.register_fnf_wrong_key()
            return
        closest_arrow = min(arrows_in_window, key=lambda arrow: abs(arrow["y"] - FNF_TARGET_Y))
        self.fnf_arrows.remove(closest_arrow)
        perfect = abs(closest_arrow["y"] - FNF_TARGET_Y) <= FNF_PERFECT_WINDOW
        multiplier = min(1 + self.fnf_combo // FNF_COMBO_STEP, FNF_MAX_MULTIPLIER)
        self.fnf_score += (FNF_HIT_SCORE + (FNF_PERFECT_BONUS if perfect else 0)) * multiplier
        self.fnf_combo += 1
        self.fnf_max_combo = max(self.fnf_max_combo, self.fnf_combo)
        self.show_judgement("PERFECT" if perfect else "GOOD")

    def handle_fnf_key(self, key):
        if key == pygame.K_SPACE:
            self.end_fnf()
        elif key in FNF_LANE_KEYS:
            self.fnf_crouch_timer = FNF_CROUCH_FRAMES
            self.catch_arrow(FNF_LANE_KEYS.index(key))

    def draw_fnf_hud(self):
        score_text = self.font_score.render(f"SCORE {self.fnf_score}", False, WHITE)
        misses_text = self.font_score.render(f"MISSES {self.fnf_misses:g}/{FNF_MAX_MISSES}", False, WHITE)
        self.screen.blit(score_text, (20, 20))
        self.screen.blit(misses_text, (20, 50))
        if self.fnf_combo >= 2:
            multiplier = min(1 + self.fnf_combo // FNF_COMBO_STEP, FNF_MAX_MULTIPLIER)
            combo_text = self.font_score.render(f"COMBO {self.fnf_combo}  x{multiplier}", False, (255, 220, 0))
            self.screen.blit(combo_text, (20, 80))
        if self.fnf_judgement_timer > 0:
            color = FNF_JUDGEMENT_COLORS[self.fnf_judgement]
            judgement_text = self.font_score.render(self.fnf_judgement, False, color)
            self.screen.blit(judgement_text, judgement_text.get_rect(center=(self.screen_rect.centerx, FNF_TARGET_Y - 90)))

    def update_fnf(self):
        if not pygame.mixer.music.get_busy():
            self.end_fnf()
            return
        if self.fnf_judgement_timer > 0:
            self.fnf_judgement_timer -= 1
        if self.fnf_shake_timer > 0:
            self.fnf_shake_timer -= 1
        if self.fnf_crouch_timer > 0:
            self.fnf_crouch_timer -= 1
        for lane in range(len(FNF_LANE_KEYS)):
            if self.fnf_target_flash_timers[lane] > 0:
                self.fnf_target_flash_timers[lane] -= 1
        self.fnf_spawn_timer -= 1
        if self.fnf_spawn_timer <= 0:
            self.fnf_arrows.append({"lane": random.randrange(len(FNF_LANE_KEYS)), "y": FNF_SPAWN_Y})
            self.fnf_spawn_timer = random.choice(FNF_SPAWN_INTERVALS)
        for arrow in self.fnf_arrows:
            arrow["y"] += FNF_ARROW_SPEED
        if any(arrow["y"] - FNF_TARGET_Y > FNF_HIT_WINDOW for arrow in self.fnf_arrows):
            self.register_fnf_miss()

    def draw_fnf(self):
        screen = self.screen
        screen.fill(BLACK)
        shake_x = 0
        shake_y = 0
        if self.fnf_shake_timer > 0:
            shake_x = random.randint(-FNF_SHAKE_STRENGTH, FNF_SHAKE_STRENGTH)
            shake_y = random.randint(-FNF_SHAKE_STRENGTH, FNF_SHAKE_STRENGTH)
        for lane, lane_x in enumerate(FNF_LANE_CENTERS_X):
            target_image = self.fnf_pressed_arrow_images[lane] if self.fnf_target_flash_timers[lane] > 0 else self.fnf_ghost_arrow_images[lane]
            screen.blit(target_image, target_image.get_rect(center=(lane_x + shake_x, FNF_TARGET_Y + shake_y)))
        for arrow in self.fnf_arrows:
            arrow_image = self.fnf_arrow_images[arrow["lane"]]
            screen.blit(arrow_image, arrow_image.get_rect(center=(FNF_LANE_CENTERS_X[arrow["lane"]] + shake_x, arrow["y"] + shake_y)))
        keys = pygame.key.get_pressed()
        player_crouching = self.fnf_crouch_timer > 0 or any(keys[key] for key in FNF_LANE_KEYS)
        player_image = self.player.sprites["big"]["right"]["crouch" if player_crouching else "stand"]
        screen.blit(player_image, player_image.get_rect(midbottom=(FNF_PLAYER_X + shake_x, FNF_FLOOR_Y + shake_y)))
        prinsess_image = self.enemy_sprites["prinses"]
        screen.blit(prinsess_image, prinsess_image.get_rect(midbottom=(FNF_PRINSESS_X, FNF_FLOOR_Y)))
        mushroom_guy_image = self.items["mushroom"]["super"]
        screen.blit(mushroom_guy_image, mushroom_guy_image.get_rect(midbottom=(FNF_MUSHROOM_GUY_X, FNF_FLOOR_Y)))
        self.draw_fnf_hud()

    def main_menu(self):
        screen = self.screen
        screen.blit(self.menu_sky, self.screen_rect)
        self.draw_ui()
        screen.blit(self.title_screen, self.title_screen.get_rect(midbottom=(self.screen_rect.centerx, self.screen_rect.centery - 10)))
        for row in range(12, 14):
            for column in range(20):
                screen.blit(self.blocks["ground"]["X"], (column * TILE_WIDTH, row * TILE_HEIGHT))
        screen.blit(self.small_bush, (100, 11 * 40 - 20))
        screen.blit(self.big_bush, (500, 11 * 40 - 20))
        screen.blit(self.player.sprites["normal"]["right"]["stand"], (150, 11 * 40))
        screen.blit(self.play_button, self.play_button.get_rect(midtop=(self.screen_rect.centerx, self.screen_rect.centery + 20)))

    def launch_fireworks(self):
        if self.player.flag_state == "done" and self.time == 0 and self.fireworks_launched < self.player.fireworks:
            self.firework_timer += 1
            if self.firework_timer >= 40:
                self.firework_timer = 0
                offset_x, y = FIREWORK_SPOTS[self.fireworks_launched]
                x = self.current_level.castle_column * TILE_WIDTH + self.current_level.castle_bottom.get_width() // 2 + offset_x
                self.firework_sprites.add(Firework(self, x, y))
                self.add_score(POINTS["firework"], 0, 0, popup=False)
                self.sounds["firework"].play()
                self.fireworks_launched += 1

    def run(self):
        player = self.player
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if self.paused:
                        self.handle_pause_key(event.key)
                    elif self.free_mode:
                        if self.fnf_active:
                            self.handle_fnf_key(event.key)
                        elif event.key == pygame.K_ESCAPE:
                            self.leave_free_mode()
                        elif event.key in FREE_MODE_SIZES:
                            self.set_free_mode_size(FREE_MODE_SIZES[event.key])
                    elif event.key == pygame.K_ESCAPE and self.pause_available():
                        self.start_pause()
                    elif self.ending_accepts_key() and event.key != pygame.K_ESCAPE:
                        self.start_free_mode()
                    elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_RETURN):
                        if not self.playing:
                            self.playing = True
                            player.lives = 3
                            player.size = "normal"
                            self.score = 0
                            self.coins = 0
                            self.current_level_name = FIRST_LEVEL_NAME
                            self.world_name = self.current_level_name
                            self.death_screen_timer = 0
                            self.showing_death_screen = True

            if not self.playing:
                self.main_menu()

            elif self.paused:
                self.draw_pause()

            elif self.free_mode:
                if self.fnf_active:
                    self.update_fnf()
                else:
                    self.update_free_mode()
                if self.fnf_active:
                    self.draw_fnf()
                else:
                    self.draw_free_mode()

            elif self.showing_death_screen:
                self.death_screen_timer += 1
                self.draw_death_screen()
                if self.death_screen_timer > 180 and player.lives > 0:
                    self.showing_death_screen = False
                    self.reset_game()
                elif self.death_screen_timer > 250 and player.lives <= 0:
                    self.playing = False

            elif not player.rect.y >= 1000:
                self.player_group.update(self.current_level)
                self.screen.blit(self.sky, self.screen_rect)
                self.display_castle(self.current_level)
                self.display_flagpole(self.current_level)
                self.current_level.display_level("back")

                self.screen.blit(player.image, (player.rect.x - self.camera_x, player.rect.y))
                self.current_level.update()

                self.draw_ui()
                self.tick_time()
                self.tally_time()
                self.launch_fireworks()
                self.check_level_end()
                self.update_ending()

            else:
                self.fall_timer += 1
                if self.fall_timer > 120:
                    self.fall_timer = 0
                    player.lives -= 1
                    self.showing_death_screen = True
                    self.death_screen_timer = 0
                    if player.lives <= 0:
                        self.sounds["game_over"].play()

            pygame.display.update()
            self.clock.tick(60)


def main():
    Game().run()


if __name__ == "__main__":
    main()
