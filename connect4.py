import math
import os
import random
import sys
import threading

import pygame
from engine import Engine, RED as ENG_RED, YELLOW as ENG_YELLOW, win_percent

pygame.init()

# ---------- editable boot-up captions ----------

BOOT_CAPTIONS = [
    "lakshya suhalka will replace AI",
    "powered by pure bitboard magic",
    "connect four, think forty ahead",
    "warning: lakshya bot shows zero mercy",
    "stars aligned for a diagonal win",
    "built different, coded clean",
    "your move, human",
    "engine warmed up and ready",
    "gravity never takes a turn off",
    "insert coin to outsmart the bot",
]

# ---------- editable bot profiles & dialogue ----------

BOT_ROSTER = [
    {
        "id": "nobita",
        "name": "Nobita",
        "difficulty": "easy",
        "label": "Nobita",
        "color": (245, 198, 68),
        "prefix": "nobita",
        "trash_talk": [
            "Hehehe! Bina Doraemon ke gadget ke hi jeet raha hoon main!",
            "Arre yaar, tum toh zero marks laane wale lag rahe ho!",
            "Dekha mera dimaag? Dekisugi bhi hairan reh jayega aaj!",
            "Shizuka ko bataunga ki maine tumhe bina gadget ke hara diya!",
            "Gian aur Suneo se bhi easy match lag raha hai yeh toh!",
            "Yeh move dekh kar toh Teacher ji bhi mujhe 100 marks denge!",
            "Abhi toh maine Doraemon se koi gadget manga bhi nahi!",
            "Haha! Mera luck aaj bilkul full power pe chal raha hai!",
            "Tumhari planning toh mere homework se bhi zyada kharab hai!",
            "Bas 4 connect hone wale hain, Doracake ki party pakki!",
        ],
        "sweet_talk": [
            "Doraemon! Bachao! Yeh toh Dekisugi se bhi tez khel raha hai!",
            "Arre ruko na yaar, thoda easy khelo warna main ro dunga!",
            "Mujhe lagta hai mujhe Computer Pencil use karni padegi ab...",
            "Kya tumne Doraemon ki pocket se koi gadget churaya hai?!",
            "Aaj pakka ghar jaake Mummy se daant padne wali hai...",
            "Wah yaar, itna sharp move! Tum pakka topper ho na?",
            "Doraemon koi aisa gadget do jisse main yeh move wapas le sakoon!",
            "Uff, yeh toh Gian ke mukke se bhi zyada zor ka jhatka laga!",
            "Please jeetne do na, warna Suneo mujhe bahut chidhayega!",
            "Maan gaye yaar, tumhare saamne toh main bilkul fail ho gaya!",
        ],
    },
    {
        "id": "shinchan",
        "name": "Shin Chan",
        "difficulty": "medium",
        "label": "Shin Chan",
        "color": (245, 195, 65),
        "prefix": "shinchan",
        "trash_talk": [
            "Hohoho! Action Kamen ne mujhe isse bhi khatarnak moves sikhaye hain!",
            "Ooh, darr gaye kya~ Tumhe toh 4 tak ginti bhi nahi aati!",
            "Mera Shiro bhi isse zyada dimaag lagata hai, hohoho!",
            "Buri Buri~ Mera butt-dance dekh kar dhyan bhatak gaya na?",
            "Hehehe! Tum toh Masao se bhi jaldi rone wale ho ab!",
            "Action Beam! Bip-bip-bip! Tumhara plan toh gaya kaam se!",
            "Aaj toh jeet kar main Chocobi ki poori party karunga!",
            "Oopsie~ Kya maine tumhari saari planning kharab kar di?",
            "Kasukabe Defence Group ke saamne koi nahi tik sakta!",
            "Itna slow khel rahe ho, mujhe toh neend aa rahi hai, yawn~",
        ],
        "sweet_talk": [
            "Whoa! Kahin tum asli wale Action Kamen toh nahi ho?!",
            "Ooh, kya mast move hai! Ek Chocobi khaoge kya?",
            "Hehehe, maan gaye bhai, tum toh Kazama se bhi zyada smart ho!",
            "Sugoi! Yeh trick toh mujhe Nanako didi ko dikhani padegi!",
            "Arre waah, kya block kiya hai! Ab toh pasina aa gaya mujhe!",
            "Hohoho, tum toh Mom ke gusse se bhi zyada khatarnak nikle!",
            "Okay okay, tumhare saamne toh Buri Buri Zaemon bhi fail hai!",
            "Kya dimaag lagaya hai yaar, ekdum top class!",
            "Thoda aaram se khelo na, mera chhota sa dimaag ghoom gaya!",
            "Zabardast! Kasukabe Defence Group mein aaoge kya?",
        ],
    },
    {
        "id": "lakshya",
        "name": "Lakshya",
        "difficulty": "impossible",
        "label": "Lakshya",
        "color": (92, 168, 255),
        "prefix": "lakshya",
        "trash_talk": [
            "bro really thought that move was gonna do something.",
            "idk man, i already solved this board like 20 moves ago.",
            "lowkey you're just feeding me the center for free.",
            "not even trying tbh, the bitboard already knows how this ends.",
            "that move just tanked your eval bar. rough.",
            "you're guessing columns while i'm 20 ply deep. tough scene.",
            "ngl i wrote this engine and even i feel bad for that drop.",
            "it's already forced. take your time though, no rush.",
            "cool move i guess. still completely losing.",
            "parity is mine, center is mine. gg whenever you're ready.",
        ],
        "sweet_talk": [
            "okay fair, that was actually the only move that survived.",
            "not bad. you actually found the engine line.",
            "clean block, ngl. didn't expect you to spot that.",
            "alright, decent defense. keep it up.",
            "solid move. accuracy is looking pretty respectable rn.",
            "okay you're actually making the search tree work a bit.",
            "nice find, most people miss that trap completely.",
            "fair play, that keeps the board alive for now.",
            "you're holding the center better than most, i'll give you that.",
            "cleanest game anyone's played against me today, tbh.",
        ],
    },
]

# ---------- constants & palette ----------

ROWS = 6
COLS = 7
EMPTY = 0
RED = 1
YELLOW = 2

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

BG_COLOR = (26, 25, 23)
PANEL_COLOR = (34, 33, 30)
SURFACE_COLOR = (45, 43, 39)
SURFACE_ALT = (56, 53, 48)
SURFACE_HOVER = (66, 63, 57)
DIVIDER_COLOR = (60, 58, 52)

BOARD_COLOR = (36, 82, 158)
BOARD_SHADOW = (20, 48, 98)
HOLE_SHADOW = (20, 19, 17)

RED_COLOR = (229, 75, 65)
RED_HIGHLIGHT = (245, 118, 108)
YELLOW_COLOR = (246, 202, 62)
YELLOW_HIGHLIGHT = (255, 228, 125)

WHITE = (245, 245, 245)
MUTED = (152, 149, 143)
GREEN = (129, 182, 76)
GREEN_DARK = (92, 134, 52)
GREEN_LIGHT = (148, 200, 94)
BLUE_ACCENT = (58, 126, 212)
BLUE_LIGHT = (78, 146, 232)

CONFETTI_COLORS = [RED_COLOR, YELLOW_COLOR, GREEN, (70, 165, 255), (255, 120, 200), WHITE]

CLASSIFICATIONS = {
    "Brilliant":  {"color": (38, 198, 218),  "file": "brilliant.png"},
    "Great":      {"color": (92, 168, 255),  "file": "great.png"},
    "Best":       {"color": (129, 182, 76),  "file": "best.png"},
    "Excellent":  {"color": (150, 200, 95),  "file": "excellent.png"},
    "Good":       {"color": (168, 185, 148), "file": "good.png"},
    "Inaccuracy": {"color": (245, 200, 60),  "file": "inaccuracy.png"},
    "Miss":       {"color": (242, 118, 92),  "file": "miss.png"},
    "Mistake":    {"color": (240, 145, 50),  "file": "mistake.png"},
    "Blunder":    {"color": (225, 68, 58),   "file": "blunder.png"},
}


# ---------- assets & sprites ----------

def asset_path(filename):
    return os.path.join(ASSETS_DIR, filename)


def load_font(size, bold=False, filename="sunghyun-sans.ttf"):
    font = pygame.font.Font(asset_path(filename), size)
    font.set_bold(bold)
    return font

def find_asset_image(stem):
    # Matches stem.png, stem.jpg, stem.jpeg, stem.webp (case-insensitive)
    for fname in os.listdir(ASSETS_DIR):
        name, ext = os.path.splitext(fname)
        if name.lower() == stem.lower() and ext.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            return os.path.join(ASSETS_DIR, fname)
    raise FileNotFoundError(f"Missing image in assets/: {stem}.(png/jpg/jpeg/webp)")


def load_badge_icons(badge_size):
    icons = {}
    for label, meta in CLASSIFICATIONS.items():
        stem = os.path.splitext(meta["file"])[0]
        img = pygame.image.load(find_asset_image(stem)).convert_alpha()
        icons[label] = pygame.transform.smoothscale(img, (badge_size, badge_size))
    return icons


def load_bot_avatars(small_size, large_size):
    avatars = {}
    for bot in BOT_ROSTER:
        bid = bot["id"]
        prefix = bot["prefix"]
        avatars[bid] = {"small": {}, "large": {}}
        for mood in ("normal", "trash", "sweet"):
            raw = pygame.image.load(find_asset_image(f"{prefix}_{mood}")).convert_alpha()
            avatars[bid]["small"][mood] = make_rounded_square(raw, small_size, 10)
            avatars[bid]["large"][mood] = make_rounded_square(raw, large_size, 15)
    return avatars


def make_rounded_square(raw_img, size, radius):
    rw, rh = raw_img.get_size()
    scale = max(size / rw, size / rh)
    scaled = pygame.transform.smoothscale(raw_img, (int(rw * scale), int(rh * scale)))

    cropped = pygame.Surface((size, size), pygame.SRCALPHA)
    cropped.blit(scaled, ((size - scaled.get_width()) // 2, (size - scaled.get_height()) // 2))

    mask = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255, 255), (0, 0, size, size), border_radius=radius)
    cropped.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    return cropped


def make_disc_sprites(radius):
    sprites = {}
    size = radius * 2 + 4
    c = size // 2
    for piece, base, hi in ((RED, RED_COLOR, RED_HIGHLIGHT), (YELLOW, YELLOW_COLOR, YELLOW_HIGHLIGHT)):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.circle(surf, base, (c, c), radius)
        pygame.draw.circle(surf, hi, (c - radius // 4, c - radius // 4), radius // 3)
        sprites[piece] = surf
    return sprites


def load_menu_background(width, height):
    raw = pygame.image.load(asset_path("background.jpg")).convert()
    rw, rh = raw.get_size()
    scale = max(width / rw, height / rh)
    new_w = max(width, int(math.ceil(rw * scale)))
    new_h = max(height, int(math.ceil(rh * scale)))
    scaled = pygame.transform.smoothscale(raw, (new_w, new_h))

    surface = pygame.Surface((width, height)).convert()
    surface.blit(scaled, ((width - new_w) // 2, (height - new_h) // 2))

    tint = pygame.Surface((width, height), pygame.SRCALPHA)
    tint.fill((8, 10, 18, 92))
    surface.blit(tint, (0, 0))
    return surface


# ---------- night sky & menu decoration ----------

class NightSkyEffect:
    def __init__(self, width, height):
        self.w = width
        self.h = height

        self.star_sprites = {}
        tints = [(255, 255, 255), (205, 226, 255), (255, 238, 200)]
        for t_idx, tint in enumerate(tints):
            for r in (1, 2):
                size = r * 6 + 4
                surf = pygame.Surface((size, size), pygame.SRCALPHA)
                c = size // 2
                pygame.draw.circle(surf, (*tint, 48), (c, c), r * 2 + 1)
                pygame.draw.circle(surf, (*tint, 245), (c, c), r)
                self.star_sprites[(t_idx, r)] = surf

        self.stars = [
            {
                "x": random.randint(16, width - 16),
                "y": random.randint(16, int(height * 0.85)),
                "r": random.choice([1, 1, 2]),
                "t_idx": random.randint(0, 2),
                "phase": random.uniform(0, 6.28),
                "speed": random.uniform(1.4, 3.6),
            }
            for _ in range(72)
        ]

        self.constellation_links = []
        max_dist = min(width, height) * 0.14
        for i in range(len(self.stars)):
            links = 0
            for j in range(i + 1, len(self.stars)):
                if links >= 2:
                    break
                dx = self.stars[i]["x"] - self.stars[j]["x"]
                dy = self.stars[i]["y"] - self.stars[j]["y"]
                if 45 < math.hypot(dx, dy) < max_dist:
                    self.constellation_links.append(((self.stars[i]["x"], self.stars[i]["y"]), (self.stars[j]["x"], self.stars[j]["y"])))
                    links += 1

        self.glow_orbs = []
        for color, radius in (((55, 110, 210, 22), 260), ((135, 85, 215, 18), 220)):
            orb = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            for step in range(8, 0, -1):
                r = int(radius * (step / 8.0))
                alpha = int(color[3] * (1.0 - step / 9.0))
                pygame.draw.circle(orb, (color[0], color[1], color[2], alpha), (radius, radius), r)
            self.glow_orbs.append({
                "surf": orb,
                "base_x": random.randint(int(width * 0.2), int(width * 0.8)),
                "base_y": random.randint(int(height * 0.2), int(height * 0.75)),
                "phase": random.uniform(0, 6.28),
            })

        self.float_phase = 0.0
        self.shooting_stars = []
        self.next_shoot_ms = pygame.time.get_ticks() + random.randint(900, 2200)

    def spawn_shooting_star(self):
        start_x = random.randint(int(self.w * 0.2), int(self.w * 0.95))
        start_y = random.randint(0, int(self.h * 0.4))
        speed = random.uniform(950.0, 1400.0)
        angle = random.uniform(2.38, 2.72)
        self.shooting_stars.append({
            "x": float(start_x),
            "y": float(start_y),
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": 1.0,
            "decay": random.uniform(1.3, 2.0),
            "length": random.randint(90, 150),
        })

    def update(self, dt):
        self.float_phase += 2.2 * dt
        for orb in self.glow_orbs:
            orb["phase"] += 0.45 * dt
        for s in self.stars:
            s["phase"] += s["speed"] * dt

        now = pygame.time.get_ticks()
        if now >= self.next_shoot_ms:
            self.spawn_shooting_star()
            self.next_shoot_ms = now + random.randint(1800, 4400)

        for st in self.shooting_stars:
            st["x"] += st["vx"] * dt
            st["y"] += st["vy"] * dt
            st["life"] -= st["decay"] * dt
        self.shooting_stars = [st for st in self.shooting_stars if st["life"] > 0]

    def draw(self, surface):
        for orb in self.glow_orbs:
            ox = orb["base_x"] + int(math.cos(orb["phase"]) * 28)
            oy = orb["base_y"] + int(math.sin(orb["phase"] * 0.8) * 18)
            surface.blit(orb["surf"], orb["surf"].get_rect(center=(ox, oy)).topleft)

        for p1, p2 in self.constellation_links:
            pygame.draw.line(surface, (58, 72, 108), p1, p2, 1)

        for s in self.stars:
            glow = 0.5 + 0.5 * math.sin(s["phase"])
            sprite = self.star_sprites[(s["t_idx"], s["r"])]
            sprite.set_alpha(int(80 + 175 * glow))
            surface.blit(sprite, (s["x"] - sprite.get_width() // 2, s["y"] - sprite.get_height() // 2))

        for st in self.shooting_stars:
            speed = math.hypot(st["vx"], st["vy"])
            nx, ny = st["vx"] / speed, st["vy"] / speed
            tail_len = st["length"] * st["life"]
            end_x = st["x"] - nx * tail_len
            end_y = st["y"] - ny * tail_len

            for i in range(6):
                t0, t1 = i / 6.0, (i + 1) / 6.0
                p0 = (int(st["x"] + (end_x - st["x"]) * t0), int(st["y"] + (end_y - st["y"]) * t0))
                p1 = (int(st["x"] + (end_x - st["x"]) * t1), int(st["y"] + (end_y - st["y"]) * t1))
                fade = st["life"] * (1.0 - t0)
                col = (int(220 * fade), int(235 * fade), int(255 * fade))
                pygame.draw.line(surface, col, p0, p1, max(1, int(3 * (1.0 - t0))))
            pygame.draw.circle(surface, WHITE, (int(st["x"]), int(st["y"])), 3)


# ---------- board helpers ----------

def create_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]


def find_open_row(board, col):
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            return row
    return None


def get_valid_columns(board):
    return [col for col in range(COLS) if find_open_row(board, col) is not None]


def find_winning_cells(board, piece):
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for row in range(ROWS):
        for col in range(COLS):
            for dr, dc in directions:
                cells = [(row + dr * i, col + dc * i) for i in range(4)]
                if all(0 <= r < ROWS and 0 <= c < COLS and board[r][c] == piece for r, c in cells):
                    return cells
    return None


def rebuild_board_up_to(move_history, step, starting_player):
    board = create_board()
    turn = starting_player
    for col in move_history[:step]:
        row = find_open_row(board, col)
        if row is not None:
            board[row][col] = turn
        turn = YELLOW if turn == RED else RED
    return board


# ---------- responsive layout ----------

class Layout:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.cx = width // 2
        self.cy = height // 2

        btn_w, btn_h = 268, 62
        self.menu_play_rect = pygame.Rect(self.cx - btn_w // 2, self.cy + 36, btn_w, btn_h)
        self.menu_quit_rect = pygame.Rect(self.cx - btn_w // 2, self.cy + 114, btn_w, btn_h)

        self.panel_w = max(410, min(490, int(width * 0.31)))
        self.game_area_w = width - self.panel_w

        max_cell_h = int((height - 200) / ROWS)
        max_cell_w = int((self.game_area_w - 150) / COLS)
        self.cell = max(68, min(max_cell_h, max_cell_w))
        self.disc_r = self.cell // 2 - 8
        self.badge_size = max(26, int(self.disc_r * 0.85))
        self.small_avatar_size = 42
        self.large_avatar_size = 86

        self.board_w = COLS * self.cell
        self.board_h = ROWS * self.cell

        self.eval_w = 24
        self.eval_gap = 22
        total_group_w = self.board_w + self.eval_gap + self.eval_w
        self.board_x = (self.game_area_w - total_group_w) // 2 + 12
        self.board_y = (height - self.board_h) // 2 + 24

        self.eval_rect = pygame.Rect(
            self.board_x + self.board_w + self.eval_gap,
            self.board_y,
            self.eval_w,
            self.board_h,
        )

        self.back_btn_rect = pygame.Rect(24, 24, 46, 46)

        px = self.game_area_w + 26
        pw = self.panel_w - 52
        self.px = px
        self.pw = pw
        self.panel_cx = self.game_area_w + self.panel_w // 2

        self.mode_bar_rect = pygame.Rect(px, 84, pw, 42)
        half_w = (pw - 8) // 2
        self.mode_bot_rect = pygame.Rect(px + 4, 88, half_w, 34)
        self.mode_friend_rect = pygame.Rect(px + half_w + 4, 88, half_w, 34)

        card_gap = 12
        bot_card_w = (pw - card_gap * 2) // 3
        self.bot_card_rects = {
            idx: pygame.Rect(px + idx * (bot_card_w + card_gap), 140, bot_card_w, 104)
            for idx in range(len(BOT_ROSTER))
        }

        self.main_btn_rect = pygame.Rect(px, height - 76, pw, 52)
        self.review_btn_rect = pygame.Rect(px, height - 136, pw, 46)
        self.prev_btn_rect = pygame.Rect(px, height - 136, (pw - 10) // 2, 46)
        self.next_btn_rect = pygame.Rect(px + (pw - 10) // 2 + 10, height - 136, (pw - 10) // 2, 46)

    def cell_center(self, row, col):
        return (
            self.board_x + col * self.cell + self.cell // 2,
            self.board_y + row * self.cell + self.cell // 2,
        )

    def make_board_overlay(self):
        surface = pygame.Surface((self.board_w, self.board_h + 8), pygame.SRCALPHA)
        pygame.draw.rect(surface, BOARD_SHADOW, (0, 8, self.board_w, self.board_h), border_radius=18)
        pygame.draw.rect(surface, BOARD_COLOR, (0, 0, self.board_w, self.board_h), border_radius=18)
        for row in range(ROWS):
            for col in range(COLS):
                center = (col * self.cell + self.cell // 2, row * self.cell + self.cell // 2)
                pygame.draw.circle(surface, HOLE_SHADOW, (center[0], center[1] - 2), self.disc_r + 1)
                pygame.draw.circle(surface, (0, 0, 0, 0), center, self.disc_r)
        return surface

    def make_static_game_bg(self, coord_font):
        surface = pygame.Surface((self.game_area_w, self.h)).convert()
        surface.fill(BG_COLOR)

        for row in range(ROWS):
            cy = self.board_y + row * self.cell + self.cell // 2
            draw_text(surface, str(ROWS - row), coord_font, MUTED, (self.board_x - 22, cy))

        for col in range(COLS):
            cx = self.board_x + col * self.cell + self.cell // 2
            draw_text(surface, chr(ord("a") + col), coord_font, MUTED, (cx, self.board_y + self.board_h + 24))

        return surface


# ---------- game controller ----------

class Game:
    def __init__(self, layout):
        self.layout = layout
        self.engine = Engine()
        self.screen_mode = "menu"
        self.mode = "bot"
        self.bot_index = None
        self.next_starter = RED
        self.red_wins = 0
        self.yellow_wins = 0
        self.draws = 0
        self.confetti = []
        self.confetti_frames = 0
        self.reset_match()

    @property
    def current_bot(self):
        return BOT_ROSTER[self.bot_index] if self.bot_index is not None else BOT_ROSTER[1]

    def get_names(self):
        if self.mode == "bot":
            name = self.current_bot["name"] if self.bot_index is not None else "Bot"
            return ("You", name)
        return ("Red", "Yellow")

    def reset_match(self):
        self.board = create_board()
        self.move_history = []
        self.match_starter = RED
        self.state = "waiting"
        self.turn = RED
        self.falling = None
        self.winning_cells = None
        self.winner = None

        self.bot_thinking = False
        self.bot_choice = None
        self.bot_info = None
        self.bot_ready_time = 0

        self.confetti = []
        self.confetti_frames = 0

        self.eval_target = 50.0
        self.eval_display = 50.0

        self.bot_mood = "normal"
        self.bot_line = "Press Start Game whenever you're ready!"
        self.next_chat_move = 10

        self.review_loading = False
        self.review_progress = (0, 0)
        self.review_data = None
        self.review_step = 0
        self.review_board = None

    def set_mode(self, mode):
        if mode == self.mode:
            return
        self.mode = mode
        self.red_wins = 0
        self.yellow_wins = 0
        self.draws = 0
        self.next_starter = RED
        self.reset_match()

    def select_bot(self, idx):
        if idx == self.bot_index and self.mode == "bot":
            return
        self.mode = "bot"
        self.bot_index = idx
        self.red_wins = 0
        self.yellow_wins = 0
        self.draws = 0
        self.next_starter = RED
        self.reset_match()

    def start_new_game(self):
        if self.mode == "bot" and self.bot_index is None:
            return
        self.reset_match()
        self.state = "playing"
        self.match_starter = self.next_starter
        self.turn = self.match_starter
        self.next_starter = YELLOW if self.next_starter == RED else RED

        if self.mode == "bot":
            self.bot_mood = "normal"
            self.bot_line = "Let's see how this plays out."
            self.next_chat_move = 10

        if self.is_bot_turn():
            self.trigger_bot_search()

    def is_bot_turn(self):
        return self.mode == "bot" and self.turn == YELLOW

    def maybe_update_bot_chat(self, bot_score):
        if self.mode != "bot" or bot_score is None:
            return
        move_count = len(self.move_history)
        if move_count < self.next_chat_move:
            return

        self.next_chat_move = move_count + 10
        bot = self.current_bot
        bot_win_pct = win_percent(bot_score)

        if bot_win_pct >= 60.0:
            self.bot_mood = "trash"
            self.bot_line = random.choice(bot["trash_talk"])
        elif bot_win_pct <= 42.0:
            self.bot_mood = "sweet"
            self.bot_line = random.choice(bot["sweet_talk"])
        else:
            self.bot_mood = "normal"
            self.bot_line = random.choice(bot["trash_talk"] if random.random() < 0.55 else bot["sweet_talk"])

    def trigger_bot_search(self):
        self.bot_thinking = True
        self.bot_choice = None
        self.bot_info = None
        self.bot_ready_time = pygame.time.get_ticks() + 260
        moves_snapshot = list(self.move_history)
        level = self.current_bot["difficulty"]

        def worker():
            col, info = self.engine.choose_move(moves_snapshot, level)
            self.bot_info = info
            self.bot_choice = col

        threading.Thread(target=worker, daemon=True).start()

    def start_review(self):
        if not self.move_history or self.review_loading:
            return
        self.state = "reviewing"
        if self.review_data is not None:
            self.set_review_step(len(self.move_history))
            return

        self.review_loading = True
        self.review_progress = (0, len(self.move_history))
        moves_snapshot = list(self.move_history)
        starter = self.match_starter

        def on_progress(done, total):
            self.review_progress = (done, total)
            return self.state == "reviewing"

        def worker():
            result = self.engine.analyze_game(moves_snapshot, starting_player=starter, on_progress=on_progress)
            if result is not None and self.state == "reviewing":
                self.review_data = result
                self.set_review_step(len(moves_snapshot))
            self.review_loading = False

        threading.Thread(target=worker, daemon=True).start()

    def set_review_step(self, step):
        self.review_step = max(0, min(len(self.move_history), step))
        self.review_board = rebuild_board_up_to(self.move_history, self.review_step, self.match_starter)
        if self.review_data is not None:
            self.eval_target = self.review_data["red_percent"][self.review_step]

    def start_drop(self, col):
        row = find_open_row(self.board, col)
        if row is None:
            return
        self.falling = {
            "col": col,
            "row": row,
            "piece": self.turn,
            "y": float(self.layout.board_y - self.layout.cell // 2),
            "speed": 0.0,
        }

    def handle_click(self, pos):
        L = self.layout

        if self.screen_mode == "menu":
            if L.menu_play_rect.collidepoint(pos):
                self.reset_match()
                self.screen_mode = "game"
            elif L.menu_quit_rect.collidepoint(pos):
                pygame.quit()
                sys.exit()
            return

        if L.back_btn_rect.collidepoint(pos):
            self.reset_match()
            self.screen_mode = "menu"
            return

        if L.main_btn_rect.collidepoint(pos):
            self.start_new_game()
            return

        if L.mode_bot_rect.collidepoint(pos):
            self.set_mode("bot")
            return
        if L.mode_friend_rect.collidepoint(pos):
            self.set_mode("friend")
            return

        if self.mode == "bot":
            for idx, rect in L.bot_card_rects.items():
                if rect.collidepoint(pos):
                    self.select_bot(idx)
                    return

        if self.state == "over" and self.move_history and L.review_btn_rect.collidepoint(pos):
            self.start_review()
            return

        if self.state == "reviewing" and self.review_data is not None:
            if L.prev_btn_rect.collidepoint(pos):
                self.set_review_step(self.review_step - 1)
                return
            if L.next_btn_rect.collidepoint(pos):
                self.set_review_step(self.review_step + 1)
                return

        if self.state == "playing" and not self.is_bot_turn() and self.falling is None:
            if L.board_x <= pos[0] < L.board_x + L.board_w:
                col = (pos[0] - L.board_x) // L.cell
                if 0 <= col < COLS:
                    self.start_drop(col)

    def handle_key(self, key):
        if key == pygame.K_ESCAPE:
            if self.screen_mode == "game":
                self.reset_match()
                self.screen_mode = "menu"
            else:
                pygame.quit()
                sys.exit()
            return

        if self.screen_mode == "menu" and key in (pygame.K_RETURN, pygame.K_SPACE):
            self.reset_match()
            self.screen_mode = "game"
            return

        if self.state == "reviewing" and self.review_data is not None:
            if key == pygame.K_LEFT:
                self.set_review_step(self.review_step - 1)
            elif key == pygame.K_RIGHT:
                self.set_review_step(self.review_step + 1)

    def update(self, dt):
        if self.screen_mode == "menu":
            return

        if self.state in ("over", "reviewing"):
            self.eval_display += (self.eval_target - self.eval_display) * min(1.0, 10.0 * dt)

        self.update_confetti(dt)

        if self.falling is not None:
            self.falling["speed"] += 4200.0 * dt
            self.falling["y"] += self.falling["speed"] * dt
            target_y = self.layout.cell_center(self.falling["row"], self.falling["col"])[1]
            if self.falling["y"] >= target_y:
                self.land_disc()
            return

        if self.state == "playing" and self.is_bot_turn() and self.bot_thinking:
            if self.bot_choice is not None and pygame.time.get_ticks() >= self.bot_ready_time:
                col = self.bot_choice
                score = self.bot_info.get("score", 0) if self.bot_info else 0
                self.bot_thinking = False
                self.bot_choice = None
                self.maybe_update_bot_chat(score)
                self.start_drop(col)

    def land_disc(self):
        row = self.falling["row"]
        col = self.falling["col"]
        piece = self.falling["piece"]
        self.board[row][col] = piece
        self.move_history.append(col)
        self.falling = None

        cells = find_winning_cells(self.board, piece)
        if cells is not None:
            self.winning_cells = cells
            self.finish_game(piece)
            return

        if not get_valid_columns(self.board):
            self.finish_game(None)
            return

        self.turn = YELLOW if self.turn == RED else RED
        if self.is_bot_turn():
            self.trigger_bot_search()

    def finish_game(self, winner):
        self.state = "over"
        self.winner = winner
        if winner == RED:
            self.red_wins += 1
            self.eval_target = 100.0
            if self.mode == "bot":
                self.bot_mood = "sweet"
                self.bot_line = random.choice(self.current_bot["sweet_talk"])
        elif winner == YELLOW:
            self.yellow_wins += 1
            self.eval_target = 0.0
            if self.mode == "bot":
                self.bot_mood = "trash"
                self.bot_line = random.choice(self.current_bot["trash_talk"])
        else:
            self.draws += 1
            self.eval_target = 50.0
            if self.mode == "bot":
                self.bot_mood = "normal"
                self.bot_line = "Draw?! Ek aur match lagao abhi!"

        if winner is not None and (self.mode == "friend" or winner == RED):
            self.confetti_frames = 110

    def update_confetti(self, dt):
        if self.confetti_frames > 0:
            self.confetti_frames -= 1
            for _ in range(5):
                self.confetti.append({
                    "x": float(random.randint(0, self.layout.w)),
                    "y": float(random.randint(-60, -10)),
                    "vx": random.uniform(-120.0, 120.0),
                    "vy": random.uniform(180.0, 440.0),
                    "size": random.randint(7, 14),
                    "color": random.choice(CONFETTI_COLORS),
                    "flip": random.uniform(0, 6.28),
                })

        for p in self.confetti:
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["flip"] += 12.0 * dt
        self.confetti = [p for p in self.confetti if p["y"] < self.layout.h + 20]

    def get_status(self):
        if self.state == "waiting":
            return "Press Start Game", WHITE
        if self.state == "playing":
            if self.is_bot_turn():
                return f"{self.current_bot['name']} is thinking...", YELLOW_COLOR
            if self.mode == "bot":
                return "Your Turn (Red)", RED_COLOR
            return ("Red's Turn", RED_COLOR) if self.turn == RED else ("Yellow's Turn", YELLOW_COLOR)

        if self.winner is None:
            return "Draw Game", WHITE
        if self.mode == "bot":
            return ("You Win!", GREEN) if self.winner == RED else (f"{self.current_bot['name']} Wins!", YELLOW_COLOR)
        return ("Red Wins!", RED_COLOR) if self.winner == RED else ("Yellow Wins!", YELLOW_COLOR)


# ---------- UI & rendering helpers ----------

def blit_disc(surface, piece, center, disc_sprites):
    sprite = disc_sprites[piece]
    surface.blit(sprite, sprite.get_rect(center=center))


def draw_arrow(surface, center, direction, color, size=8, width=3):
    # direction: "left" or "right"
    cx, cy = center
    sign = -1 if direction == "left" else 1
    tip = (cx + sign * size, cy)
    shaft_end = (cx - sign * size, cy)
    top_wing = (cx + sign * (size - 6), cy - 6)
    bot_wing = (cx + sign * (size - 6), cy + 6)

    pygame.draw.line(surface, color, shaft_end, tip, width)
    pygame.draw.line(surface, color, top_wing, tip, width)
    pygame.draw.line(surface, color, bot_wing, tip, width)


def draw_nav_button(surface, rect, label, direction, mouse_pos, font):
    fill = SURFACE_HOVER if rect.collidepoint(mouse_pos) else SURFACE_ALT
    pygame.draw.rect(surface, fill, rect, border_radius=10)

    txt_img = font.render(label, True, WHITE)
    gap = 8
    arrow_w = 16
    total_w = txt_img.get_width() + gap + arrow_w
    start_x = rect.centerx - total_w // 2

    if direction == "left":
        draw_arrow(surface, (start_x + arrow_w // 2, rect.centery), "left", WHITE, size=7, width=2)
        surface.blit(txt_img, txt_img.get_rect(midleft=(start_x + arrow_w + gap, rect.centery)))
    else:
        surface.blit(txt_img, txt_img.get_rect(midleft=(start_x, rect.centery)))
        draw_arrow(surface, (start_x + txt_img.get_width() + gap + arrow_w // 2, rect.centery), "right", WHITE, size=7, width=2)

def draw_text(surface, text, font, color, center):
    img = font.render(text, True, color)
    surface.blit(img, img.get_rect(center=center))


def draw_wrapped_text(surface, text, font, color, rect, line_height=22, max_lines=5):
    words = text.split(" ")
    lines, current = [], ""
    for word in words:
        test = f"{current} {word}".strip()
        if font.size(test)[0] <= rect.width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)

    y = rect.top
    for line in lines[:max_lines]:
        img = font.render(line, True, color)
        surface.blit(img, (rect.left, y))
        y += line_height


def draw_bot_avatar(surface, bot, mood, center, size, avatars, tier="small"):
    radius = 15 if tier == "large" else 10
    rect = pygame.Rect(0, 0, size, size)
    rect.center = center
    surface.blit(avatars[bot["id"]][tier][mood], rect.topleft)
    pygame.draw.rect(surface, bot["color"], rect, width=2, border_radius=radius)


def draw_eval_bar(surface, layout, red_pct, fonts):
    rect = layout.eval_rect
    pygame.draw.rect(surface, YELLOW_COLOR, rect, border_radius=8)

    red_h = int(rect.height * (max(0.0, min(100.0, red_pct)) / 100.0))
    if red_h > 0:
        red_rect = pygame.Rect(rect.x, rect.bottom - red_h, rect.width, red_h)
        pygame.draw.rect(surface, RED_COLOR, red_rect, border_radius=8)

    pygame.draw.line(surface, BG_COLOR, (rect.x, rect.centery), (rect.right, rect.centery), 2)
    pygame.draw.rect(surface, DIVIDER_COLOR, rect, width=2, border_radius=8)

    draw_text(surface, f"{100 - red_pct:.0f}%", fonts["tiny"], YELLOW_COLOR, (rect.centerx, rect.top - 14))
    draw_text(surface, f"{red_pct:.0f}%", fonts["tiny"], RED_COLOR, (rect.centerx, rect.bottom + 14))


# ---------- main menu rendering ----------

def draw_main_menu(surface, layout, menu_bg, night_sky, boot_caption, mouse_pos, fonts, menu_discs):
    surface.blit(menu_bg, (0, 0))
    night_sky.draw(surface)

    bob_a = int(math.sin(night_sky.float_phase) * 5)
    bob_b = int(math.sin(night_sky.float_phase + 1.6) * 5)
    blit_disc(surface, RED, (layout.cx - 28, layout.cy - 196 + bob_a), menu_discs)
    blit_disc(surface, YELLOW, (layout.cx + 28, layout.cy - 196 + bob_b), menu_discs)

    draw_text(surface, "M4ke", fonts["cool_hero"], (10, 12, 22), (layout.cx, layout.cy - 114))
    draw_text(surface, "M4ke", fonts["cool_hero"], WHITE, (layout.cx, layout.cy - 118))

    sub_surf = fonts["small_bold"].render("made by humans (maybe)", True, (220, 226, 240))
    pill_w = sub_surf.get_width() + 34
    pill_h = 32
    pill_rect = pygame.Rect(layout.cx - pill_w // 2, layout.cy - 58, pill_w, pill_h)
    glass = pygame.Surface((pill_w, pill_h), pygame.SRCALPHA)
    pygame.draw.rect(glass, (22, 26, 40, 155), (0, 0, pill_w, pill_h), border_radius=16)
    pygame.draw.rect(glass, (255, 255, 255, 42), (0, 0, pill_w, pill_h), width=1, border_radius=16)
    surface.blit(glass, pill_rect.topleft)
    surface.blit(sub_surf, sub_surf.get_rect(center=pill_rect.center))

    play_hover = layout.menu_play_rect.collidepoint(mouse_pos)
    play_fill = GREEN_LIGHT if play_hover else GREEN
    pygame.draw.rect(surface, GREEN_DARK, layout.menu_play_rect.move(0, 5), border_radius=14)
    pygame.draw.rect(surface, play_fill, layout.menu_play_rect, border_radius=14)
    draw_text(surface, "Play", fonts["big"], WHITE, layout.menu_play_rect.center)

    quit_hover = layout.menu_quit_rect.collidepoint(mouse_pos)
    quit_fill = SURFACE_HOVER if quit_hover else SURFACE_COLOR
    pygame.draw.rect(surface, quit_fill, layout.menu_quit_rect, border_radius=14)
    pygame.draw.rect(surface, DIVIDER_COLOR, layout.menu_quit_rect, width=1, border_radius=14)
    draw_text(surface, "Quit", fonts["big"], WHITE if quit_hover else (215, 220, 230), layout.menu_quit_rect.center)

    pygame.draw.circle(surface, GREEN, (24, layout.h - 33), 4)
    cap_img = fonts["small"].render(boot_caption, True, (195, 202, 218))
    surface.blit(cap_img, (36, layout.h - 42))


# ---------- board rendering ----------

def draw_board_and_coordinates(surface, game, static_bg, board_overlay, mouse_pos, fonts, icons, disc_sprites):
    L = game.layout
    surface.blit(static_bg, (0, 0))

    back_fill = SURFACE_HOVER if L.back_btn_rect.collidepoint(mouse_pos) else SURFACE_COLOR
    pygame.draw.rect(surface, back_fill, L.back_btn_rect, border_radius=12)
    draw_arrow(surface, L.back_btn_rect.center, "left", WHITE, size=9, width=3)

    active_board = game.review_board if (game.state == "reviewing" and game.review_board is not None) else game.board

    for row in range(ROWS):
        for col in range(COLS):
            piece = active_board[row][col]
            if piece != EMPTY:
                blit_disc(surface, piece, L.cell_center(row, col), disc_sprites)

    if game.falling is not None:
        x = L.cell_center(0, game.falling["col"])[0]
        blit_disc(surface, game.falling["piece"], (x, int(game.falling["y"])), disc_sprites)

    if game.state == "playing" and not game.is_bot_turn() and game.falling is None:
        if L.board_x <= mouse_pos[0] < L.board_x + L.board_w:
            col = (mouse_pos[0] - L.board_x) // L.cell
            if 0 <= col < COLS and find_open_row(game.board, col) is not None:
                x = L.cell_center(0, col)[0]
                blit_disc(surface, game.turn, (x, L.board_y - L.cell // 2 - 4), disc_sprites)

    surface.blit(board_overlay, (L.board_x, L.board_y))

    show_win = game.state == "over" or (game.state == "reviewing" and game.review_step == len(game.move_history))
    if game.winning_cells is not None and show_win:
        for row, col in game.winning_cells:
            pygame.draw.circle(surface, WHITE, L.cell_center(row, col), L.disc_r, 5)

    if game.state == "reviewing" and game.review_data is not None and game.review_step > 0:
        entry = game.review_data["moves"][game.review_step - 1]
        played_col = entry["column"]
        best_col = entry["best_column"]

        if best_col != played_col:
            prev_board = rebuild_board_up_to(game.move_history, game.review_step - 1, game.match_starter)
            best_row = find_open_row(prev_board, best_col)
            if best_row is not None:
                pygame.draw.circle(surface, GREEN_LIGHT, L.cell_center(best_row, best_col), L.disc_r - 6, 4)

        for r in range(ROWS):
            if active_board[r][played_col] != EMPTY:
                cx, cy = L.cell_center(r, played_col)
                offset = int(L.disc_r * 0.72)
                icon = icons[entry["label"]]
                surface.blit(icon, icon.get_rect(center=(cx + offset, cy - offset)))
                break

    if game.state in ("over", "reviewing"):
        draw_eval_bar(surface, L, game.eval_display, fonts)


# ---------- sleek sidebar rendering ----------

def draw_segmented_control(surface, container_rect, items, active_key, mouse_pos, font, active_fill):
    pygame.draw.rect(surface, SURFACE_COLOR, container_rect, border_radius=10)
    for key, label, rect in items:
        if key == active_key:
            pygame.draw.rect(surface, active_fill, rect, border_radius=8)
            txt_color = WHITE
        elif rect.collidepoint(mouse_pos):
            pygame.draw.rect(surface, SURFACE_HOVER, rect, border_radius=8)
            txt_color = WHITE
        else:
            txt_color = MUTED
        draw_text(surface, label, font, txt_color, rect.center)


def draw_sidebar(surface, game, mouse_pos, fonts, icons, avatars):
    L = game.layout
    pygame.draw.rect(surface, PANEL_COLOR, (L.game_area_w, 0, L.panel_w, L.h))
    pygame.draw.line(surface, DIVIDER_COLOR, (L.game_area_w, 0), (L.game_area_w, L.h), 1)

    title_img = fonts["title"].render("M4ke", True, WHITE)
    surface.blit(title_img, (L.px, 22))
    
    # sub = f"Playing {game.current_bot['label']}" if game.mode == "bot" else "Pass & Play • Two Players"
    # sub_img = fonts["small"].render(sub, True, MUTED)
    # surface.blit(sub_img, (L.px, 56))

    mode_items = [
        ("bot", "vs Bot", L.mode_bot_rect),
        ("friend", "Pass & Play", L.mode_friend_rect),
    ]
    draw_segmented_control(surface, L.mode_bar_rect, mode_items, game.mode, mouse_pos, fonts["small_bold"], GREEN)

    if game.mode == "bot":
        for idx, bot in enumerate(BOT_ROSTER):
            rect = L.bot_card_rects[idx]
            selected = (idx == game.bot_index)
            fill = SURFACE_ALT if selected else (SURFACE_HOVER if rect.collidepoint(mouse_pos) else SURFACE_COLOR)
            pygame.draw.rect(surface, fill, rect, border_radius=14)
            if selected:
                pygame.draw.rect(surface, bot["color"], rect, width=2, border_radius=14)

            draw_bot_avatar(surface, bot, "normal", (rect.centerx, rect.top + 32), L.small_avatar_size, avatars, tier="small")
            draw_text(surface, bot["name"], fonts["small_bold"], WHITE, (rect.centerx, rect.top + 66))
            draw_text(surface, f"({bot['difficulty'].title()})", fonts["micro"], bot["color"], (rect.centerx, rect.top + 85))

    top_y = 260 if game.mode == "bot" else 142

    if game.state == "reviewing":
        draw_review_sidebar(surface, game, top_y, mouse_pos, fonts, icons)
    else:
        draw_match_sidebar(surface, game, top_y, mouse_pos, fonts, avatars)

    can_start = not (game.mode == "bot" and game.bot_index is None)
    if not can_start:
        btn_color = SURFACE_ALT
    else:
        btn_color = GREEN_LIGHT if L.main_btn_rect.collidepoint(mouse_pos) else GREEN

    label = "Start Game" if game.state == "waiting" else ("New Game" if game.state == "playing" else "Play Again")
    # btn_color = GREEN_LIGHT if L.main_btn_rect.collidepoint(mouse_pos) else GREEN
    pygame.draw.rect(surface, GREEN_DARK, L.main_btn_rect.move(0, 4), border_radius=12)
    pygame.draw.rect(surface, btn_color, L.main_btn_rect, border_radius=12)
    draw_text(surface, label, fonts["big"], WHITE, L.main_btn_rect.center)


def draw_match_sidebar(surface, game, top_y, mouse_pos, fonts, avatars):
    L = game.layout
    bottom_limit = L.review_btn_rect.top - 14 if (game.state == "over" and game.move_history) else L.main_btn_rect.top - 14

    if game.mode == "bot":
        footer_h = 84
        footer_y = bottom_limit - footer_h

        bot_card_h = max(130, footer_y - top_y - 14)
        bot_rect = pygame.Rect(L.px, top_y, L.pw, bot_card_h)
        pygame.draw.rect(surface, SURFACE_COLOR, bot_rect, border_radius=14)

        bot = game.current_bot
        av_size = L.large_avatar_size
        av_center = (L.px + 20 + av_size // 2, top_y + 20 + av_size // 2)
        draw_bot_avatar(surface, bot, game.bot_mood, av_center, av_size, avatars, tier="large")

        text_x = L.px + 20 + av_size + 16
        name_img = fonts["text_bold"].render(bot["name"], True, WHITE)
        surface.blit(name_img, (text_x, top_y + 20))

        diff_img = fonts["tiny"].render(f"{bot['difficulty'].upper()} BOT", True, bot["color"])
        surface.blit(diff_img, (text_x, top_y + 46))

        # mood_tag = {"normal": "Focused", "trash": "Trash Talking", "sweet": "Impressed"}[game.bot_mood]
        # mood_img = fonts["micro"].render(f"• {mood_tag}", True, MUTED)
        # surface.blit(mood_img, (text_x, top_y + 66))

        div_y = top_y + 20 + av_size + 16
        pygame.draw.line(surface, DIVIDER_COLOR, (L.px + 20, div_y), (L.px + L.pw - 20, div_y), 1)

        bubble_rect = pygame.Rect(L.px + 20, div_y + 14, L.pw - 40, bot_rect.bottom - div_y - 22)
        draw_wrapped_text(surface, f"\"{game.bot_line}\"", fonts["text"], WHITE, bubble_rect, line_height=24, max_lines=5)

        footer_rect = pygame.Rect(L.px, footer_y, L.pw, footer_h)
        pygame.draw.rect(surface, SURFACE_COLOR, footer_rect, border_radius=12)

        status_txt, status_col = game.get_status()
        draw_text(surface, status_txt, fonts["small_bold"], status_col, (L.panel_cx, footer_y + 22))
        pygame.draw.line(surface, DIVIDER_COLOR, (L.px + 18, footer_y + 42), (L.px + L.pw - 18, footer_y + 42), 1)

        red_name, yellow_name = game.get_names()
        score_line = f"{red_name}: {game.red_wins}    •    Draws: {game.draws}    •    {yellow_name}: {game.yellow_wins}"
        draw_text(surface, score_line, fonts["tiny"], MUTED, (L.panel_cx, footer_y + 62))
    else:
        hero_rect = pygame.Rect(L.px, top_y, L.pw, 96)
        pygame.draw.rect(surface, SURFACE_COLOR, hero_rect, border_radius=12)
        status_txt, color = game.get_status()
        draw_text(surface, status_txt, fonts["big"], color, (L.panel_cx, top_y + 34))

        score_y = top_y + 112
        score_rect = pygame.Rect(L.px, score_y, L.pw, 96)
        pygame.draw.rect(surface, SURFACE_COLOR, score_rect, border_radius=12)

        red_name, yellow_name = game.get_names()
        cols_data = [
            (red_name, game.red_wins, RED_COLOR),
            ("Draws", game.draws, MUTED),
            (yellow_name, game.yellow_wins, YELLOW_COLOR),
        ]
        col_w = L.pw // 3
        for idx, (name, val, col) in enumerate(cols_data):
            cx = L.px + col_w * idx + col_w // 2
            if idx > 0:
                pygame.draw.line(surface, DIVIDER_COLOR, (L.px + col_w * idx, score_y + 18), (L.px + col_w * idx, score_y + 78), 1)
            draw_text(surface, str(val), fonts["big"], WHITE, (cx, score_y + 36))
            lbl_img = fonts["tiny"].render(name, True, MUTED)
            dot_x = cx - lbl_img.get_width() // 2 - 7
            pygame.draw.circle(surface, col, (dot_x, score_y + 70), 4)
            surface.blit(lbl_img, lbl_img.get_rect(midleft=(dot_x + 8, score_y + 70)))

    if game.state == "over" and game.move_history:
        rev_color = BLUE_LIGHT if L.review_btn_rect.collidepoint(mouse_pos) else BLUE_ACCENT
        pygame.draw.rect(surface, rev_color, L.review_btn_rect, border_radius=12)
        draw_text(surface, "Game Review", fonts["text_bold"], WHITE, L.review_btn_rect.center)


def draw_review_sidebar(surface, game, top_y, mouse_pos, fonts, icons):
    L = game.layout

    if game.review_loading:
        load_rect = pygame.Rect(L.px, top_y, L.pw, 120)
        pygame.draw.rect(surface, SURFACE_COLOR, load_rect, border_radius=12)
        done, total = game.review_progress
        draw_text(surface, "Analyzing Match...", fonts["big"], WHITE, (L.panel_cx, top_y + 42))
        draw_text(surface, f"Checking move {done} of {total}", fonts["small"], MUTED, (L.panel_cx, top_y + 80))
        return

    data = game.review_data
    if data is None:
        return

    acc_rect = pygame.Rect(L.px, top_y, L.pw, 82)
    pygame.draw.rect(surface, SURFACE_COLOR, acc_rect, border_radius=12)
    pygame.draw.line(surface, DIVIDER_COLOR, (L.panel_cx, top_y + 14), (L.panel_cx, top_y + 68), 1)

    red_name, yellow_name = game.get_names()
    half = L.pw // 2
    draw_text(surface, f"{data['accuracy'][ENG_RED]:.1f}%", fonts["big"], RED_COLOR, (L.px + half // 2, top_y + 32))
    draw_text(surface, f"{red_name} Accuracy", fonts["tiny"], MUTED, (L.px + half // 2, top_y + 60))

    draw_text(surface, f"{data['accuracy'][ENG_YELLOW]:.1f}%", fonts["big"], YELLOW_COLOR, (L.px + half + half // 2, top_y + 32))
    draw_text(surface, f"{yellow_name} Accuracy", fonts["tiny"], MUTED, (L.px + half + half // 2, top_y + 60))

    coach_y = top_y + 94
    coach_h = L.prev_btn_rect.top - coach_y - 12
    coach_rect = pygame.Rect(L.px, coach_y, L.pw, max(135, coach_h))
    pygame.draw.rect(surface, SURFACE_COLOR, coach_rect, border_radius=12)

    total_moves = len(game.move_history)
    step_lbl = fonts["tiny"].render(f"MOVE {game.review_step} / {total_moves}", True, MUTED)
    surface.blit(step_lbl, (L.px + 18, coach_y + 14))

    if game.review_step == 0:
        title_img = fonts["text_bold"].render("Starting Board", True, WHITE)
        surface.blit(title_img, (L.px + 18, coach_y + 42))
        body_rect = pygame.Rect(L.px + 18, coach_y + 74, L.pw - 36, 70)
        draw_wrapped_text(surface, "Use Next or the arrow keys to step through each move.", fonts["small"], MUTED, body_rect)
    else:
        entry = data["moves"][game.review_step - 1]
        label = entry["label"]
        meta = CLASSIFICATIONS[label]
        mover_name = red_name if entry["player"] == ENG_RED else yellow_name

        mover_col = RED_COLOR if entry["player"] == ENG_RED else YELLOW_COLOR
        mover_img = fonts["tiny"].render(mover_name.upper(), True, mover_col)
        surface.blit(mover_img, mover_img.get_rect(topright=(L.px + L.pw - 18, coach_y + 14)))

        icon = icons[label]
        surface.blit(icon, icon.get_rect(center=(L.px + 34, coach_y + 52)))
        head_img = fonts["text_bold"].render(f"{entry['notation']} is {label}", True, meta["color"])
        surface.blit(head_img, head_img.get_rect(midleft=(L.px + 58, coach_y + 52)))

        body_rect = pygame.Rect(L.px + 18, coach_y + 82, L.pw - 36, 72)
        draw_wrapped_text(surface, entry["comment"], fonts["small"], WHITE, body_rect, line_height=20)

    draw_nav_button(surface, L.prev_btn_rect, "Prev", "left", mouse_pos, fonts["small_bold"])
    draw_nav_button(surface, L.next_btn_rect, "Next", "right", mouse_pos, fonts["small_bold"])


def draw_confetti(surface, game):
    for p in game.confetti:
        w = p["size"]
        h = max(2, int(abs(math.sin(p["flip"])) * p["size"]))
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (int(p["x"]), int(p["y"]))
        pygame.draw.rect(surface, p["color"], rect)


# ---------- entry point ----------

def main():
    flags = pygame.FULLSCREEN | pygame.DOUBLEBUF
    try:
        screen = pygame.display.set_mode((0, 0), flags, vsync=1)
    except TypeError:
        screen = pygame.display.set_mode((0, 0), flags)

    screen_w, screen_h = screen.get_size()
    pygame.display.set_caption("M4ke — Connect Four")
    clock = pygame.time.Clock()

    layout = Layout(screen_w, screen_h)
    fonts = {
        "cool_hero": load_font(88, bold=True, filename="coolfont.ttf"),
        "title": load_font(28, bold=True),
        "big": load_font(22, bold=True),
        "text": load_font(17),
        "text_bold": load_font(18, bold=True),
        "small": load_font(14),
        "small_bold": load_font(14, bold=True),
        "tiny": load_font(12, bold=True),
        "micro": load_font(11, bold=True),
        "coord": load_font(17, bold=True),
    }
    icons = load_badge_icons(layout.badge_size)
    avatars = load_bot_avatars(layout.small_avatar_size, layout.large_avatar_size)
    disc_sprites = make_disc_sprites(layout.disc_r)
    menu_discs = make_disc_sprites(18)

    menu_bg = load_menu_background(screen_w, screen_h)
    night_sky = NightSkyEffect(screen_w, screen_h)
    boot_caption = random.choice(BOOT_CAPTIONS)

    game = Game(layout)
    static_bg = layout.make_static_game_bg(fonts["coord"])
    board_overlay = layout.make_board_overlay()

    while True:
        dt = min(0.05, clock.tick(60) / 1000.0)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                game.handle_click(event.pos)
            if event.type == pygame.KEYDOWN:
                game.handle_key(event.key)

        if game.screen_mode == "menu":
            night_sky.update(dt)
            draw_main_menu(screen, layout, menu_bg, night_sky, boot_caption, mouse_pos, fonts, menu_discs)
        else:
            game.update(dt)
            draw_board_and_coordinates(screen, game, static_bg, board_overlay, mouse_pos, fonts, icons, disc_sprites)
            draw_sidebar(screen, game, mouse_pos, fonts, icons, avatars)
            draw_confetti(screen, game)

        pygame.display.flip()


if __name__ == "__main__":
    main()