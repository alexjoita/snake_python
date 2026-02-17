import pygame
import random

# Initialize pygame
pygame.init()
pygame.mixer.init()  # Initialize mixer for sound effects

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
HIGH_SCORE_FILE = "highscores.txt"

# Sound files
def load_sound(filename):
    """Load sound file with fallback if file doesn't exist."""
    try:
        return pygame.mixer.Sound(filename)
    except:
        return None

# Load sounds
sound_eat = load_sound("sounds/eat.wav")
sound_expire = load_sound("sounds/expire.wav")
sound_gameover = load_sound("sounds/gameover.wav")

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
        
        if idx == 0:  # Head
            # Draw head as filled circle for more realistic look
            center_x = segment[0] + CELL_SIZE // 2
            center_y = segment[1] + CELL_SIZE // 2
            pygame.draw.circle(screen, color, (center_x, center_y), CELL_SIZE // 2)
            # Add shine/gloss effect on head
            shine_color = lerp_color(color, (255, 255, 255), 0.4)
            pygame.draw.circle(screen, shine_color, (center_x - 3, center_y - 3), 3)
            # Draw eyes based on direction
            eye_color = (0, 0, 0)
            if direction == (CELL_SIZE, 0):  # Moving right
                pygame.draw.circle(screen, eye_color, (center_x + 4, center_y - 2), 2)
                pygame.draw.circle(screen, eye_color, (center_x + 4, center_y + 2), 2)
            elif direction == (-CELL_SIZE, 0):  # Moving left
                pygame.draw.circle(screen, eye_color, (center_x - 4, center_y - 2), 2)
                pygame.draw.circle(screen, eye_color, (center_x - 4, center_y + 2), 2)
            elif direction == (0, -CELL_SIZE):  # Moving up
                pygame.draw.circle(screen, eye_color, (center_x - 2, center_y - 4), 2)
                pygame.draw.circle(screen, eye_color, (center_x + 2, center_y - 4), 2)
            elif direction == (0, CELL_SIZE):  # Moving down
                pygame.draw.circle(screen, eye_color, (center_x - 2, center_y + 4), 2)
                pygame.draw.circle(screen, eye_color, (center_x + 2, center_y + 4), 2)
        elif idx == length - 1:  # Tail
            # Draw tail as tapered/pointed
            rect = pygame.Rect(*segment, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect, border_radius=10)
            # Add gradient effect for tapered look
            tail_surface = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            tail_color = (*color, 180)
            pygame.draw.circle(tail_surface, tail_color, (CELL_SIZE // 2, CELL_SIZE // 2), CELL_SIZE // 3)
            screen.blit(tail_surface, segment)
        else:  # Body
            rect = pygame.Rect(*segment, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect, border_radius=6)
            # subtle highlight overlay (semi-transparent)
            highlight = lerp_color(color, (255, 255, 255), 0.25)
            overlay = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(overlay, (*highlight, 60), (2, 2, CELL_SIZE - 4, (CELL_SIZE // 2),), border_radius=5)
            screen.blit(overlay, segment)

def draw_food():
    pygame.draw.rect(screen, FOOD_COLOR, (*food, CELL_SIZE, CELL_SIZE), border_radius=6)
    # Draw countdown timer above food
    time_remaining = max(0, FOOD_TIMEOUT - (pygame.time.get_ticks() - food_spawn_time) / 1000)
    timer_color = (100, 255, 100) if time_remaining > 5 else (255, 255, 100) if time_remaining > 2 else (255, 100, 100)
    timer_txt = font.render(f"{time_remaining:.1f}s", True, timer_color)
    screen.blit(timer_txt, (food[0] + CELL_SIZE // 2 - timer_txt.get_width() // 2, food[1] - 25))


# Eat effect: expanding, fading circle with random colors
EAT_EFFECT_COLORS = [
    (255, 100, 100),  # Red
    (100, 255, 100),  # Green
    (100, 100, 255),  # Blue
    (255, 255, 100),  # Yellow
    (255, 100, 255),  # Magenta
    (100, 255, 255),  # Cyan
    (255, 200, 100),  # Orange
    (200, 100, 255),  # Purple
]

class EatEffect:
    def __init__(self, pos, color=None):
        self.x, self.y = pos
        self.radius = 2
        self.max_radius = 20
        self.alpha = 200
        self.color = color or random.choice(EAT_EFFECT_COLORS)

    def update(self):
        self.radius += 3
        self.alpha -= 12
        return self.alpha > 0 and self.radius < self.max_radius

    def draw(self, surface):
        if self.alpha <= 0:
            return
        s = pygame.Surface((self.max_radius * 2, self.max_radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, max(0, int(self.alpha))), (self.max_radius, self.max_radius), int(self.radius))
        surface.blit(s, (self.x - self.max_radius, self.y - self.max_radius), special_flags=pygame.BLEND_PREMULTIPLIED)

effects = []
current_speed = SPEED
high_score = 0
food_spawn_time = 0  # Time when current food was spawned
FOOD_TIMEOUT = 10  # Food disappears after 10 seconds
FOOD_PENALTY = 2  # Score penalty when food expires

def move_snake():
    global food, effects, score, current_speed, food_spawn_time
    new_head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
    
    # Wrap around walls (teleport to opposite side)
    new_x = new_head[0] % WIDTH
    new_y = new_head[1] % HEIGHT
    new_head = (new_x, new_y)
    
    # Check if snake hits itself
    if new_head in snake:
        return False
    
    snake.insert(0, new_head)
    if new_head == food:
        # spawn eat effect at center of the eaten cell
        cx = food[0] + CELL_SIZE // 2
        cy = food[1] + CELL_SIZE // 2
        effects.append(EatEffect((cx, cy)))
        score += 1
        # Increase speed every 2 eaten dots
        if score % 2 == 0:
            current_speed += 1
        # Play eat sound
        if sound_eat:
            sound_eat.play()
        food = (random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE, 
                random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE)
        food_spawn_time = pygame.time.get_ticks()  # Reset timer for new food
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
    global snake, direction, food, effects, score, running, current_speed, food_spawn_time
    snake = [(100, 100)]
    direction = (CELL_SIZE, 0)
    food = (random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE,
            random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE)
    effects = []
    score = 0
    running = True
    current_speed = SPEED
    food_spawn_time = pygame.time.get_ticks()  # Initialize food timer
    global high_score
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


def show_speed_selection():
    """Display speed selection menu at game start."""
    speed_options = [
        {"label": "Easy", "speed": 10, "color": (100, 200, 100)},
        {"label": "Normal", "speed": 15, "color": (100, 150, 200)},
        {"label": "Hard", "speed": 20, "color": (200, 100, 100)},
        {"label": "Insane", "speed": 30, "color": (200, 100, 200)},
    ]
    
    button_height = 60
    button_width = 200
    button_spacing = 20
    total_height = len(speed_options) * (button_height + button_spacing)
    start_y = HEIGHT // 2 - total_height // 2
    
    buttons = []
    for idx, option in enumerate(speed_options):
        y = start_y + idx * (button_height + button_spacing)
        button_rect = pygame.Rect(WIDTH // 2 - button_width // 2, y, button_width, button_height)
        buttons.append((button_rect, option))
    
    selected_speed = None
    while selected_speed is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return 10  # Default to normal speed if quit
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button_rect, option in buttons:
                    if button_rect.collidepoint(event.pos):
                        selected_speed = option["speed"]
                        break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    selected_speed = speed_options[0]["speed"]
                elif event.key == pygame.K_2:
                    selected_speed = speed_options[1]["speed"]
                elif event.key == pygame.K_3:
                    selected_speed = speed_options[2]["speed"]
                elif event.key == pygame.K_4:
                    selected_speed = speed_options[3]["speed"]
        
        screen.fill(BG_COLOR)
        title = big_font.render("Select Speed", True, (255, 255, 255))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 50))
        
        for button_rect, option in buttons:
            pygame.draw.rect(screen, option["color"], button_rect, border_radius=8)
            btn_txt = font.render(option["label"], True, (0, 0, 0))
            screen.blit(btn_txt, (button_rect.centerx - btn_txt.get_width() // 2, button_rect.centery - btn_txt.get_height() // 2))
        
        # Show keyboard hint
        hint_txt = font.render("Press 1-4 or Click", True, (200, 200, 200))
        screen.blit(hint_txt, (WIDTH // 2 - hint_txt.get_width() // 2, HEIGHT - 80))
        
        pygame.display.flip()
        clock.tick(30)
    
    return selected_speed


app_running = True
# Show speed selection menu at game start
SPEED = show_speed_selection()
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

        # speed boost while space is held
        keys = pygame.key.get_pressed()
        speed_to_use = current_speed * (BOOST_MULTIPLIER if keys[pygame.K_SPACE] else 1)

        # tick the clock
        dt_ms = clock.tick(speed_to_use)
        
        # Check if food has expired
        time_elapsed = (pygame.time.get_ticks() - food_spawn_time) / 1000
        if time_elapsed > FOOD_TIMEOUT:
            # Play expire sound
            if sound_expire:
                sound_expire.play()
            score -= FOOD_PENALTY
            score = max(0, score)  # Prevent negative score
            food = (random.randint(0, WIDTH // CELL_SIZE - 1) * CELL_SIZE, 
                    random.randint(0, HEIGHT // CELL_SIZE - 1) * CELL_SIZE)
            food_spawn_time = pygame.time.get_ticks()  # Reset timer for new food
        
        if not move_snake():
            # Play game over sound
            if sound_gameover:
                sound_gameover.play()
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
