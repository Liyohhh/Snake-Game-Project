import pygame
import sys
import random
import sqlite3
import datetime
import os
import time
from GameOver import show_game_over_screen
from Settingpage import load_settings

pygame.init()
pygame.mixer.init()  # Initialize sound mixer

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# EARTHY NATURAL PALETTE (matching FrontPage.py)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BROWN = (61, 43, 31)  # Rich dark brown for grid
LIGHT_BROWN = (158, 121, 86)  # Warm light brown for grid
SAGE_GREEN = (118, 150, 86)  # Muted green for snake
TERRACOTTA = (194, 92, 62)  # Warm red for apple
CREAM = (242, 230, 207)  # Cream for background/accents
DARK_GREEN = (53, 79, 47)  # Dark green for buttons
STEM_COLOR = (77, 45, 24)
LEAF_COLOR = (107, 191, 89)
SHADOW_COLOR = (50, 50, 50, 80)
OVERLAY_SHADOW = (0, 0, 0, 100)
GREEN = (8, 160, 69)  # Added back for score text
SCORE_BORDER_COLOR = (158, 121, 86)  # Light brown border that complements the palette

TILE_SIZE = 50
snake_block_size = 40  # Match FrontPage.py size
food_size = 50

# Load fonts
try:
    score_font = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 24)
    countdown_font = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 100)
    pause_font_large = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 72)
    pause_font_small = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 17)
except:
    # Fallback to system fonts if custom fonts not available
    score_font = pygame.font.SysFont("Arial", 24, bold=True)
    countdown_font = pygame.font.SysFont("Arial", 100, bold=True)
    pause_font_large = pygame.font.SysFont("Arial", 72, bold=True)
    pause_font_small = pygame.font.SysFont("Arial", 24, bold=True)

clock = pygame.time.Clock()

# Load food images safely
food_images = {}
try:
    food_images["apple"] = pygame.transform.scale(
        pygame.image.load(os.path.join("images", "apple.png")).convert_alpha(), (food_size, food_size))
except pygame.error as e:
    print(f"Error loading apple.png: {e}")
try:
    food_images["mango"] = pygame.transform.scale(
        pygame.image.load(os.path.join("images", "mango.png")).convert_alpha(), (food_size, food_size))
except pygame.error as e:
    print(f"Error loading mango.png: {e}")
try:
    food_images["watermelon"] = pygame.transform.scale(
        pygame.image.load(os.path.join("images", "watermelon.png")).convert_alpha(), (food_size, food_size))
except pygame.error as e:
    print(f"Error loading watermelon.png: {e}")

# Load sounds
try:
    chomp_sound = pygame.mixer.Sound(os.path.join("sounds", "Chomp Sfx.wav"))
except:
    print("Error loading chomp sound")
    chomp_sound = None

try:
    click_sound = pygame.mixer.Sound(os.path.join("sounds", "Clicking Sfx.mp3"))
except:
    print("Error loading click sound")
    click_sound = None

try:
    countdown_sound = pygame.mixer.Sound(os.path.join("sounds", "Countdown.mp3"))
    countdown_sound.set_volume(0.15)  # Set volume to 15%
except:
    print("Error loading countdown sound")
    countdown_sound = None


def get_db_connection():
    conn = sqlite3.connect('snake_scores.db')
    return conn


def create_table():
    conn = get_db_connection()
    c = conn.cursor()
    c.execute('''
              CREATE TABLE IF NOT EXISTS scores
              (
                  id
                  INTEGER
                  PRIMARY
                  KEY,
                  score
                  INTEGER,
                  timestamp
                  DATETIME
              )
              ''')
    conn.commit()
    conn.close()


def save_score(score):
    conn = get_db_connection()
    c = conn.cursor()
    c.execute("INSERT INTO scores (score, timestamp) VALUES (?, ?)", (score, datetime.datetime.now()))
    conn.commit()
    conn.close()


def draw_grid_background():
    # Restore the original alternating grid pattern
    for row in range(HEIGHT // TILE_SIZE + 1):
        for col in range(WIDTH // TILE_SIZE + 1):
            color = DARK_BROWN if (row + col) % 2 == 0 else LIGHT_BROWN
            pygame.draw.rect(screen, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    shadow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shadow.fill(OVERLAY_SHADOW)
    screen.blit(shadow, (0, 0))


def draw_snake(snake_segments, snake_color, direction, is_colliding=False):
    # Calculate offset to center snake in grid tiles (matching FrontPage.py exactly)
    offset_x = (TILE_SIZE - snake_block_size) // 2
    offset_y = (TILE_SIZE - snake_block_size) // 2

    # Draw snake body segments (matching FrontPage.py exactly but with better connection)
    for i, segment in enumerate(snake_segments):
        x, y = segment

        # Apply offset to center snake in grid tiles
        centered_x = x + offset_x
        centered_y = y + offset_y

        # Draw shadow (exactly like FrontPage.py)
        shadow_rect = pygame.Rect(centered_x + 4, centered_y + 4, snake_block_size, snake_block_size)
        shadow_surface = pygame.Surface((snake_block_size, snake_block_size), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, SHADOW_COLOR, shadow_surface.get_rect(), border_radius=8)
        screen.blit(shadow_surface, shadow_rect.topleft)

        # Draw snake segment with slightly larger size for better connection
        segment_size = snake_block_size
        # Make segments slightly larger to appear more connected
        if i > 0:  # Body segments
            segment_size = snake_block_size + 2  # Slightly larger for better connection
            centered_x = x + offset_x - 1  # Adjust position to center
            centered_y = y + offset_y - 1  # Adjust position to center

        pygame.draw.rect(screen, snake_color, (centered_x, centered_y, segment_size, segment_size),
                         border_radius=8)

        # Add detail to make segments look connected (exactly like FrontPage.py)
        if i > 0:  # Not the head
            # Draw a slightly darker inner rectangle for segment detail
            inner_rect = pygame.Rect(centered_x + 4, centered_y + 4, segment_size - 8, segment_size - 8)
            darker_color = (max(snake_color[0] - 20, 0), max(snake_color[1] - 20, 0), max(snake_color[2] - 20, 0))
            pygame.draw.rect(screen, darker_color, inner_rect, border_radius=5)

    # Draw snake head with more detail (matching FrontPage.py exactly)
    head_x, head_y = snake_segments[0]

    # Apply offset to center snake head in grid tiles
    centered_head_x = head_x + offset_x
    centered_head_y = head_y + offset_y

    # Draw head (matching FrontPage.py exactly)
    # Remove the red color change for collision - always use the normal color
    darker_color = (max(snake_color[0] - 20, 0), max(snake_color[1] - 20, 0), max(snake_color[2] - 20, 0))
    pygame.draw.rect(screen, darker_color, (centered_head_x, centered_head_y, snake_block_size, snake_block_size),
                     border_radius=10)

    # Draw eyes based on direction (matching FrontPage.py but with directional positioning)
    eye_size = 8
    if direction == "RIGHT":
        left_eye_pos = (centered_head_x + snake_block_size - 15, centered_head_y + 10)
        right_eye_pos = (centered_head_x + snake_block_size - 15, centered_head_y + snake_block_size - 10)
    elif direction == "LEFT":
        left_eye_pos = (centered_head_x + 15, centered_head_y + 10)
        right_eye_pos = (centered_head_x + 15, centered_head_y + snake_block_size - 10)
    elif direction == "UP":
        left_eye_pos = (centered_head_x + 10, centered_head_y + 15)
        right_eye_pos = (centered_head_x + snake_block_size - 10, centered_head_y + 15)
    else:  # DOWN
        left_eye_pos = (centered_head_x + 10, centered_head_y + snake_block_size - 15)
        right_eye_pos = (centered_head_x + snake_block_size - 10, centered_head_y + snake_block_size - 15)

    # Draw normal eyes (like FrontPage.py)
    pygame.draw.circle(screen, WHITE, left_eye_pos, eye_size)
    pygame.draw.circle(screen, WHITE, right_eye_pos, eye_size)

    # Draw pupils
    pupil_size = 4
    pygame.draw.circle(screen, BLACK, left_eye_pos, pupil_size)
    pygame.draw.circle(screen, BLACK, right_eye_pos, pupil_size)

    # Only draw tongue if not colliding
    if not is_colliding:
        tongue_length = 12
        if direction == "RIGHT":
            tongue_start = (centered_head_x + snake_block_size, centered_head_y + snake_block_size // 2)
            tongue_end = (centered_head_x + snake_block_size + tongue_length, centered_head_y + snake_block_size // 2)
            fork1_end = (centered_head_x + snake_block_size + tongue_length + 5,
                         centered_head_y + snake_block_size // 2 - 4)
            fork2_end = (centered_head_x + snake_block_size + tongue_length + 5,
                         centered_head_y + snake_block_size // 2 + 4)
        elif direction == "LEFT":
            tongue_start = (centered_head_x, centered_head_y + snake_block_size // 2)
            tongue_end = (centered_head_x - tongue_length, centered_head_y + snake_block_size // 2)
            fork1_end = (centered_head_x - tongue_length - 5, centered_head_y + snake_block_size // 2 - 4)
            fork2_end = (centered_head_x - tongue_length - 5, centered_head_y + snake_block_size // 2 + 4)
        elif direction == "UP":
            tongue_start = (centered_head_x + snake_block_size // 2, centered_head_y)
            tongue_end = (centered_head_x + snake_block_size // 2, centered_head_y - tongue_length)
            fork1_end = (centered_head_x + snake_block_size // 2 - 4, centered_head_y - tongue_length - 5)
            fork2_end = (centered_head_x + snake_block_size // 2 + 4, centered_head_y - tongue_length - 5)
        else:  # DOWN
            tongue_start = (centered_head_x + snake_block_size // 2, centered_head_y + snake_block_size)
            tongue_end = (centered_head_x + snake_block_size // 2, centered_head_y + snake_block_size + tongue_length)
            fork1_end = (centered_head_x + snake_block_size // 2 - 4,
                         centered_head_y + snake_block_size + tongue_length + 5)
            fork2_end = (centered_head_x + snake_block_size // 2 + 4,
                         centered_head_y + snake_block_size + tongue_length + 5)

        pygame.draw.line(screen, (200, 60, 60), tongue_start, tongue_end, 3)
        # Tongue fork
        pygame.draw.line(screen, (200, 60, 60), tongue_end, fork1_end, 2)
        pygame.draw.line(screen, (200, 60, 60), tongue_end, fork2_end, 2)


def draw_food(x, y, food_type):
    if food_type in food_images:
        # Position the food perfectly within the grid cell (matching FrontPage.py)
        image_rect = food_images[food_type].get_rect()
        image_rect.x = x + (TILE_SIZE - food_size) // 2  # Center horizontally in the tile
        image_rect.y = y + (TILE_SIZE - food_size) // 2  # Center vertically in the tile
        screen.blit(food_images[food_type], image_rect)
    else:
        # Fallback to a drawn food if image not found
        # Center the food in the grid cell
        center_x = x + TILE_SIZE // 2
        center_y = y + TILE_SIZE // 2
        pygame.draw.circle(screen, TERRACOTTA, (center_x, center_y), food_size // 2)
        pygame.draw.rect(screen, STEM_COLOR, (center_x - 3, center_y - 30, 6, 12), border_radius=3)


def draw_score_panel(score, food_type):
    # New score panel design
    panel_width = 150
    panel_height = 50
    panel_x = WIDTH - panel_width - 20
    panel_y = 15

    # Draw panel background with rounded corners
    pygame.draw.rect(screen, DARK_GREEN, (panel_x, panel_y, panel_width, panel_height), border_radius=10)
    pygame.draw.rect(screen, CREAM, (panel_x, panel_y, panel_width, panel_height), 3, border_radius=10)

    # Draw fruit icon with shadow effect
    if food_type in food_images:
        fruit_icon = pygame.transform.scale(food_images[food_type], (30, 30))
        # Draw shadow
        shadow_surface = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, SHADOW_COLOR, shadow_surface.get_rect(), border_radius=8)
        screen.blit(shadow_surface, (panel_x + 15, panel_y + 15))
        # Draw fruit
        screen.blit(fruit_icon, (panel_x + 10, panel_y + 10))
    else:
        # Fallback if fruit image not available
        pygame.draw.circle(screen, TERRACOTTA, (panel_x + 25, panel_y + 25), 15)

    # Draw "X" and score
    x_text = score_font.render("×", True, CREAM)
    score_text = score_font.render(f"{score}", True, CREAM)

    screen.blit(x_text, (panel_x + 50, panel_y + 12))
    screen.blit(score_text, (panel_x + 70, panel_y + 12))


def draw_difficulty_panel(difficulty):
    # New difficulty panel design mirroring the score panel
    panel_width = 150
    panel_height = 50
    panel_x = 20
    panel_y = 15

    # Draw panel background with rounded corners
    pygame.draw.rect(screen, DARK_GREEN, (panel_x, panel_y, panel_width, panel_height), border_radius=10)
    pygame.draw.rect(screen, CREAM, (panel_x, panel_y, panel_width, panel_height), 3, border_radius=10)

    # Draw only the difficulty level, centered
    difficulty_text = score_font.render(f"{difficulty}", True, CREAM)
    difficulty_rect = difficulty_text.get_rect(center=(panel_x + panel_width // 2, panel_y + panel_height // 2))

    screen.blit(difficulty_text, difficulty_rect)


def show_countdown():
    """Display a 3-2-1 countdown before the game starts"""
    for i in range(3, 0, -1):
        draw_grid_background()

        # Play countdown sound only once per number
        if i == 3 and countdown_sound:
            countdown_sound.play()

        # Draw countdown text with ellipsis - make it more visible
        count_text = countdown_font.render(f"{i}...", True, CREAM)
        count_rect = count_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))

        # Add a shadow effect with dark green
        shadow_text = countdown_font.render(f"{i}...", True, DARK_GREEN)
        shadow_rect = shadow_text.get_rect(center=(WIDTH // 2 + 4, HEIGHT // 2 + 4))

        screen.blit(shadow_text, shadow_rect)
        screen.blit(count_text, count_rect)

        pygame.display.update()
        time.sleep(1)  # Wait 1 second between numbers


def draw_exit_button():
    # Draw an exit button for the pause screen
    button_width = 200
    button_height = 50
    button_x = WIDTH // 2 - button_width // 2
    button_y = HEIGHT // 2 + 80

    # Draw button with earthy colors
    pygame.draw.rect(screen, DARK_GREEN, (button_x, button_y, button_width, button_height), border_radius=10)
    pygame.draw.rect(screen, CREAM, (button_x, button_y, button_width, button_height), 3, border_radius=10)

    # Draw button text
    exit_text = pause_font_small.render("EXIT TO MENU", True, CREAM)
    text_rect = exit_text.get_rect(center=(button_x + button_width // 2, button_y + button_height // 2))
    screen.blit(exit_text, text_rect)

    return pygame.Rect(button_x, button_y, button_width, button_height)


def game_loop(difficulty):
    create_table()

    # Load settings
    settings = load_settings()
    snake_color = settings.get("snake_color", SAGE_GREEN)
    food_type = settings.get("food_type", "apple")

    if difficulty == "EASY":
        game_speed = 5
    elif difficulty == "MEDIUM":
        game_speed = 10
    else:  # HARD
        game_speed = 15

    # Show countdown before game starts
    show_countdown()

    snake_x = WIDTH // 2
    snake_y = HEIGHT // 2
    snake_segments = [[snake_x, snake_y]]
    snake_direction = "RIGHT"
    next_direction = "RIGHT"  # Store the next direction to prevent 180-degree turns
    paused = False
    collision_animation = False
    collision_frames = 0

    # Score area height
    score_area_height = 50

    # New function to generate food that doesn't overlap with the snake
    def generate_food():
        while True:
            food_x = round(random.randrange(0, WIDTH - TILE_SIZE) / TILE_SIZE) * TILE_SIZE
            start_y = TILE_SIZE * 3  # start from row 3
            food_y = round(random.randrange(start_y, HEIGHT - TILE_SIZE) / TILE_SIZE) * TILE_SIZE
            if [food_x, food_y] not in snake_segments:
                return food_x, food_y

    # Initial food generation
    food_x, food_y = generate_food()

    score = 0

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:  # Toggle pause with spacebar
                    if click_sound:
                        click_sound.play()
                    paused = not paused
                elif not paused and not collision_animation:
                    if event.key == pygame.K_UP and snake_direction != "DOWN":
                        next_direction = "UP"
                    elif event.key == pygame.K_DOWN and snake_direction != "UP":
                        next_direction = "DOWN"
                    elif event.key == pygame.K_LEFT and snake_direction != "RIGHT":
                        next_direction = "LEFT"
                    elif event.key == pygame.K_RIGHT and snake_direction != "LEFT":
                        next_direction = "RIGHT"
            elif event.type == pygame.MOUSEBUTTONDOWN:
                # Check if exit button was clicked during pause
                if paused:
                    exit_button_rect = draw_exit_button()
                    if exit_button_rect.collidepoint(event.pos):
                        if click_sound:
                            click_sound.play()
                        save_score(score)
                        # Exit to front page instead of menu
                        from FrontPage import show_start_screen
                        show_start_screen()
                        return

        if paused:
            # Display pause message
            draw_grid_background()
            draw_food(food_x, food_y, food_type)
            draw_snake(snake_segments, snake_color, snake_direction, False)

            # Draw score border
            pygame.draw.line(screen, SCORE_BORDER_COLOR, (0, score_area_height), (WIDTH, score_area_height), 3)

            # Pause text
            pause_text = pause_font_large.render("PAUSED", True, CREAM)
            pause_rect = pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
            screen.blit(pause_text, pause_rect)

            continue_text = pause_font_small.render("Press SPACE to continue", True, CREAM)
            continue_rect = continue_text.get_rect(center=(WIDTH // 2 + 10, HEIGHT // 2 + 30))
            screen.blit(continue_text, continue_rect)

            # Draw exit button
            exit_button_rect = draw_exit_button()

            # Draw score panel and difficulty panel
            draw_score_panel(score, food_type)
            draw_difficulty_panel(difficulty)

            pygame.display.update()
            clock.tick(10)  # Lower tick rate when paused
            continue

        if collision_animation:
            # Draw the snake with collision animation (no X eyes)
            draw_grid_background()
            draw_food(food_x, food_y, food_type)
            draw_snake(snake_segments, snake_color, snake_direction, False)  # No X eyes
            draw_score_panel(score, food_type)
            draw_difficulty_panel(difficulty)

            collision_frames -= 1
            if collision_frames <= 0:
                running = False

            pygame.display.update()
            clock.tick(10)
            continue

        # Update direction at the beginning of the frame
        snake_direction = next_direction

        if snake_direction == "UP":
            snake_y -= TILE_SIZE
        elif snake_direction == "DOWN":
            snake_y += TILE_SIZE
        elif snake_direction == "LEFT":
            snake_x -= TILE_SIZE
        elif snake_direction == "RIGHT":
            snake_x += TILE_SIZE

        # Wrap around the screen edges
        if snake_x < 0:
            snake_x = WIDTH - TILE_SIZE
        elif snake_x >= WIDTH:
            snake_x = 0
        if snake_y < score_area_height:
            snake_y = HEIGHT - TILE_SIZE
        elif snake_y >= HEIGHT:
            snake_y = score_area_height

        snake_head = [snake_x, snake_y]
        snake_segments.insert(0, snake_head)

        if snake_x == food_x and snake_y == food_y:
            score += 1
            if chomp_sound:
                chomp_sound.play()
            # Generate new food position that doesn't overlap with snake
            food_x, food_y = generate_food()
        else:
            snake_segments.pop()

        # Only die by self-collision, not wall collision
        if snake_head in snake_segments[1:]:
            # Start collision animation instead of immediately ending game
            collision_animation = True
            collision_frames = 3  # Number of frames for animation, changed from 15 to 8

        draw_grid_background()
        draw_food(food_x, food_y, food_type)
        draw_snake(snake_segments, snake_color, snake_direction, False)

        # Draw score border
        pygame.draw.line(screen, SCORE_BORDER_COLOR, (0, score_area_height), (WIDTH, score_area_height), 3)

        # Draw score panel and difficulty panel
        draw_score_panel(score, food_type)
        draw_difficulty_panel(difficulty)

        pygame.display.update()
        clock.tick(game_speed)

    save_score(score)
    show_game_over_screen(score, difficulty)