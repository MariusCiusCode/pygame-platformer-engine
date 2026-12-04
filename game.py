import os
import pygame  # pyright: ignore[reportMissingImports]
import sys
import random
import math

# Folder that contains this file - every asset path is built relative to it,
# so the game works no matter where it is placed or which computer it runs on.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

"""
SCORE TABLE (Super Mario Bros, NES)
-----------------------------------------------------------------------------
Coin ..................................... 200
Brick broken ............................. 50
Super Mushroom / Fire Flower / Starman ... 1000
1-UP mushroom ............................ 0 (extra life)
100 coins ................................ extra life, coin counter back to 0
Stomp chain (until Mario lands) .......... 100, 200, 400, 500, 800, 1000, 2000, 4000, 5000, 8000, then 1-UP
Kick a still shell ....................... 400
Enemies hit by a moving shell ............ 500, 800, 1000, 2000, 4000, 5000, 8000, then 1-UP
Killed by starman / fireball ............. Goomba 100, Koopa 200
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
PRINCESS_STOP_GAP = 15
ENDING_DELAY_FRAMES = 60          # 1 second after mario reaches the princess
ENDING_MESSAGE_FRAMES = 420
ENDING_LINES = ("Thank you, Mario!", "But our Mushroom Guy is in another castle.")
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
FNF_MARIO_X = 130
FNF_PRINCESS_X = 640
FNF_MUSHROOM_GUY_X = 730
FNF_MUSIC_CHOICES = ("invincibility", "ground", "mario_name_entry", "underwater_hurry", "ending_lost_levels")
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
PAUSE_ARROW_GAP = 20               # px between the arrow and the text

VERTICAL_PLATFORM_TILE = "-"
LATERAL_PLATFORM_TILE = "_"
LATERAL_PIPE_LEFT_NEIGHBOR = {VERTICAL_PLATFORM_TILE: ":", LATERAL_PLATFORM_TILE: ";"}    # when a "-" or "_" has this tile on its left it is part of a lateral pipe, not a platform

SKY_BLUE = (92, 148, 252)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

THEMES = {
    "ground": {"sky_color": SKY_BLUE, "music": "ground", "sprite_theme": "ground"},
    "underground": {"sky_color": BLACK, "music": "underground", "sprite_theme": "underground"},
    "castle": {"sky_color": BLACK, "music": "castle", "sprite_theme": "underground"},
}

class FreeRoom:
    solid_rects = [pygame.Rect(-1000, FREE_MODE_FLOOR_Y, 3000, 200)]

def touches_mario(rect):
    return mario.flag_state is None and mario.pipe_state is None and rect.colliderect(mario.rect)

class Fireball(pygame.sprite.Sprite):
    max_on_screen = 2
    base_speed_x = 12
    speed_bonus_divisor = 2
    start_gravity = 4
    bounce_speed = 10
    lifetime_frames = 180

    def __init__(self, position, direction, player_velocity_x):
        super().__init__()
        self.image = ITEMS["fireball"]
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
            return not enemy.flipped and not (isinstance(enemy, Goomba) and enemy.squished) and fireball.rect.colliderect(enemy.rect)
        hit = pygame.sprite.spritecollideany(self, enemies, can_hit)
        if hit:
            if isinstance(hit, Bowser):
                hit.fireball_hit()
            else:
                add_score(hit.kill_points, hit.rect.centerx, hit.rect.top)
                hit.knock_out()
            self.kill()

    def update(self, camera_x, level):
        if not mario.dead:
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
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class PowerUp(pygame.sprite.Sprite):         # could've made a Items class and have pop up 
    def __init__(self, kind, theme, position):    # and collision there but I'm lazy
        super().__init__()
        self.kind = kind
        self.theme = theme
        self.velocity_x = 0
        self.gravity = 8
        self.animation_index = 0
        self.start_y = position["y"]
        if kind == "mushroom":
            self.image = ITEMS["mushroom"]["super"]
        elif kind == "fire_flower":
            self.image = ITEMS["flower"][theme][0]
        else:
            self.image = ITEMS["mushroom"]["1up"]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.rising = True

    def animate(self):
        self.animation_index += 0.1
        self.image = ITEMS["flower"][self.theme][int(self.animation_index) % 4]

    def check_player_collision(self):
        if touches_mario(self.rect):
            if self.kind == "mushroom":
                if mario.size == "normal":
                    mario.size = "big"
                if not mario.invincible:
                    mario.transformation = "big"
                add_score(POINTS["power_up"], self.rect.centerx, self.rect.top)
            elif self.kind == "fire_flower":
                mario.size = "powerup"
                if not mario.invincible:
                    mario.transformation = "fire"
                add_score(POINTS["power_up"], self.rect.centerx, self.rect.top)
            else:
                give_one_up(self.rect.centerx, self.rect.top)
            if self.kind != "one_up":
                SOUNDS["power_up"].play()
            mario.image = mario.sprites[mario.size][mario.direction]["stand"]
            mario.rect = mario.image.get_rect(midbottom=mario.rect.midbottom)
            self.kill()
        if self.rect.top > 600 or self.rect.right < camera_x - 100:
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
        if not mario.dead:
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
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Starman(pygame.sprite.Sprite):
    speed = 6
    bounce_speed = 16

    def __init__(self, position):
        super().__init__()
        self.velocity_x = self.speed
        self.gravity = 0
        self.animation_index = 0
        self.start_y = position["y"]
        self.image = ITEMS["star"][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.rising = True

    def animate(self):
        self.animation_index += 0.1
        self.image = ITEMS["star"][int(self.animation_index) % 3]

    def check_player_collision(self):
        if touches_mario(self.rect):
            mario.invincible = True
            mario.transformation = "invincible"
            mario.transformation_timer = 0
            add_score(POINTS["power_up"], self.rect.centerx, self.rect.top)
            music_manager.play("invincibility")
            self.kill()
        if self.rect.top > 600 or self.rect.right < camera_x - 100:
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
        if not mario.dead:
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
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class BrickPiece(pygame.sprite.Sprite):
    def __init__(self, image, x, y, velocity_x, gravity):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocity_x = velocity_x
        self.gravity = gravity
        self.despawn_y = y + random.randint(20, 80)

    def update(self, camera_x, level):
        if not mario.dead:
            self.rect.x += self.velocity_x
            self.gravity += 1
            self.rect.y += self.gravity
            if self.rect.top > self.despawn_y:
                self.kill()
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class ScorePopup(pygame.sprite.Sprite):
    def __init__(self, text, x, y, rise=120, color=WHITE):
        super().__init__()
        self.image = font_score.render(str(text), False, color)
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.rise = rise             # pixels it floats up (120 = 3 blocks), None = moved from outside
        self.rise_speed = 2
        self.risen = 0

    def update(self, camera_x, level):
        if not mario.dead:
            if self.rise is not None:
                self.rect.y -= self.rise_speed
                self.risen += self.rise_speed
                if self.risen >= self.rise:
                    self.kill()
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Firework(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.frames = list(ITEMS["firework"].values())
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
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Platform(pygame.sprite.Sprite):
    # The "-" platforms go up and down, the "_" platforms go left and right. They start in the middle of their path.
    # Mario can jump through them from below and land on top of them, they turn around when they touch a solid block.
    speed = 2
    vertical_range_tiles = 5
    lateral_range_tiles = 3

    def __init__(self, position, moves_vertically):
        super().__init__()
        self.image = ITEMS["platform"]["big"]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))
        self.start_x = self.rect.x
        self.start_y = self.rect.y
        self.velocity_x = 0
        self.velocity_y = 0
        self.range_x = 0
        self.range_y = 0
        self.delta_x = 0            # how far it moved this frame, used to carry mario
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
        if mario.riding_platform is self and mario.pipe_state is None and mario.flag_state is None:
            mario.rect.x += self.delta_x
            mario.rect.y += self.delta_y

    def update(self, camera_x, level):
        if not mario.dead:
            self.move(level)
            self.carry_player()
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class FireString(pygame.sprite.Sprite):
    # The "F" block is the point it spins around, one end of the string stays in the center of that block.
    # Every rotation is made once and shared by all the fire strings, the masks make the hitbox follow the string.
    rotation_speed = 2          # degrees per frame, positive = counterclockwise
    player_hitbox_shrink = (-8, -8)
    frames = []

    def __init__(self, position):
        super().__init__()
        if not FireString.frames:
            FireString.build_frames()
        self.pivot = (position["x"] + TILE_WIDTH // 2, position["y"] + TILE_HEIGHT // 2)
        self.angle = 0
        self.image = self.frames[0]["image"]
        self.mask = self.frames[0]["mask"]
        self.rect = self.image.get_rect()
        self.place()

    @classmethod
    def build_frames(cls):
        for angle in range(360):
            rotated_image = pygame.transform.rotate(ITEMS["fire_string"], angle)
            cls.frames.append({"image": rotated_image, "mask": pygame.mask.from_surface(rotated_image)})

    def place(self):
        frame = self.frames[int(self.angle) % 360]
        self.image = frame["image"]
        self.mask = frame["mask"]
        half_length = ITEMS["fire_string"].get_width() / 2
        radians = math.radians(int(self.angle) % 360)
        center_x = self.pivot[0] + half_length * math.cos(radians)
        center_y = self.pivot[1] - half_length * math.sin(radians)
        self.rect = self.image.get_rect(center=(center_x, center_y))

    def check_player_collision(self):
        if touches_mario(self.rect) and not mario.invincible:
            player_hitbox = mario.rect.inflate(*self.player_hitbox_shrink)
            player_mask = pygame.mask.Mask(player_hitbox.size, fill=True)
            offset = (player_hitbox.x - self.rect.x, player_hitbox.y - self.rect.y)
            if self.mask.overlap(player_mask, offset):
                hurt_player()

    def update(self, camera_x, level):
        if not mario.dead:
            self.angle = (self.angle + self.rotation_speed) % 360
            self.place()
            self.check_player_collision()
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Enemy(pygame.sprite.Sprite):
    kill_points = 100
    no_push = False             # True = other enemies walk through it (flying paratroopas, piranha plants)

    def __init__(self):
        super().__init__()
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
        if touches_mario(self.rect):
            if mario.gravity > 0 and -5 < mario.rect.bottom - self.rect.top < 30:
                mario.gravity = -10
                self.squished = True
                self.animation_index = 0
                chain_score(STOMP_CHAIN, mario.stomp_chain, self.rect.centerx, self.rect.top)
                mario.stomp_chain += 1
            elif mario.invincible:
                add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                hurt_player()
        if self.rect.top > 600 or self.rect.right < camera_x - 100:
            self.kill()

    def collide_other_enemies(self):
        def can_collide(a, b):
            return a is not b and not b.flipped and not b.no_push and a.rect.colliderect(b.rect)
        hit = pygame.sprite.spritecollideany(self, enemies, can_collide)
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


class Goomba(Enemy):
    def __init__(self, position, theme):
        super().__init__()
        self.theme = theme
        self.animation_index = 0
        self.dead_index = 0
        self.image = ENEMIES["goomba"][theme]["walk"][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def update_squish(self):
        if self.squished:
            if self.dead_index == 0:
                self.image = ENEMIES["goomba"][self.theme]["squished"]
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
        self.image = ENEMIES["goomba"][self.theme]["walk"][int(self.animation_index) % 2]

    def move(self):
        self.velocity_x = 3 if self.velocity_x > 0 else -3

    def update(self, camera_x, level):
        if not mario.dead:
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
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Koopa(Enemy):
    kill_points = 200
    shell_speed = 8

    def __init__(self, position, theme):
        super().__init__()
        self.theme = theme
        self.direction = "left"
        self.animation_index = 0
        self.shell_chain = 0
        self.kick_grace = 0
        self.image = ENEMIES["koopa"][theme][self.direction][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def animate(self):
        self.animation_index += 0.1
        self.image = ENEMIES["koopa"][self.theme][self.direction][int(self.animation_index) % 2]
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
            self.image = ENEMIES["koopa"][self.theme]["shell"][int(self.animation_index)]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
            self.animation_index += 0.15
            self.velocity_x = 0

    def shell_collision(self):
        if not self.squished:
            if self.rect.right < camera_x - 100:
                self.kill()
            return
        if self.rect.top > 600 or self.rect.right < camera_x - 1000:
            self.kill()
            return
        if self.kick_grace > 0:
            self.kick_grace -= 1
        elif touches_mario(self.rect):
            stomping = mario.gravity > 0 and -5 < mario.rect.bottom - self.rect.top < 40
            if self.velocity_x == 0:
                mario.gravity = -10
                self.shell_chain = 0
                add_score(POINTS["kick_shell"], self.rect.centerx, self.rect.top)
                self.velocity_x = self.shell_speed if mario.rect.centerx < self.rect.centerx else -self.shell_speed
                self.kick_grace = 15
            elif stomping:
                mario.gravity = -10
                self.velocity_x = 0
                self.kick_grace = 15
                chain_score(STOMP_CHAIN, mario.stomp_chain, self.rect.centerx, self.rect.top)
                mario.stomp_chain += 1
            elif mario.invincible:
                add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
                return
            else:
                hurt_player()
        if self.velocity_x != 0:
            def can_hit(a, b):
                return a is not b and not b.flipped and not isinstance(b, Bowser) and a.rect.colliderect(b.rect)
            hit = pygame.sprite.spritecollideany(self, enemies, can_hit)
            if hit:
                chain_score(SHELL_CHAIN, self.shell_chain, hit.rect.centerx, hit.rect.top)
                self.shell_chain += 1
                hit.knock_out()

    def update(self, camera_x, level):
        if not mario.dead:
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
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Paratroopa(Koopa):
    #   "vertical"   (v) red one, flies up and down on the spot
    #   "hop"        (p) green one, walks left while hopping all the time
    #   "horizontal" (h) green one, flies left and right
    kill_points = 200
    hop_speed = 13
    fly_speed = 2
    fly_range_y = 80
    fly_range_x = 150

    def __init__(self, position, theme="ground", mode="vertical"):
        super().__init__(position, theme)
        self.mode = mode
        self.winged = True
        self.grace = 0
        self.direction = "left"
        self.animation_index = 0
        self.image = ENEMIES["paratroopa"][theme][self.direction][0]
        self.rect = self.image.get_rect(midbottom=(position["x"] + 25, position["y"] + 40))
        self.no_push = mode != "hop"
        self.base_x = self.rect.centerx
        self.base_y = self.rect.centery
        self.offset = 0
        self.fly_direction = -1

    def animate(self):
        if self.winged:
            self.animation_index += 0.1
            self.image = ENEMIES["paratroopa"][self.theme][self.direction][int(self.animation_index) % 2]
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
        self.image = ENEMIES["koopa"][self.theme][self.direction][0]
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def fly_vertical(self):
        self.offset += self.fly_direction * self.fly_speed
        if abs(self.offset) >= self.fly_range_y:
            self.fly_direction = -self.fly_direction
        self.rect.centery = self.base_y + self.offset
        self.direction = "left" if mario.rect.centerx < self.rect.centerx else "right"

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
        if self.grace > 0:
            self.grace -= 1
            return
        if not self.winged:
            super().check_player_collision()
            return
        if touches_mario(self.rect):
            if mario.gravity > 0 and -5 < mario.rect.bottom - self.rect.top < 30:
                mario.gravity = -10
                chain_score(STOMP_CHAIN, mario.stomp_chain, self.rect.centerx, self.rect.top)
                mario.stomp_chain += 1
                self.lose_wings()
            elif mario.invincible:
                add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                hurt_player()
        if self.rect.top > 600 or self.rect.right < camera_x - 100:
            self.kill()

    def update(self, camera_x, level):
        if self.winged:
            if not mario.dead:
                self.animate()
                if self.mode == "hop":
                    self.hop(level)
                elif self.mode == "horizontal":
                    self.fly_horizontal()
                else:
                    self.fly_vertical()
                self.check_player_collision()
            screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))
        else:
            super().update(camera_x, level)


class PiranhaPlant(Enemy):
    kill_points = 200
    no_push = True
    height = 60
    rise_speed = 2
    hidden_frames = 60
    up_frames = 50
    safe_distance = 100      

    def __init__(self, position, theme="ground"):
        super().__init__()
        self.theme = theme
        self.animation_index = 0
        self.image = ENEMIES["piranha"][theme][0]
        self.pipe_top = position["y"] + 40
        self.pipe_center = position["x"] + 50
        self.rect = pygame.Rect(self.pipe_center - 25, self.pipe_top, 50, self.height)
        self.state = "hidden"
        self.timer = self.hidden_frames

    def animate(self):
        self.animation_index += 0.1
        self.image = ENEMIES["piranha"][self.theme][int(self.animation_index) % 2]

    def move(self):
        if self.state == "hidden":
            if self.timer > 0:
                self.timer -= 1
            elif abs(mario.rect.centerx - self.pipe_center) >= self.safe_distance:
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
        if self.rect.right < camera_x - 100:
            self.kill()
            return
        if self.state == "hidden":
            return
        if touches_mario(self.rect.inflate(-16, -4)):
            if mario.invincible:
                add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                hurt_player()

    def update(self, camera_x, level):
        if not mario.dead:
            self.animate()
            self.move()
            self.check_player_collision()
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.bottom - self.image.get_height()))


class BowserFlame(pygame.sprite.Sprite):
    speed = 4
    vertical_speed = 1

    def __init__(self, position, direction, target_y):
        super().__init__()
        self.direction = direction
        self.target_y = target_y
        self.animation_index = 0
        self.velocity_x = -self.speed if direction == "left" else self.speed
        self.image = ENEMIES["bowser_flame"][direction][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def animate(self):
        self.animation_index += 0.2
        self.image = ENEMIES["bowser_flame"][self.direction][int(self.animation_index) % 2]

    def move(self):
        self.rect.x += self.velocity_x
        if self.rect.y < self.target_y:
            self.rect.y = min(self.rect.y + self.vertical_speed, self.target_y)
        elif self.rect.y > self.target_y:
            self.rect.y = max(self.rect.y - self.vertical_speed, self.target_y)

    def check_player_collision(self):
        if touches_mario(self.rect.inflate(-8, -8)) and not mario.invincible:
            hurt_player()

    def update(self, camera_x, level):
        if not mario.dead:
            self.animate()
            self.move()
            self.check_player_collision()
            if self.rect.right < camera_x - 100 or self.rect.left > camera_x + 900:
                self.kill()
                return
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


class Bowser(Enemy):
    kill_points = 5000
    no_push = True
    max_health = 5
    walk_speed = 1
    jump_power = 11
    breath_frames = 50 
    flame_at_frame = 25         # the flame leaves the mouth when the breath timer reaches this
    activate_distance = 800
    hitbox_shrink = (-30, -10)

    def __init__(self, position, bridge_range):
        super().__init__()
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
        self.image = ENEMIES["bowser"][self.direction][0]
        self.rect = self.image.get_rect(topleft=(position["x"], position["y"]))

    def animate(self):
        self.animation_index += 0.1
        name = ("fire_" if self.breath_timer > 0 else "") + self.direction
        self.image = ENEMIES["bowser"][name][int(self.animation_index) % 2]
        self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def face_mario(self):
        self.direction = "left" if mario.rect.centerx < self.rect.centerx else "right"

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
            x = self.rect.left - ENEMIES["bowser_flame"]["left"][0].get_width()
        else:
            x = self.rect.right
        y = self.rect.top + 20
        target_y = self.rect.bottom - random.choice((30, 70, 110))     # low, middle or high flame
        bowser_flames.add(BowserFlame({"x": x, "y": y}, self.direction, target_y))
        SOUNDS["fire"].play()

    def act(self):
        self.face_mario()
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
            add_score(self.kill_points, self.rect.centerx, self.rect.top)
            self.knock_out()

    def knock_out(self):
        self.flipped = True
        self.gravity = -10
        self.image = pygame.transform.flip(self.image, False, True)
        SOUNDS["kick_kill"].play()

    def fall_off_bridge(self):
        if self.flipped or self.falling:
            return
        self.falling = True
        self.gravity = 0
        self.breath_timer = 0
        add_score(self.kill_points, self.rect.centerx, self.rect.top)
        SOUNDS["bowser_fall"].play()

    def check_player_collision(self):
        if touches_mario(self.rect.inflate(*self.hitbox_shrink)):
            if mario.invincible:
                add_score(self.kill_points, self.rect.centerx, self.rect.top)
                self.knock_out()
            else:
                hurt_player()

    def update(self, camera_x, level):
        if not mario.dead:
            if self.flipped or self.falling:
                self.apply_gravity()
                if self.rect.top > 600:
                    self.kill()
            else:
                if self.rect.left < camera_x + self.activate_distance:
                    self.act()
                self.apply_gravity()
                self.collide_y(level)
        screen.blit(self.image, (self.rect.x - camera_x, self.rect.y))


ENEMY_TILES = {
    "g": lambda position, theme: Goomba(position, theme),
    "t": lambda position, theme: Koopa(position, theme),
    "v": lambda position, theme: Paratroopa(position, theme, "vertical"),
    "p": lambda position, theme: Paratroopa(position, theme, "hop"),
    "h": lambda position, theme: Paratroopa(position, theme, "horizontal"),
    "q": lambda position, theme: PiranhaPlant(position, theme),
}


class Level:
    def __init__(self, level_name):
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
        self.princess_rect = None
        self.castle_column = 0
        self.flagpole_tiles = []
        self.solid_rects = []
        self.hidden_rects = []
        self.lava_rects = []
        self.bridge_tiles = []
        self.platforms = pygame.sprite.Group()
        self.fire_strings = pygame.sprite.Group()
        self.bowser_spawn = None
        self.bowser_range = None
        self.bowser_spawned = False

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
                    self.princess_rect = ENEMIES["princes"].get_rect(midbottom=(x + TILE_WIDTH // 2, y + TILE_HEIGHT))
                if tile == "K":
                    self.bridge_tiles.append((col_index, row_index))
                if tile == "N":
                    self.lava_rects.append(tile_rect)
                if tile == "F":
                    self.fire_strings.add(FireString({"x": x, "y": y}))
                if tile == "U":
                    self.hidden_rects.append(tile_rect)
                elif tile in SOLID_TILES: # blok is surf
                    self.solid_rects.append(tile_rect)

        if self.bridge_tiles:
            first_bridge_col = min(col for col, row in self.bridge_tiles)
            last_bridge_col = max(col for col, row in self.bridge_tiles)
            bridge_row = self.bridge_tiles[0][1]
            bowser_width = ENEMIES["bowser"]["left"][0].get_width()
            bowser_height = ENEMIES["bowser"]["left"][0].get_height()
            bridge_left = first_bridge_col * TILE_WIDTH
            bridge_right = (last_bridge_col + 1) * TILE_WIDTH
            self.bowser_range = (bridge_left, bridge_right)
            self.bowser_spawn = {"x": bridge_right - bowser_width - TILE_WIDTH, "y": bridge_row * TILE_HEIGHT - bowser_height}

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
            if row > 0 and self.layout[row - 1][column] == "q":        # the text goes above the piranha plant
                top -= PiranhaPlant.height
        else:
            top = (row - 1) * TILE_HEIGHT                              # lateral pipes are entered from the lower tile
        return pipe["label"], column * TILE_WIDTH + TILE_WIDTH, top

    def draw_pipe_labels(self):
        for text, center_x, top in self.pipe_labels:
            image = pipe_label_image(text)
            screen.blit(image, image.get_rect(midbottom=(center_x - camera_x, top - 6)))

    def create_platforms(self):
        for row_index, row in enumerate(self.layout):
            for col_index, tile in enumerate(row):
                if tile not in LATERAL_PIPE_LEFT_NEIGHBOR:
                    continue
                is_pipe_part = col_index > 0 and row[col_index - 1] == LATERAL_PIPE_LEFT_NEIGHBOR[tile]
                if is_pipe_part:
                    continue
                position = {"x": col_index * TILE_WIDTH, "y": row_index * TILE_HEIGHT}
                self.platforms.add(Platform(position, tile == VERTICAL_PLATFORM_TILE))
                row[col_index] = "."

    def draw_coin_pops(self):
        for coin in self.coin_pops[:]:
            coin["velocity_y"] += 0.9
            coin["y"] += coin["velocity_y"]
            coin["animation_index"] += 0.2
            image = ITEMS["coin"][int(coin["animation_index"]) % 4]
            screen.blit(image, (coin["x"] + 4 - camera_x, coin["y"]))
            if coin["velocity_y"] > 9:         # fell back near the block
                self.coin_pops.remove(coin)

    def display_level(self, layer):
        first_col = max(0, camera_x // TILE_WIDTH)
        last_col = first_col + screen_rect.width // TILE_WIDTH + 1
        for row_index, row in enumerate(self.layout): # enumarate gives two values (index, item)
            for col_index in range(first_col, min(last_col, len(row) - 1) + 1):
                tile = row[col_index]
                if tile in "Zo":
                    continue
                if (tile in BEHIND_PLAYER_TILES) != (layer == "back"):
                    continue
                sprite = BLOCKS[self.theme].get(tile)
                if sprite is None:
                    continue
                screen.blit(sprite, (col_index * TILE_WIDTH - camera_x, row_index * TILE_HEIGHT))
        if layer == "back":
            if self.princess_rect:
                screen.blit(ENEMIES["princes"], (self.princess_rect.x - camera_x, self.princess_rect.y))
        elif self.flag_rect:
            screen.blit(self.flag, (self.flag_rect.x - camera_x, self.flag_rect.y))

    def spawn_enemies(self):                   # TODO TODO TODO TODO TODO TODO TODO TODO TODO TODO
        first_col = camera_x // TILE_WIDTH     # make so that it checks what tiles are on screen
        last_col = (camera_x + screen_rect.width) // TILE_WIDTH      # so that if theres a g or other lowercase letter
        for row_index, row in enumerate(self.layout):                # it transforms that into "." and adds enemie to group
            for col_index in range(first_col, min(last_col, len(row) - 1) + 1):
                build_enemy = ENEMY_TILES.get(row[col_index])
                if build_enemy:
                    row[col_index] = "."
                    position = {"x": col_index * TILE_WIDTH, "y": row_index * TILE_HEIGHT}
                    enemies.add(build_enemy(position, self.sprite_theme))

    def spawn_bowser(self):
        if self.bowser_spawn is None or self.bowser_spawned:
            return
        half_level = len(self.layout[0]) * TILE_WIDTH // 2
        if mario.rect.centerx >= half_level:
            self.bowser_spawned = True
            enemies.add(Bowser(self.bowser_spawn, self.bowser_range))

    def break_brick(self, brick_x, brick_y):
        brick_sprite = BLOCKS[self.theme]["B"]
        piece_width = brick_sprite.get_width() // 2
        piece_height = brick_sprite.get_height() // 2
        # (offset_x, offset_y, velocity_x, gravity) for each quarter of the brick
        pieces = [
            (0, 0, -4, -14),
            (piece_width, 0, 4, -14),
            (0, piece_height, -3, -9),
            (piece_width, piece_height, 3, -9),
        ]
        for offset_x, offset_y, velocity_x, gravity in pieces:
            piece_image = brick_sprite.subsurface((offset_x, offset_y, piece_width, piece_height))
            brick_pieces.add(BrickPiece(piece_image, brick_x + offset_x, brick_y + offset_y, velocity_x, gravity))
        above_brick = pygame.Rect(brick_x, brick_y - 10, TILE_WIDTH, 10)
        for enemy in enemies:
            if isinstance(enemy, Goomba) and not enemy.squished and not enemy.flipped:
                if enemy.rect.colliderect(above_brick):
                    enemy.knock_out()

    def remove_bridge(self):
        self.solid_rects = [rect for rect in self.solid_rects if self.tile_at(rect) != "K"]
        for row in self.layout:
            for col_index, tile in enumerate(row):
                if tile == "K":
                    row[col_index] = "."
        bowser_flames.empty()
        for enemy in enemies:
            if isinstance(enemy, Bowser):
                enemy.fall_off_bridge()

    def update(self):
        self.draw_coin_pops()
        self.spawn_enemies()
        self.spawn_bowser()
        enemies.update(camera_x, self)
        bowser_flames.update(camera_x, self)
        power_ups.update(camera_x, self)
        starmen.update(camera_x, self)
        fireballs.update(camera_x, self)
        brick_pieces.update(camera_x, self)
        self.platforms.update(camera_x, self)
        self.display_level("front")
        self.draw_pipe_labels()
        self.fire_strings.update(camera_x, self)
        firework_sprites.update(camera_x, self)
        score_popups.update(camera_x, self)


def load_player_sprites():
    sprite_sets = {
        "normal": ("Normal", (38, 40), ["grab", "jump", "stand"]),
        "big": ("Big", (50, 80), ["grab", "jump", "stand"]),
        "powerup": ("PowerUp", (50, 80), ["attack", "grab", "jump", "stand"]),
    }
    sprites = {}
    for size, (folder, dimensions, states) in sprite_sets.items():
        prefix = f"mario_{size}"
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
    sprites["normal"]["squished"] = load_item(f"{BASE_DIR}/Sprites/Player/Normal/mario_squished.png", (38, 40))
    return sprites


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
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
        fireball_width = ITEMS["fireball"].get_width()
        if self.direction == "right":
            fireball_x = self.rect.right
        else:
            fireball_x = self.rect.left - fireball_width
        fireballs.add(Fireball({"x": fireball_x, "y": self.rect.top + 30}, self.direction, self.velocity_x))
        SOUNDS["fireball"].play()
        self.attack_timer = 8

    def player_input(self):
        keys = pygame.key.get_pressed()
        run_pressed = keys[pygame.K_RSHIFT] or keys[pygame.K_LSHIFT]

        if run_pressed and not self.fire_button_held and self.size == "powerup" and not keys[pygame.K_DOWN]:
            if len(fireballs) < Fireball.max_on_screen:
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
            SOUNDS["small_jump"].play()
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

    def death(self): # FIXME when adding enemie collision i can either do that here or move this somewhere else
        if self.rect.top >= 540 and not self.death_sound_played and self.pipe_state is None:
            self.size = "normal"
            self.dead = True
        if self.dead and not self.death_sound_played:
            self.size = "normal"
            self.gravity = -15
            SOUNDS["death"].play()
            music_manager.stop()
            self.death_sound_played = True
            self.image = self.sprites[self.size]["squished"]
            self.rect = self.image.get_rect(midbottom=self.rect.midbottom)

    def animate_transformation(self):
        if self.transformation is None:
            return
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
                if music_manager.current_track_name != "course_clear":
                    music_manager.play(current_music)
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

    def update_damage_invincibility(self):    # add flashing why state TODO TODO TODO TODO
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
        SOUNDS["pipe"].play()
        music_manager.stop()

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
        global camera_x, current_music
        destination = self.pipe_destination
        if "level" in destination:
            load_level(destination["level"])
            return
        theme_name = self.return_theme if destination["theme"] == "return" else destination["theme"]
        theme = THEMES[theme_name]
        level.theme = theme_name
        sky.fill(theme["sky_color"])
        current_music = theme["music"]
        music_manager.play("invincibility" if self.invincible else current_music)
        enemies.empty()
        fireballs.empty()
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
            camera_x = destination.get("camera_x", max(0, self.rect.centerx - 400))
        else:
            self.rect = self.image.get_rect(midbottom=destination["spawn"])
            self.pipe_state = None
            camera_x = destination.get("camera_x", max(0, self.rect.centerx - 400))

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
        global coin_brick_timer, hit_coin_brick
        if hit_coin_brick:
            coin_brick_timer += 1
            if coin_brick_timer >= 240:
                hit_coin_brick = False
                coin_brick_timer = 0
                for block_x, block_y in coin_bricks:
                    level.layout[block_y // TILE_HEIGHT][block_x // TILE_WIDTH] = "D"
                coin_bricks.clear()

    def coin_collect(self, level):           # this is separatly cause maybe i'll want to add coins that
        global COINS          # you don't start the level with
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
                    collect_coin()
                    SOUNDS["coin"].play()

    def hit_block_from_below(self, level, block, tile):
        global coin_brick_timer, hit_coin_brick
        column = block.x // TILE_WIDTH
        row = block.y // TILE_HEIGHT
        position = {"x": block.x, "y": block.y}
        if tile in "?MU":
            level.layout[row][column] = "D"
            if tile == "U":
                level.hidden_rects.remove(block)
                level.solid_rects.append(block)
                power_ups.add(PowerUp("one_up", level.sprite_theme, position))
                SOUNDS["item"].play()
            elif tile == "?":
                SOUNDS["coin"].play()
                level.coin_pops.append({"x": block.x + 13, "y": block.y - 40, "velocity_y": -12, "animation_index": 0.0})
                collect_coin(block.centerx, block.top)
            else:
                kind = "fire_flower" if self.size in BIG_SIZES else "mushroom"
                SOUNDS["item"].play()
                power_ups.add(PowerUp(kind, level.sprite_theme, position))
        elif tile == "S":
            level.layout[row][column] = "D"
            starmen.add(Starman(position))
            SOUNDS["item"].play()
        elif tile == "B" and self.size in BIG_SIZES:
            level.layout[row][column] = "."
            level.solid_rects.remove(block)
            level.break_brick(block.x, block.y)
            add_score(POINTS["brick"], 0, 0, popup=False)
            SOUNDS["brick"].play()
        elif tile == "C" and coin_brick_timer < 240:
            hit_coin_brick = True
            SOUNDS["coin"].play()
            level.coin_pops.append({"x": block.x + 13, "y": block.y - 40, "velocity_y": -12, "animation_index": 0.0})
            collect_coin(block.centerx, block.top)
            coin_bricks.append([block.x, block.y])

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
        # check for collision for every block in level_layout
        # on x and y axis separetly and push his rect on that axis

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
            music_manager.stop()
            music_manager.play("world_clear", 0)

    def move_camera(self):
        global camera_x
        if self.rect.centerx - camera_x > 400 and not self.camera_locked:
            camera_x = self.rect.centerx - 400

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
        layout = level.layout
        col = self.rect.centerx // TILE_WIDTH
        row = self.rect.centery // TILE_HEIGHT
        if 0 <= row < len(layout) and 0 <= col < len(layout[row]):
            if layout[row][col] in "Zo":
                rows = [r for r in range(len(layout)) if col < len(layout[r]) and layout[r][col] in "Zo"]
                self.pole_x = col * TILE_WIDTH + 25
                self.pole_bottom = (max(rows) + 1) * TILE_HEIGHT

                points = flag_points(self.pole_bottom - self.rect.bottom)
                add_score(points, 0, 0, popup=False)
                self.flag_start_bottom = level.flag_rect.bottom
                self.flag_popup = ScorePopup(points, self.pole_x + 55, self.pole_bottom, rise=None)
                score_popups.add(self.flag_popup)
                self.fireworks = TIME % 10 if TIME % 10 in (1, 3, 6) else 0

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

                music_manager.stop()
                SOUNDS["flagpole"].play()

    def flag_cutscene(self, level):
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
                music_manager.play("course_clear", 0)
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
            if self.on_ground and (level.princess_rect is None or self.rect.right >= level.princess_rect.left - PRINCESS_STOP_GAP):
                self.velocity_x = 0
                self.state = "stand"
                self.animate()
                self.rect = self.image.get_rect(midbottom=self.rect.midbottom)
                self.flag_state = "princess"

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
        if self.rect.left < camera_x:
            self.rect.left = camera_x


class MusicManager:
    def __init__(self):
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
            "mario_name_entry": f"{music_folder}/19. Mario Name Entry (Vs. Super Mario Bros.).mp3",
        }
        self.current_track_name = None

    def play(self, track_name, loops=-1):
        if track_name not in self.tracks:
            return
        key = track_name + hurry_suffix
        if key not in self.tracks:      # no hurry version (course_clear etc.)
            key = track_name
        if self.current_track_name != key:
            pygame.mixer.music.load(self.tracks[key])
            pygame.mixer.music.play(loops=loops)
            self.current_track_name = key

    def stop(self):
        pygame.mixer.music.stop()
        self.current_track_name = None


def recolor_surface(surface, color):
    pixels = pygame.PixelArray(surface)
    pixels.replace(color, SKY_BLUE)
    del pixels


def tint_surface(surface, color):
    tinted = surface.copy()
    tinted.fill(color, special_flags=pygame.BLEND_RGB_MULT)
    return tinted


def display_castle(level):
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
        screen.blit(image, (rect.x - camera_x, rect.y))


def display_flagpole(level):
    for x, y, tile in level.flagpole_tiles:
        screen.blit(BLOCKS["ground"][tile], (x - camera_x, y))


def draw_ui(show_time=True):
    mario_txt = font.render("MARIO", False, WHITE)
    score_txt = font.render(f"{SCORE:06d}", False, WHITE)
    coins_txt = font.render(f"x{COINS:02d}", False, WHITE)
    world_txt = font.render("WORLD", False, WHITE)
    world_num = font.render(WORLD_NAME, False, WHITE)
    time_txt = font.render("TIME", False, WHITE)
    time_num = font.render(f"{TIME:03d}" if show_time else "", False, WHITE)

    screen.blit(mario_txt, (60, 15))
    screen.blit(score_txt, (60, 45))
    screen.blit(ui_coin, (270, 52))
    screen.blit(coins_txt, (290, 45))
    screen.blit(world_txt, (440, 15))
    screen.blit(world_num, (465, 45))
    screen.blit(time_txt, (620, 15))
    screen.blit(time_num, (635, 45))


def tick_time():
    global TIME, time_counter, hurry_suffix
    if mario.dead or mario.flag_state is not None:
        return
    time_counter += 1
    if time_counter >= 24:               # 1 in game second = 24 frames like the original
        time_counter = 0
        TIME -= 1
        if TIME <= 100 and hurry_suffix == "":
            hurry_suffix = "_hurry"
            SOUNDS["hurry_up"].play()
            music_manager.stop()
        if TIME < 95 and mario.pipe_state is None:
            music_manager.play("invincibility" if mario.invincible else current_music)
        if TIME <= 0:
            TIME = 0
            mario.dead = True


def add_score(points, x, y, popup=True):
    global SCORE
    SCORE += points
    if popup:
        score_popups.add(ScorePopup(points, x, y))


def hurt_player():
    if not mario.damage_invincible:
        if mario.size in BIG_SIZES:
            mario.size = "normal"
            mario.state = "stand"
            mario.damage_invincible = True
            mario.transformation = "small_inv"
            mario.transformation_timer = 0
        else:
            mario.dead = True


def give_one_up(x, y):
    mario.lives += 1
    SOUNDS["one_up"].play()
    score_popups.add(ScorePopup("1UP", x, y, color=(0, 255, 0)))


def chain_score(chain, step, x, y):
    if step < len(chain):
        add_score(chain[step], x, y)
    else:
        give_one_up(x, y)


def collect_coin(x=None, y=None):
    global COINS
    COINS += 1
    add_score(POINTS["coin"], x, y, popup=x is not None)
    if COINS >= 100:
        COINS = 0
        give_one_up(mario.rect.centerx, mario.rect.top)


def flag_points(height):
    height = max(height, 0)
    for min_height, points in FLAG_POINTS:
        if height >= min_height:
            return points


def tally_time():
    global TIME, time_counter
    if mario.flag_state == "done" and TIME > 0:
        time_counter += 1
        if time_counter >= 2:
            time_counter = 0
            TIME -= 1
            add_score(POINTS["time_second"], 0, 0, popup=False)
            SOUNDS["beep"].play()


def draw_death_screen():
    screen.fill((0, 0, 0))
    draw_ui(show_time=False)
    if mario.lives > 0:
        world_txt = font.render(f"WORLD {WORLD_NAME}", False, WHITE)
        screen.blit(world_txt, world_txt.get_rect(center=(400, 230)))
        mario_img = mario.sprites["normal"]["right"]["stand"]
        screen.blit(mario_img, mario_img.get_rect(center=(335, 310)))
        lives_txt = font.render(f"x   {mario.lives}", False, WHITE)
        screen.blit(lives_txt, lives_txt.get_rect(midleft=(380, 310)))
    else:
        over_txt = font.render("GAME OVER", False, WHITE)
        screen.blit(over_txt, over_txt.get_rect(center=(400, 280)))

def pause_available():
    return playing and not free_mode and not showing_death_screen and not mario.dead and mario.rect.y < 1000


def start_pause():
    global paused, pause_selected, pause_background
    pause_background = screen.copy()          # the last frame drawn, frozen behind the overlay
    paused = True
    pause_selected = 0


def resume_game():
    global paused
    paused = False


def exit_to_main_menu():
    global paused, playing
    paused = False
    playing = False
    pygame.mixer.stop()
    pygame.mixer.music.unpause()
    music_manager.stop()


def handle_pause_key(key):
    global pause_selected
    if key == pygame.K_UP:
        pause_selected = (pause_selected - 1) % len(PAUSE_OPTIONS)
    elif key == pygame.K_DOWN:
        pause_selected = (pause_selected + 1) % len(PAUSE_OPTIONS)
    elif key == pygame.K_ESCAPE:
        resume_game()
    elif key in (pygame.K_RETURN, pygame.K_SPACE):
        if pause_selected == 0:
            resume_game()
        else:
            exit_to_main_menu()


def draw_pause():
    screen.blit(pause_background, (0, 0))
    screen.blit(pause_overlay, (0, 0))
    for index, label in enumerate(PAUSE_OPTIONS):
        selected = index == pause_selected
        text = (font_pause_selected if selected else font).render(label, False, WHITE)
        text_rect = text.get_rect(center=(screen_rect.centerx, PAUSE_OPTION_Y[index]))
        screen.blit(text, text_rect)
        if selected:
            screen.blit(pause_arrow_image, pause_arrow_image.get_rect(midright=(text_rect.left - PAUSE_ARROW_GAP, text_rect.centery)))

def load_level(level_name):
    global current_level, current_level_name, camera_x, current_music, TIME, time_counter, WORLD_NAME
    global firework_timer, fireworks_launched, hurry_suffix, level_end_timer, ending_timer
    global hit_coin_brick, coin_brick_timer

    level_data = LEVELS[level_name]
    current_level_name = level_name
    WORLD_NAME = level_name

    mario.state = "stand"
    mario.direction = "right"
    mario.animation_index = 0
    mario.transformation_timer = 0
    mario.image = mario.sprites[mario.size]["right"]["stand"]
    mario.rect = mario.image.get_rect(midbottom=level_data["start_position"])
    mario.gravity = 0
    mario.velocity_x = 0
    mario.dead = False
    mario.transformation = None
    mario.pipe_state = None
    mario.pipe_timer = 0
    mario.camera_locked = False
    mario.damage_timer = 0
    mario.flag_state = None
    mario.flag_timer = 0
    mario.stomp_chain = 0
    mario.flag_popup = None
    mario.damage_invincible = False
    mario.death_sound_played = False
    mario.invincible = False
    mario.on_ground = False
    mario.riding_platform = None
    mario.attack_timer = 0
    mario.fire_button_held = False
    mario.fireworks = 0

    firework_sprites.empty()
    firework_timer = 0
    fireworks_launched = 0
    level_end_timer = 0
    ending_timer = 0
    hurry_suffix = ""
    hit_coin_brick = False
    coin_brick_timer = 0
    coin_bricks.clear()

    current_level = Level(level_name)
    enemies.empty()
    bowser_flames.empty()
    power_ups.empty()
    starmen.empty()
    fireballs.empty()
    brick_pieces.empty()
    score_popups.empty()

    camera_x = 0
    theme = THEMES[level_data["theme"]]
    sky.fill(theme["sky_color"])
    TIME = 400
    time_counter = 0
    current_music = theme["music"]
    music_manager.play(current_music)


def reset_game():
    global COINS, SCORE
    if mario.lives <= 0:
        mario.lives = 3
        COINS = 0
        SCORE = 0
    mario.size = "normal"
    load_level(current_level_name)


def check_level_end():
    global level_end_timer, playing
    if mario.flag_state == "done" and TIME == 0 and fireworks_launched >= mario.fireworks:
        level_end_timer += 1
        if level_end_timer >= LEVEL_END_DELAY_FRAMES:
            next_level_name = NEXT_LEVEL[current_level_name]
            if next_level_name is None:
                music_manager.stop()
                playing = False
            else:
                load_level(next_level_name)


def pipe_label_image(text):
    if text not in PIPE_LABEL_IMAGES:
        white = font_label.render(text, False, WHITE)
        shadow = font_label.render(text, False, BLACK)
        image = pygame.Surface((white.get_width() + 2, white.get_height() + 2), pygame.SRCALPHA)
        image.blit(shadow, (2, 2))
        image.blit(white, (0, 0))
        PIPE_LABEL_IMAGES[text] = image
    return PIPE_LABEL_IMAGES[text]


def draw_ending_message():
    lines = [font_ending.render(line, False, WHITE) for line in ENDING_LINES]
    line_gap = 20
    padding = 20
    text_height = sum(line.get_height() for line in lines) + line_gap * (len(lines) - 1)
    text_width = max(line.get_width() for line in lines)
    box = pygame.Rect(0, 0, text_width + padding * 2, text_height + padding * 2)
    box.center = (screen_rect.centerx, 200)
    pygame.draw.rect(screen, BLACK, box)
    y = box.top + padding
    for line in lines:
        screen.blit(line, line.get_rect(midtop=(screen_rect.centerx, y)))
        y += line.get_height() + line_gap


def update_ending():
    global ending_timer, playing
    if mario.flag_state != "princess":
        return
    ending_timer += 1
    if ending_timer >= ENDING_DELAY_FRAMES:
        draw_ending_message()
    if ending_timer >= ENDING_DELAY_FRAMES + ENDING_MESSAGE_FRAMES:
        music_manager.stop()
        playing = False


def fit_font(lines, max_size=30):
    size = max_size
    while size > 8 and max(pygame.font.Font(FONT_PATH, size).size(line)[0] for line in lines) > screen_rect.width - 80:
        size -= 1
    return pygame.font.Font(FONT_PATH, size)


def ending_accepts_key():
    return playing and not free_mode and not showing_death_screen and mario.flag_state == "princess" and ending_timer >= ENDING_DELAY_FRAMES + FREE_MODE_UNLOCK_FRAMES


def start_free_mode():
    global free_mode, ending_timer, camera_x
    free_mode = True
    ending_timer = 0
    camera_x = 0
    enemies.empty()
    bowser_flames.empty()
    fireballs.empty()
    mario.velocity_x = 0
    mario.gravity = 0
    mario.direction = "right"
    mario.state = "stand"
    mario.attack_timer = 0
    mario.invincible = False
    mario.transformation = None
    mario.damage_invincible = False
    mario.image = mario.sprites[mario.size]["right"]["stand"]
    mario.rect = mario.image.get_rect(midbottom=(screen_rect.centerx, FREE_MODE_FLOOR_Y))
    mario.on_ground = True
    music_manager.play("mario_name_entry")


def leave_free_mode():
    global free_mode, playing
    free_mode = False
    playing = False
    fireballs.empty()
    music_manager.stop()


def set_free_mode_size(size):
    mario.size = size
    mario.state = "stand"
    mario.image = mario.sprites[size][mario.direction]["stand"]
    mario.rect = mario.image.get_rect(midbottom=mario.rect.midbottom)


def update_free_mode():
    mario.player_input()
    mario.rect.x += mario.velocity_x
    if mario.rect.left < 0:
        mario.rect.left = 0
        mario.velocity_x = 0
    elif mario.rect.right > screen_rect.width:
        mario.rect.right = screen_rect.width
        mario.velocity_x = 0
    mario.apply_gravity()
    if mario.rect.bottom >= FREE_MODE_FLOOR_Y:
        mario.rect.bottom = FREE_MODE_FLOOR_Y
        mario.gravity = 0
        mario.on_ground = True
    else:
        mario.on_ground = False
    mario.apply_friction()
    if not mario.on_ground:
        mario.state = "jump"
    elif mario.state == "jump":
        mario.state = "stand"
    mario.animate()
    mario.rect = mario.image.get_rect(midbottom=mario.rect.midbottom)
    if mario.rect.colliderect(free_mode_collectable_rect):
        start_fnf()


def draw_free_mode():
    screen.fill(BLACK)
    y = 30
    for line in FREE_MODE_LINES:
        text = font_free.render(line, False, WHITE)
        screen.blit(text, text.get_rect(midtop=(screen_rect.centerx, y)))
        y += text.get_height() + 15
    if fnf_last_result:
        result_text = font_score.render(f"LAST: {fnf_last_result[0]}  BEST COMBO: {fnf_last_result[1]}", False, WHITE)
        screen.blit(result_text, result_text.get_rect(midtop=(screen_rect.centerx, y + 5)))
    screen.blit(ITEMS["mushroom"]["1up"], free_mode_collectable_rect)
    screen.blit(mario.image, mario.rect)
    fireballs.update(0, FreeRoom)


def make_arrow_variant(arrow_image, color, alpha):
    colored_arrow = pygame.mask.from_surface(arrow_image).to_surface(setcolor=color + (255,), unsetcolor=(0, 0, 0, 0))
    colored_arrow.set_alpha(alpha)
    return colored_arrow


def start_fnf():
    global fnf_active, fnf_misses, fnf_spawn_timer, fnf_shake_timer, fnf_crouch_timer, fnf_saved_size, hurry_suffix
    global fnf_score, fnf_combo, fnf_max_combo, fnf_judgement_timer
    fnf_active = True
    fnf_saved_size = mario.size
    fnf_arrows.clear()
    fnf_target_flash_timers[:] = [0, 0, 0, 0]
    fnf_misses = 0
    fnf_score = 0
    fnf_combo = 0
    fnf_max_combo = 0
    fnf_judgement_timer = 0
    fnf_spawn_timer = FNF_START_DELAY_FRAMES
    fnf_shake_timer = 0
    fnf_crouch_timer = 0
    fireballs.empty()
    mario.size = "big"
    mario.direction = "right"
    mario.state = "stand"
    mario.velocity_x = 0
    mario.gravity = 0
    mario.on_ground = True
    mario.attack_timer = 0
    mario.image = mario.sprites["big"]["right"]["stand"]
    mario.rect = mario.image.get_rect(midbottom=(FNF_MARIO_X, FNF_FLOOR_Y))
    hurry_suffix = ""
    music_manager.stop()
    music_manager.play(random.choice(FNF_MUSIC_CHOICES), 0)


def end_fnf():
    global fnf_active, fnf_last_result
    fnf_active = False
    fnf_last_result = (fnf_score, fnf_max_combo)
    fnf_arrows.clear()
    mario.direction = "right"
    set_free_mode_size(fnf_saved_size)
    mario.rect = mario.image.get_rect(midbottom=(screen_rect.centerx, FREE_MODE_FLOOR_Y))
    mario.velocity_x = 0
    mario.gravity = 0
    mario.on_ground = True
    music_manager.stop()
    music_manager.play("mario_name_entry")


def show_judgement(text):
    global fnf_judgement, fnf_judgement_timer
    fnf_judgement = text
    fnf_judgement_timer = FNF_JUDGEMENT_FRAMES


def register_fnf_miss():
    global fnf_misses, fnf_shake_timer, fnf_spawn_timer, fnf_combo
    fnf_misses += 1
    fnf_combo = 0
    fnf_arrows.clear()
    fnf_shake_timer = FNF_SHAKE_FRAMES
    fnf_spawn_timer = FNF_RESET_DELAY_FRAMES
    show_judgement("MISS")
    SOUNDS["bump"].play()
    if fnf_misses >= FNF_MAX_MISSES:
        end_fnf()


def register_fnf_wrong_key():
    # pressed a lane with no arrow in range: combo breaks, score drops, partial miss
    # arrows are NOT cleared here so the song keeps flowing
    global fnf_misses, fnf_score, fnf_combo, fnf_shake_timer
    fnf_misses += FNF_WRONG_KEY_MISS_COST
    fnf_combo = 0
    fnf_score = max(0, fnf_score - FNF_WRONG_KEY_PENALTY)
    fnf_shake_timer = FNF_SHAKE_FRAMES
    show_judgement("WRONG KEY")
    SOUNDS["bump"].play()
    if fnf_misses >= FNF_MAX_MISSES:
        end_fnf()


def catch_arrow(lane):
    global fnf_score, fnf_combo, fnf_max_combo
    fnf_target_flash_timers[lane] = FNF_FLASH_FRAMES
    arrows_in_window = [arrow for arrow in fnf_arrows if arrow["lane"] == lane and abs(arrow["y"] - FNF_TARGET_Y) <= FNF_HIT_WINDOW]
    if not arrows_in_window:
        register_fnf_wrong_key()
        return
    closest_arrow = min(arrows_in_window, key=lambda arrow: abs(arrow["y"] - FNF_TARGET_Y))
    fnf_arrows.remove(closest_arrow)
    perfect = abs(closest_arrow["y"] - FNF_TARGET_Y) <= FNF_PERFECT_WINDOW
    multiplier = min(1 + fnf_combo // FNF_COMBO_STEP, FNF_MAX_MULTIPLIER)
    fnf_score += (FNF_HIT_SCORE + (FNF_PERFECT_BONUS if perfect else 0)) * multiplier
    fnf_combo += 1
    fnf_max_combo = max(fnf_max_combo, fnf_combo)
    show_judgement("PERFECT" if perfect else "GOOD")


def handle_fnf_key(key):
    global fnf_crouch_timer
    if key == pygame.K_SPACE:
        end_fnf()
    elif key in FNF_LANE_KEYS:
        fnf_crouch_timer = FNF_CROUCH_FRAMES
        catch_arrow(FNF_LANE_KEYS.index(key))

def draw_fnf_hud():
    score_text = font_score.render(f"SCORE {fnf_score}", False, WHITE)
    misses_text = font_score.render(f"MISSES {fnf_misses:g}/{FNF_MAX_MISSES}", False, WHITE)
    screen.blit(score_text, (20, 20))
    screen.blit(misses_text, (20, 50))
    if fnf_combo >= 2:
        multiplier = min(1 + fnf_combo // FNF_COMBO_STEP, FNF_MAX_MULTIPLIER)
        combo_text = font_score.render(f"COMBO {fnf_combo}  x{multiplier}", False, (255, 220, 0))
        screen.blit(combo_text, (20, 80))
    if fnf_judgement_timer > 0:
        color = FNF_JUDGEMENT_COLORS[fnf_judgement]
        judgement_text = font_score.render(fnf_judgement, False, color)
        screen.blit(judgement_text, judgement_text.get_rect(center=(screen_rect.centerx, FNF_TARGET_Y - 90)))

def update_fnf():
    global fnf_spawn_timer, fnf_shake_timer, fnf_crouch_timer, fnf_judgement_timer
    if not pygame.mixer.music.get_busy():
        end_fnf()
        return
    if fnf_judgement_timer > 0:
        fnf_judgement_timer -= 1
    if fnf_shake_timer > 0:
        fnf_shake_timer -= 1
    if fnf_crouch_timer > 0:
        fnf_crouch_timer -= 1
    for lane in range(len(FNF_LANE_KEYS)):
        if fnf_target_flash_timers[lane] > 0:
            fnf_target_flash_timers[lane] -= 1
    fnf_spawn_timer -= 1
    if fnf_spawn_timer <= 0:
        fnf_arrows.append({"lane": random.randrange(len(FNF_LANE_KEYS)), "y": FNF_SPAWN_Y})
        fnf_spawn_timer = random.choice(FNF_SPAWN_INTERVALS)
    for arrow in fnf_arrows:
        arrow["y"] += FNF_ARROW_SPEED
    if any(arrow["y"] - FNF_TARGET_Y > FNF_HIT_WINDOW for arrow in fnf_arrows):
        register_fnf_miss()


def draw_fnf():
    screen.fill(BLACK)
    shake_x = 0
    shake_y = 0
    if fnf_shake_timer > 0:
        shake_x = random.randint(-FNF_SHAKE_STRENGTH, FNF_SHAKE_STRENGTH)
        shake_y = random.randint(-FNF_SHAKE_STRENGTH, FNF_SHAKE_STRENGTH)
    for lane, lane_x in enumerate(FNF_LANE_CENTERS_X):
        target_image = fnf_pressed_arrow_images[lane] if fnf_target_flash_timers[lane] > 0 else fnf_ghost_arrow_images[lane]
        screen.blit(target_image, target_image.get_rect(center=(lane_x + shake_x, FNF_TARGET_Y + shake_y)))
    for arrow in fnf_arrows:
        arrow_image = fnf_arrow_images[arrow["lane"]]
        screen.blit(arrow_image, arrow_image.get_rect(center=(FNF_LANE_CENTERS_X[arrow["lane"]] + shake_x, arrow["y"] + shake_y)))
    keys = pygame.key.get_pressed()
    mario_crouching = fnf_crouch_timer > 0 or any(keys[key] for key in FNF_LANE_KEYS)
    mario_image = mario.sprites["big"]["right"]["crouch" if mario_crouching else "stand"]
    screen.blit(mario_image, mario_image.get_rect(midbottom=(FNF_MARIO_X + shake_x, FNF_FLOOR_Y + shake_y)))
    princess_image = ENEMIES["princes"]
    screen.blit(princess_image, princess_image.get_rect(midbottom=(FNF_PRINCESS_X, FNF_FLOOR_Y)))
    mushroom_guy_image = ITEMS["mushroom"]["super"]
    screen.blit(mushroom_guy_image, mushroom_guy_image.get_rect(midbottom=(FNF_MUSHROOM_GUY_X, FNF_FLOOR_Y)))
    draw_fnf_hud()

def main_menu():
    screen.blit(menu_sky, screen_rect)
    draw_ui()
    screen.blit(title_screen, title_screen.get_rect(midbottom=(screen_rect.centerx, screen_rect.centery - 10)))
    for row in range(12, 14):
        for column in range(20):
            screen.blit(BLOCKS["ground"]["X"], (column * TILE_WIDTH, row * TILE_HEIGHT))
    screen.blit(small_bush, (100, 11 * 40 - 20))
    screen.blit(big_bush, (500, 11 * 40 - 20))
    screen.blit(mario.sprites["normal"]["right"]["stand"], (150, 11 * 40))
    screen.blit(play_button, play_button.get_rect(midtop=(screen_rect.centerx, screen_rect.centery + 20)))


def launch_fireworks():
    global firework_timer, fireworks_launched
    if mario.flag_state == "done" and TIME == 0 and fireworks_launched < mario.fireworks:
        firework_timer += 1
        if firework_timer >= 40:
            firework_timer = 0
            offset_x, y = FIREWORK_SPOTS[fireworks_launched]
            x = current_level.castle_column * TILE_WIDTH + current_level.castle_bottom.get_width() // 2 + offset_x
            firework_sprites.add(Firework(x, y))
            add_score(POINTS["firework"], 0, 0, popup=False)
            SOUNDS["firework"].play()
            fireworks_launched += 1


def load_item(path, size):
    image = pygame.image.load(path).convert_alpha()
    return pygame.transform.scale(image, size)


def load_block_sprite(path, size):
    image = pygame.image.load(path).convert_alpha()
    pixels = pygame.PixelArray(image)
    pixels.replace((92, 148, 252, 255), (148, 148, 255, 255))
    del pixels
    return pygame.transform.scale(image, size)


pygame.init()
screen = pygame.display.set_mode((800, 560))
screen_rect = screen.get_rect()
clock = pygame.time.Clock()
music_manager = MusicManager()

SOUND_FILES = {
    "one_up": "1up.wav",
    "beep": "beep.wav",
    "firework": "billfirework.wav",
    "bowser_fall": "bowserfall.wav",
    "brick": "brick.wav",
    "bump": "bump.wav",
    "coin": "coin.wav",
    "death": "death.wav",
    "fire": "fire.wav",
    "fireball": "fireball.wav",
    "flagpole": "flagpole.wav",
    "game_over": "gameover.wav",
    "hurry_up": "hurryup.wav",
    "item": "item.wav",
    "jump": "jump.wav",
    "small_jump": "jumpsmall.wav",
    "kick_kill": "kickkill.wav",
    "pause": "pause.wav",
    "pipe": "pipepowerdown.wav",
    "power_up": "powerup.wav",
    "stomp": "stompswim.wav",
    "vine": "vine.wav",
}
SOUNDS = {name: pygame.mixer.Sound(f"{BASE_DIR}/Audio/sound_effects1/{file}") for name, file in SOUND_FILES.items()}
SOUNDS["item"].set_volume(1.5)
SOUNDS["pipe"].set_volume(1.5)

icon = pygame.image.load(f"{BASE_DIR}/Audio/Images/Cover.jpeg").convert()
play_button = pygame.image.load(f"{BASE_DIR}/Background/button.png").convert()
title_screen = load_item(f"{BASE_DIR}/Audio/Images/title_screen.png", (600, 170))
play_button = pygame.transform.scale(play_button, (500, 50))
small_bush = load_item(f"{BASE_DIR}/Background/Bush/small_bush.png", (130, 60))
big_bush = load_item(f"{BASE_DIR}/Background/Bush/big_bush.png", (250, 60))
recolor_surface(small_bush, small_bush.get_at((1, 1)))
recolor_surface(big_bush, big_bush.get_at((1, 1)))
recolor_surface(play_button, play_button.get_at((1, 1)))
pygame.display.set_icon(icon)
pygame.display.set_caption("Super Mario Bros")

camera_x = 0
playing = False
free_mode = False
paused = False
pause_selected = 0                 # 0 = continue, 1 = main menu
pause_background = None

fnf_active = False
fnf_arrows = []
fnf_misses = 0
fnf_spawn_timer = 0
fnf_shake_timer = 0
fnf_crouch_timer = 0
fnf_saved_size = "normal"
fnf_target_flash_timers = [0, 0, 0, 0]
fnf_score = 0
fnf_combo = 0
fnf_max_combo = 0
fnf_judgement = ""
fnf_judgement_timer = 0
fnf_last_result = None             # (score, max_combo) of the last run, shown in free mode

hit_coin_brick = False
coin_brick_timer = 0
coin_bricks = []

# if somone sees this you can create coustom level with chars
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
QQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQQ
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

# where the "(" pipe of a level takes you, a level without an entry has no usable "(" pipes
# the optional "label" is the white text above the pipe (only the warp room pipes use it)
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
    "1-4": None,     # mm
}

FIRST_LEVEL_NAME = "1-1"

base = f"{BASE_DIR}/Items"
ITEMS = {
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
    "coin": [                                    # widths keep the spin look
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

ebase = f"{BASE_DIR}/Sprites/Enemies"
ENEMIES = {
    "goomba": {
        "ground": {
            "walk": [
                load_item(f"{ebase}/Goomba/Ground/goomba_ground_frame1.png", (50, 40)),
                load_item(f"{ebase}/Goomba/Ground/goomba_ground_frame2.png", (50, 40)),
            ],
            "squished": load_item(f"{ebase}/Goomba/Ground/goomba_ground_squished.png", (50, 20)),
        },
        "underground": {
            "walk": [
                load_item(f"{ebase}/Goomba/Underground/goomba_under_frame1.png", (50, 40)),
                load_item(f"{ebase}/Goomba/Underground/goomba_under_frame2.png", (50, 40)),
            ],
            "squished": load_item(f"{ebase}/Goomba/Underground/goomba_under_squished.png", (50, 20)),
        },
    },
    "koopa": {
        "ground": {
            "left": [
                load_item(f"{ebase}/Koopa/Ground/Koopa_Troopa/koopa_ground_left_frame1.png", (40, 48)),
                load_item(f"{ebase}/Koopa/Ground/Koopa_Troopa/koopa_ground_left_frame2.png", (40, 46)),
            ],
            "right": [
                load_item(f"{ebase}/Koopa/Ground/Koopa_Troopa/koopa_ground_right_frame1.png", (40, 48)),
                load_item(f"{ebase}/Koopa/Ground/Koopa_Troopa/koopa_ground_right_frame2.png", (40, 46)),
            ],
            "shell": [
                load_item(f"{ebase}/Koopa/Ground/koopa_ground_destroyed_frame1.png", (50, 40)),
                load_item(f"{ebase}/Koopa/Ground/koopa_ground_destroyed_frame2.png", (50, 36)),
            ],
        },
        "underground": {
            "left": [
                load_item(f"{ebase}/Koopa/Underground/Koopa_Troopa/koopa_under_left_frame1.png", (48, 60)),
                load_item(f"{ebase}/Koopa/Underground/Koopa_Troopa/koopa_under_left_frame2.png", (50, 60)),
            ],
            "right": [
                load_item(f"{ebase}/Koopa/Underground/Koopa_Troopa/koopa_under_right_frame1.png", (48, 60)),
                load_item(f"{ebase}/Koopa/Underground/Koopa_Troopa/koopa_under_right_frame2.png", (50, 58)),
            ],
            "shell": [
                load_item(f"{ebase}/Koopa/Underground/koopa_under_destroyed_frame1.png", (50, 38)),
                load_item(f"{ebase}/Koopa/Underground/koopa_under_destroyed_frame2.png", (50, 36)),
            ],
        },
    },
    "paratroopa": {
        "ground": {
            "left": [
                load_item(f"{ebase}/Koopa/Ground/Koopa_Paratroopa/paratroopa_ground_left_frame1.png", (50, 60)),
                load_item(f"{ebase}/Koopa/Ground/Koopa_Paratroopa/paratroopa_ground_left_frame2.png", (50, 57)),
            ],
            "right": [
                load_item(f"{ebase}/Koopa/Ground/Koopa_Paratroopa/paratroopa_ground_right_frame1.png", (52, 60)),
                load_item(f"{ebase}/Koopa/Ground/Koopa_Paratroopa/paratroopa_ground_right_frame2.png", (50, 57)),
            ],
        },
        "underground": {
            "left": [
                load_item(f"{ebase}/Koopa/Underground/Koopa_Paratroopa/paratroopa_under_left_frame1.png", (50, 60)),
                load_item(f"{ebase}/Koopa/Underground/Koopa_Paratroopa/paratroopa_under_left_frame2.png", (50, 58)),
            ],
            "right": [
                load_item(f"{ebase}/Koopa/Underground/Koopa_Paratroopa/paratroopa_under_right_frame1.png", (50, 60)),
                load_item(f"{ebase}/Koopa/Underground/Koopa_Paratroopa/paratroopa_under_right_frame2.png", (50, 58)),
            ],
        },
    },
    "piranha": {
        "ground": [
            load_item(f"{ebase}/Piranha_Plant/Ground/plant_ground_frame1.png", (50, 60)),
            load_item(f"{ebase}/Piranha_Plant/Ground/plant_ground_frame2.png", (50, 60)),
        ],
        "underground": [
            load_item(f"{ebase}/Piranha_Plant/Underground/plant_under_frame1.png", (50, 60)),
            load_item(f"{ebase}/Piranha_Plant/Underground/plant_under_frame2.png", (50, 58)),
        ],
    },
    "bowser": {
        "left": [
            load_item(f"{ebase}/Bowser/bowser_left_frame1.png", (100, 80)),
            load_item(f"{ebase}/Bowser/bowser_left_frame2.png", (100, 80)),
        ],
        "right": [
            load_item(f"{ebase}/Bowser/bowser_right_frame1.png", (100, 80)),
            load_item(f"{ebase}/Bowser/bowser_right_frame2.png", (100, 80)),
        ],
        "fire_left": [
            load_item(f"{ebase}/Bowser/bowser_fire_left_frame1.png", (100, 80)),
            load_item(f"{ebase}/Bowser/bowser_fire_left_frame2.png", (100, 80)),
        ],
        "fire_right": [
            load_item(f"{ebase}/Bowser/bowser_fire_right_frame1.png", (100, 80)),
            load_item(f"{ebase}/Bowser/bowser_fire_right_frame2.png", (100, 80)),
        ],
    },
    "bowser_flame": {
        "left": [
            load_item(f"{ebase}/Bowser/fire_left_frame1.png", (75, 20)),
            load_item(f"{ebase}/Bowser/fire_left_frame2.png", (76, 20)),
        ],
        "right": [
            load_item(f"{ebase}/Bowser/fire_right_frame1.png", (76, 20)),
            load_item(f"{ebase}/Bowser/fire_right_frame2.png", (76, 20)),
        ],
    },
    "princes": load_item(f"{BASE_DIR}/Sprites/princes.png", (50, 60))
}

BLOCKS = {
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
BLOCKS["underground"] = {
    **BLOCKS["ground"],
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
BLOCKS["castle"] = {
    **BLOCKS["underground"],
    "=": tint_surface(BLOCKS["underground"]["="], castle_gray),
    "X": tint_surface(BLOCKS["underground"]["X"], castle_gray),
    "B": tint_surface(BLOCKS["underground"]["B"], castle_gray),
    "S": tint_surface(BLOCKS["underground"]["S"], castle_gray),
    "C": tint_surface(BLOCKS["underground"]["C"], castle_gray),
    "N": lava_sprite,
    "A": ITEMS["axe"],
}

mario = Player()
player_group = pygame.sprite.GroupSingle(mario)

current_level_name = FIRST_LEVEL_NAME
current_level = Level(current_level_name)

power_ups = pygame.sprite.Group()
starmen = pygame.sprite.Group()
enemies = pygame.sprite.Group()
bowser_flames = pygame.sprite.Group()
fireballs = pygame.sprite.Group()
brick_pieces = pygame.sprite.Group()
score_popups = pygame.sprite.Group()
firework_sprites = pygame.sprite.Group()

sky = pygame.image.load(f"{BASE_DIR}/Background/sky.png").convert()
recolor_surface(sky, sky.get_at((1, 1)))
sky = pygame.transform.scale(sky, screen.get_size())
menu_sky = sky.copy()

current_music = "ground"
COINS = 0
firework_timer = 0
fireworks_launched = 0
level_end_timer = 0
ending_timer = 0
hurry_suffix = ""

FONT_PATH = f"{BASE_DIR}/Other/Font/super-mario-bros-nes.otf"
font = pygame.font.Font(FONT_PATH, 30)
font_score = pygame.font.Font(FONT_PATH, 20)
font_label = pygame.font.Font(FONT_PATH, 16)
PIPE_LABEL_IMAGES = {}

# the ending message is the same font, it only gets smaller when a line would be wider than the window
ending_font_size = 17
font_ending = pygame.font.Font(FONT_PATH, ending_font_size)
font_free = fit_font(FREE_MODE_LINES)

free_mode_collectable_rect = ITEMS["mushroom"]["1up"].get_rect(midbottom=FREE_MODE_COLLECTABLE_POSITION)
fnf_arrow_images = [ITEMS[arrow_name] for arrow_name in FNF_LANE_ARROW_NAMES]
fnf_ghost_arrow_images = [make_arrow_variant(image, color, FNF_GHOST_ALPHA) for image, color in zip(fnf_arrow_images, FNF_LANE_COLORS)]
fnf_pressed_arrow_images = [make_arrow_variant(image, color, 255) for image, color in zip(fnf_arrow_images, FNF_LANE_COLORS)]
font_pause_selected = pygame.font.Font(FONT_PATH, PAUSE_SELECTED_FONT_SIZE)
pause_overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
pause_overlay.fill((0, 0, 0, PAUSE_OVERLAY_ALPHA))
pause_arrow_image = pygame.transform.scale(fnf_pressed_arrow_images[3], PAUSE_ARROW_SIZE)   # the red right arrow

SCORE = 0
TIME = 400
time_counter = 0
WORLD_NAME = current_level_name
ui_coin = pygame.transform.scale(ITEMS["coin"][0], (12, 20))

fall_timer = 0
death_screen_timer = 0
showing_death_screen = False

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if paused:
                handle_pause_key(event.key)
            elif free_mode:
                if fnf_active:
                    handle_fnf_key(event.key)
                elif event.key == pygame.K_ESCAPE:
                    leave_free_mode()
                elif event.key in FREE_MODE_SIZES:
                    set_free_mode_size(FREE_MODE_SIZES[event.key])
            elif event.key == pygame.K_ESCAPE and pause_available():
                start_pause()
            elif ending_accepts_key() and event.key != pygame.K_ESCAPE:
                start_free_mode()
            elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_RETURN):
                if not playing:
                    playing = True
                    mario.lives = 3
                    mario.size = "normal"
                    SCORE = 0
                    COINS = 0
                    current_level_name = FIRST_LEVEL_NAME
                    WORLD_NAME = current_level_name
                    death_screen_timer = 0
                    showing_death_screen = True
        

    if not playing:
        main_menu()

    elif paused:
        draw_pause()

    elif free_mode:
        if fnf_active:
            update_fnf()
        else:
            update_free_mode()
        if fnf_active:
            draw_fnf()
        else:
            draw_free_mode()

    elif showing_death_screen:
        death_screen_timer += 1
        draw_death_screen()
        if death_screen_timer > 180 and mario.lives > 0:
            showing_death_screen = False
            reset_game()
        elif death_screen_timer > 250 and mario.lives <= 0:
            playing = False

    elif not mario.rect.y >= 1000:
        player_group.update(current_level)
        screen.blit(sky, screen_rect)
        display_castle(current_level)
        display_flagpole(current_level)
        current_level.display_level("back")

        screen.blit(mario.image, (mario.rect.x - camera_x, mario.rect.y))
        current_level.update()

        draw_ui()
        tick_time()
        tally_time()
        launch_fireworks()
        check_level_end()
        update_ending()

    else:
        fall_timer += 1
        if fall_timer > 120:
            fall_timer = 0
            mario.lives -= 1
            showing_death_screen = True
            death_screen_timer = 0
            if mario.lives <= 0:
                SOUNDS["game_over"].play()

    pygame.display.update()
    clock.tick(60)