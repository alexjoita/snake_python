import pygame
import random

# Initialize pygame
pygame.init()

# Configurable settings
WIDTH = 800
HEIGHT = 600
CELL_SIZE = 20
FOOD_COLOR = (255, 0, 0)
BG_COLOR = (0, 0, 0)
SPEED = 10  # Snake speed (higher is faster)
# Snake gradient colors (head -> tail)
HEAD_COLOR = (0, 220, 120)
TAIL_COLOR = (0, 90, 30)
BOOST_MULTIPLIER = 2  # Speed multiplier while holding space
# Space-held scoring
SPACE_SCORE_INTERVAL = 0.25  # seconds per score while holding space
SPACE_SCORE_AMOUNT = 1
HIGH_SCORE_FILE = "highscores.txt"

# Set up display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# Snake and food setup
snake = [(100, 100)]
direction = (CELL_SIZE, 0)
food = (random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE, 
        random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE)
clock = pygame.time.Clock()
# fonts
font = pygame.font.SysFont(None, 28)
big_font = pygame.font.SysFont(None, 56)

def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def draw_snake():
    length = len(snake)
    for idx, segment in enumerate(snake):
        t = idx / (length - 1) if length > 1 else 0
        color = lerp_color(HEAD_COLOR, TAIL_COLOR, t)
        # base rect with slight rounding
        rect = pygame.Rect(*segment, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, color, rect, border_radius=6)
        # subtle highlight overlay (semi-transparent)
        highlight = lerp_color(color, (255, 255, 255), 0.25)
        overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (*highlight, 60), (2, 2, CELL_SIZE - 4, (CELL_SIZE // 2),), border_radius=5)
        screen.blit(overlay, segment)

def draw_food():
    pygame.draw.rect(screen, FOOD_COLOR, (*food, CELL_SIZE, CELL_SIZE), border_radius=6)


# Eat effect: expanding, fading circle
class EatEffect:
    def __init__(self, pos):
        self.x, self.y = pos
        self.radius = 4
        self.max_radius = 40
        self.alpha = 100

    def update(self):
        self.radius += 3
        self.alpha -= 12
        return self.alpha > 0 and self.radius < self.max_radius

    def draw(self, surface):
        if self.alpha <= 0:
            return
        s = pygame.Surface((self.max_radius * 2, self.max_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (255, 255, 180, max(0, int(self.alpha))), (self.max_radius, self.max_radius), int(self.radius))
        surface.blit(s, (self.x - self.max_radius, self.y - self.max_radius), special_flags=pygame.BLEND_PREMULTIPLIED)

effects = []
space_score_acc = 0.0
high_score = 0

def move_snake():
    global food, effects, score
    new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
    if new_head in snake or new_head[0] < 0 or new_head[1] < 0 or new_head[0] >= WIDTH or new_head[1] >= HEIGHT:
        return False
    snake.insert(0, new_head)
    if new_head == food:
        # spawn eat effect at center of the eaten cell
        cx = food[0] + CELL_SIZE // 2
        cy = food[1] + CELL_SIZE // 2
        effects.append(EatEffect((cx, cy)))
        score += 1
        food = (random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE, 
                random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE)
    else:
        snake.pop()
    return True

def draw_score():
    txt = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(txt, (10, 10))


def draw_score_table():
    # draw single-line score at bottom center
    def draw_bottom_score():
        txt = f"Score: {score}    High: {high_score}"
        surf = font.render(txt, True, (255, 255, 255))
        padding_x = 12
        padding_y = 6
        box_w = surf.get_width() + padding_x * 2
        box_h = surf.get_height() + padding_y * 2
        box_x = WIDTH // 2 - box_w // 2
        box_y = HEIGHT - box_h - 10
        # background box
        pygame.draw.rect(screen, (20, 20, 20), (box_x, box_y, box_w, box_h), border_radius=6)
        pygame.draw.rect(screen, (90, 90, 90), (box_x, box_y, box_w, box_h), 2, border_radius=6)
        screen.blit(surf, (box_x + padding_x, box_y + padding_y))
    return draw_bottom_score


def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read().strip() or 0)
    except Exception:
        return 0


def save_high_score(v):
    try:
        with open(HIGH_SCORE_FILE, "w") as f:
            f.write(str(int(v)))
    except Exception:
        pass


def reset_game():
    global snake, direction, food, effects, score, running
    snake = [(100, 100)]
    direction = (CELL_SIZE, 0)
    food = (random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE,
            random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE)
    effects = []
    score = 0
    running = True
    global space_score_acc, high_score
    space_score_acc = 0.0
    high_score = load_high_score()


def show_game_over():
    button_rect = pygame.Rect(WIDTH // 2 - 80, HEIGHT // 2 + 40, 160, 44)
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    while True:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return False
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_r:
                    return True
                if ev.key == pygame.K_ESCAPE:
                    return False
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if button_rect.collidepoint(ev.pos):
                    return True

        screen.blit(overlay, (0, 0))
        title = big_font.render("Game Over", True, (255, 255, 255))
        sc = font.render(f"Score: {score}", True, (255, 255, 255))
        hs_txt = font.render(f"High: {high_score}", True, (255, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 80))
        screen.blit(sc, (WIDTH // 2 - sc.get_width() // 2, HEIGHT // 2 - 20))
        screen.blit(hs_txt, (WIDTH // 2 - hs_txt.get_width() // 2, HEIGHT // 2 + 4))

        pygame.draw.rect(screen, (70, 130, 180), button_rect, border_radius=8)
        btn_txt = font.render("Restart", True, (255, 255, 255))
        screen.blit(btn_txt, (button_rect.centerx - btn_txt.get_width() // 2, button_rect.centery - btn_txt.get_height() // 2))

        pygame.display.flip()
        clock.tick(30)


app_running = True
reset_game()
while app_running:
    # in-game loop
    while running:
        screen.fill(BG_COLOR)
        # process events; allow only one direction change per frame
        next_direction = direction
        direction_changed = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                app_running = False
            elif event.type == pygame.KEYDOWN:
                if not direction_changed:
                    if event.key == pygame.K_UP and direction != (0, CELL_SIZE):
                        next_direction = (0, -CELL_SIZE)
                        direction_changed = True
                    elif event.key == pygame.K_DOWN and direction != (0, -CELL_SIZE):
                        next_direction = (0, CELL_SIZE)
                        direction_changed = True
                    elif event.key == pygame.K_LEFT and direction != (CELL_SIZE, 0):
                        next_direction = (-CELL_SIZE, 0)
                        direction_changed = True
                    elif event.key == pygame.K_RIGHT and direction != (-CELL_SIZE, 0):
                        next_direction = (CELL_SIZE, 0)
                        direction_changed = True

        # commit direction change once per frame
        direction = next_direction


        # speed boost while space is held; also accumulate score while held
        keys = pygame.key.get_pressed()
        current_speed = SPEED * (BOOST_MULTIPLIER if keys[pygame.K_SPACE] else 1)

        # tick the clock and get delta time
        dt_ms = clock.tick(current_speed)
        dt = dt_ms / 1000.0

        if keys[pygame.K_SPACE]:
            space_score_acc += dt
            while space_score_acc >= SPACE_SCORE_INTERVAL:
                space_score_acc -= SPACE_SCORE_INTERVAL
                score += SPACE_SCORE_AMOUNT
        
        if not move_snake():
            running = False

        draw_snake()
        draw_food()

        # update and draw eat effects
        for e in effects[:]:
            e.draw(screen)
            if not e.update():
                effects.remove(e)

        # draw bottom single-line score
        draw_bottom_score = draw_score_table()
        draw_bottom_score()
        pygame.display.flip()

    # game over: show overlay and wait for restart or quit
    restart = show_game_over()
    if restart:
        reset_game()
    else:
        app_running = False

pygame.quit()
