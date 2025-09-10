import os
import sys
import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame


# ----------------------
# Config and constants
# ----------------------
CELL_SIZE = 20
COLS = 32
ROWS = 24
WIDTH = COLS * CELL_SIZE
HEIGHT = ROWS * CELL_SIZE
CAPTION = "Snake - Pygame"

# Dynamic speed: lower delay = faster snake (in milliseconds per step)
BASE_MOVE_DELAY = 150
MIN_MOVE_DELAY = 60
DELAY_STEP_PER_POINT = 5

# Note: Support links are kept only in README (not in-game)

# High score file path (next to this script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HIGH_SCORE_PATH = os.path.join(BASE_DIR, "highscore.txt")


@dataclass
class Color:
    r: int
    g: int
    b: int

    def as_tuple(self) -> Tuple[int, int, int]:
        return (self.r, self.g, self.b)


# Palette
BG_TOP = Color(20, 24, 38)       # dark blue
BG_BOTTOM = Color(30, 32, 46)    # slightly lighter
GRID = Color(45, 50, 66)
SNAKE = Color(80, 220, 100)
SNAKE_HEAD = Color(140, 250, 160)
FOOD = Color(255, 98, 97)        # coral red
TEXT = Color(230, 235, 240)
TEXT_MUTED = Color(160, 165, 175)
UI_ACCENT = Color(90, 170, 255)


Vec2 = pygame.math.Vector2


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def draw_vertical_gradient(surface: pygame.Surface, top: Color, bottom: Color) -> None:
    """Draw a simple vertical gradient background."""
    for y in range(HEIGHT):
        t = y / max(HEIGHT - 1, 1)
        r = int(lerp(top.r, bottom.r, t))
        g = int(lerp(top.g, bottom.g, t))
        b = int(lerp(top.b, bottom.b, t))
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_grid(surface: pygame.Surface) -> None:
    for x in range(0, WIDTH, CELL_SIZE):
        pygame.draw.line(surface, GRID.as_tuple(), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL_SIZE):
        pygame.draw.line(surface, GRID.as_tuple(), (0, y), (WIDTH, y))


def load_high_score() -> int:
    try:
        with open(HIGH_SCORE_PATH, "r", encoding="utf-8") as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_high_score(score: int) -> None:
    try:
        with open(HIGH_SCORE_PATH, "w", encoding="utf-8") as f:
            f.write(str(score))
    except Exception:
        # Ignore write errors; game should still be playable
        pass


class Button:
    def __init__(self, rect: pygame.Rect, text: str, font: pygame.font.Font, on_click):
        self.rect = rect
        self.text = text
        self.font = font
        self.on_click = on_click

    def draw(self, surface: pygame.Surface, mouse_pos: Tuple[int, int]):
        hovered = self.rect.collidepoint(mouse_pos)
        bg = (50, 56, 72) if not hovered else (65, 72, 92)
        pygame.draw.rect(surface, bg, self.rect, border_radius=10)
        pygame.draw.rect(surface, UI_ACCENT.as_tuple(), self.rect, width=2, border_radius=10)

        label = self.font.render(self.text, True, TEXT.as_tuple())
        label_rect = label.get_rect(center=self.rect.center)
        surface.blit(label, label_rect)

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()


class SnakeGame:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.font_small = pygame.font.SysFont("bahnschrift", 18)
        self.font = pygame.font.SysFont("bahnschrift", 24)
        self.font_large = pygame.font.SysFont("bahnschrift", 40)

        self.high_score = load_high_score()

        self.move_event = pygame.USEREVENT + 1
        self.reset()

    def reset(self):
        center = Vec2(COLS // 2, ROWS // 2)
        self.snake: List[Vec2] = [center, center + Vec2(-1, 0), center + Vec2(-2, 0)]
        self.direction = Vec2(1, 0)
        self.pending_direction = Vec2(1, 0)
        self.spawn_food()
        self.score = 0
        self.paused = False
        self.game_over = False
        self.update_speed_timer()

    def update_speed_timer(self):
        delay = max(MIN_MOVE_DELAY, BASE_MOVE_DELAY - self.score * DELAY_STEP_PER_POINT)
        pygame.time.set_timer(self.move_event, delay)

    def spawn_food(self):
        positions = { (int(p.x), int(p.y)) for p in self.snake }
        while True:
            pos = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if pos not in positions:
                self.food = Vec2(*pos)
                return

    def set_direction(self, new_dir: Vec2):
        # Prevent reversing directly
        if (new_dir + self.direction) != Vec2(0, 0):
            self.pending_direction = new_dir

    def step(self):
        if self.paused or self.game_over:
            return
        self.direction = self.pending_direction
        new_head = self.snake[0] + self.direction

        # Collisions with walls
        if (new_head.x < 0 or new_head.x >= COLS or new_head.y < 0 or new_head.y >= ROWS):
            self.on_game_over()
            return

        # Collisions with self
        if any(int(seg.x) == int(new_head.x) and int(seg.y) == int(new_head.y) for seg in self.snake):
            self.on_game_over()
            return

        # Move snake
        self.snake.insert(0, new_head)

        # Eat food
        if int(new_head.x) == int(self.food.x) and int(new_head.y) == int(self.food.y):
            self.score += 1
            if self.score > self.high_score:
                self.high_score = self.score
                save_high_score(self.high_score)
            self.spawn_food()
            self.update_speed_timer()
        else:
            self.snake.pop()

    def on_game_over(self):
        self.game_over = True
        pygame.time.set_timer(self.move_event, 0)

    def toggle_pause(self):
        if self.game_over:
            return
        self.paused = not self.paused

    def draw_snake(self, surface: pygame.Surface):
        # Draw body
        for i, seg in enumerate(self.snake):
            x = int(seg.x) * CELL_SIZE
            y = int(seg.y) * CELL_SIZE
            rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
            color = SNAKE_HEAD.as_tuple() if i == 0 else SNAKE.as_tuple()
            pygame.draw.rect(surface, color, rect, border_radius=6)

        # Eyes on the head
        head = self.snake[0]
        hx = int(head.x) * CELL_SIZE
        hy = int(head.y) * CELL_SIZE
        eye_offset = Vec2(0, 0)
        if self.direction.x > 0:
            eye_offset = Vec2(6, 6)
        elif self.direction.x < 0:
            eye_offset = Vec2(2, 6)
        elif self.direction.y > 0:
            eye_offset = Vec2(6, 6)
        elif self.direction.y < 0:
            eye_offset = Vec2(6, 2)
        eye_radius = 3
        pygame.draw.circle(surface, (25, 30, 40), (hx + int(eye_offset.x), hy + int(eye_offset.y)), eye_radius)
        pygame.draw.circle(surface, (25, 30, 40), (hx + CELL_SIZE - int(eye_offset.x), hy + int(eye_offset.y)), eye_radius)

    def draw_food(self, surface: pygame.Surface):
        x = int(self.food.x) * CELL_SIZE + CELL_SIZE // 2
        y = int(self.food.y) * CELL_SIZE + CELL_SIZE // 2
        pygame.draw.circle(surface, FOOD.as_tuple(), (x, y), CELL_SIZE // 2 - 2)
        # A tiny leaf
        pygame.draw.circle(surface, (60, 200, 90), (x + 5, y - 10), 3)

    def draw_ui(self, surface: pygame.Surface):
        # Score text
        score_text = self.font.render(f"Score: {self.score}", True, TEXT.as_tuple())
        hs_text = self.font.render(f"High: {self.high_score}", True, TEXT.as_tuple())
        surface.blit(score_text, (10, 8))
        surface.blit(hs_text, (WIDTH - hs_text.get_width() - 10, 8))

    def draw(self):
        draw_vertical_gradient(self.screen, BG_TOP, BG_BOTTOM)
        draw_grid(self.screen)
        self.draw_food(self.screen)
        self.draw_snake(self.screen)
        self.draw_ui(self.screen)

        if self.paused and not self.game_over:
            self.draw_overlay("Paused - press P to resume")
        if self.game_over:
            self.draw_overlay("Game Over - R: Restart  M: Menu")

        pygame.display.flip()

    def draw_overlay(self, text: str):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        self.screen.blit(overlay, (0, 0))

        label = self.font_large.render(text, True, TEXT.as_tuple())
        rect = label.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(label, rect)

    def handle_keydown(self, key: int):
        if key in (pygame.K_LEFT, pygame.K_a):
            self.set_direction(Vec2(-1, 0))
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.set_direction(Vec2(1, 0))
        elif key in (pygame.K_UP, pygame.K_w):
            self.set_direction(Vec2(0, -1))
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.set_direction(Vec2(0, 1))
        elif key == pygame.K_p:
            self.toggle_pause()
        elif key == pygame.K_r and self.game_over:
            self.reset()


class MainMenu:
    def __init__(self, screen: pygame.Surface, start_game_cb):
        self.screen = screen
        self.font = pygame.font.SysFont("bahnschrift", 28)
        self.title_font = pygame.font.SysFont("bahnschrift", 44)
        self.buttons: List[Button] = []
        self._build_ui(start_game_cb)

    def _build_ui(self, start_game_cb):
        btn_w, btn_h = 220, 48
        cx = WIDTH // 2 - btn_w // 2
        start_y = HEIGHT // 2 - 40
        spacing = 14

        self.buttons = [
            Button(pygame.Rect(cx, start_y + i * (btn_h + spacing), btn_w, btn_h), label, self.font, action)
            for i, (label, action) in enumerate([
                ("Start Game", start_game_cb),
                ("Quit", lambda: sys.exit(0)),
            ])
        ]

    def draw(self):
        draw_vertical_gradient(self.screen, BG_TOP, BG_BOTTOM)
        draw_grid(self.screen)

        title = self.title_font.render("Snake", True, TEXT.as_tuple())
        subtitle = self.font.render("Arrows/WASD to move, P to pause", True, TEXT_MUTED.as_tuple())
        self.screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 120)))
        self.screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 80)))

        mouse_pos = pygame.mouse.get_pos()
        for b in self.buttons:
            b.draw(self.screen, mouse_pos)

        # No in-game support prompts per project preference

        pygame.display.flip()

    def handle_event(self, event: pygame.event.Event):
        for b in self.buttons:
            b.handle_event(event)


def run():
    pygame.init()
    pygame.display.set_caption(CAPTION)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    clock = pygame.time.Clock()
    state = "menu"  # or "game"
    game = SnakeGame(screen)
    menu = MainMenu(screen, start_game_cb=lambda: switch_to_game())

    def handle_common_events(evt):
        nonlocal state
        if evt.type == pygame.QUIT:
            pygame.quit()
            sys.exit(0)
        if evt.type == pygame.KEYDOWN and evt.key == pygame.K_ESCAPE:
            if state == "game":
                # ESC from game returns to menu
                state = "menu"
            else:
                pygame.quit()
                sys.exit(0)

    def switch_to_game():
        nonlocal state
        game.reset()
        state = "game"

    while True:
        for event in pygame.event.get():
            handle_common_events(event)

            if state == "game":
                if event.type == game.move_event:
                    game.step()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_m and game.game_over:
                        state = "menu"
                    else:
                        game.handle_keydown(event.key)
            else:  # menu
                menu.handle_event(event)

        if state == "game":
            game.draw()
        else:
            menu.draw()

        clock.tick(60)


if __name__ == "__main__":
    run()

