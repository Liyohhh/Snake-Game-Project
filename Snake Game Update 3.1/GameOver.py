import pygame
import sys
import sqlite3
import datetime
import os

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game Over")

# === USE THE SAME EARTHY COLOR PALETTE AS FrontPage.py ===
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
DARK_RED = (180, 30, 30)  # Darker red for Game Over text
TILE_SIZE = 50

# Load fonts with proper error handling
try:
    game_over_font = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 60)
except:
    try:
        game_over_font = pygame.font.Font("fonts/04B_30__.TTF", 60)
    except:
        game_over_font = pygame.font.SysFont("Arial", 60, bold=True)

try:
    score_font = pygame.font.Font(os.path.join("fonts", "Tommy Font.otf"), 42)
    score_bold_font = pygame.font.Font(os.path.join("fonts", "Tommy Font.otf"), 48)  # Slightly larger for scores
except:
    try:
        score_font = pygame.font.Font("fonts/Tommy Font.otf", 42)
        score_bold_font = pygame.font.Font("fonts/Tommy Font.otf", 48)
    except:
        score_font = pygame.font.SysFont("Arial", 32)
        score_bold_font = pygame.font.SysFont("Arial", 36, bold=True)

try:
    button_font = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 28)  # Increased font size
except:
    try:
        button_font = pygame.font.Font("fonts/04B_30__.TTF", 28)
    except:
        button_font = pygame.font.SysFont("Arial", 28, bold=True)


def draw_grid_background():
    for row in range(HEIGHT // TILE_SIZE + 1):
        for col in range(WIDTH // TILE_SIZE + 1):
            color = DARK_BROWN if (row + col) % 2 == 0 else LIGHT_BROWN
            pygame.draw.rect(screen, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    shadow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shadow.fill(OVERLAY_SHADOW)
    screen.blit(shadow, (0, 0))


def get_database_name(difficulty):
    return f"{difficulty}_scores.db"


def get_best_score(difficulty):
    db_name = get_database_name(difficulty)
    conn = sqlite3.connect(db_name)
    c = conn.cursor()
    best_score_ever = 0
    # SQL query to get the best score from the difficulty-specific table
    c.execute("SELECT score FROM scores ORDER BY score DESC LIMIT 1")
    result = c.fetchone()
    if result:
        best_score_ever = result[0]
    conn.close()
    return best_score_ever


def save_score(score, difficulty):
    db_name = get_database_name(difficulty)
    conn = sqlite3.connect(db_name)
    c = conn.cursor()
    # Create table without a difficulty column
    c.execute('''
              CREATE TABLE IF NOT EXISTS scores
              (
                  id
                  INTEGER
                  PRIMARY
                  KEY
                  AUTOINCREMENT,
                  score
                  INTEGER,
                  timestamp
                  DATETIME
              )
              ''')
    c.execute("INSERT INTO scores (score, timestamp) VALUES (?, ?)",
              (score, datetime.datetime.now()))
    conn.commit()
    conn.close()


def draw_content_border():
    # Draw a smaller, more compact border for the content area
    border_margin = 70
    border_rect = pygame.Rect(border_margin, border_margin,
                              WIDTH - 2 * border_margin, HEIGHT - 2 * border_margin)

    # Create a semi-transparent surface with light cream color
    border_surface = pygame.Surface((border_rect.width, border_rect.height), pygame.SRCALPHA)
    pygame.draw.rect(border_surface, (*CREAM[:3], 220), border_surface.get_rect(), border_radius=15)
    pygame.draw.rect(border_surface, (*DARK_BROWN[:3], 220), border_surface.get_rect(), 2, border_radius=15)

    screen.blit(border_surface, border_rect.topleft)

    return border_rect


def show_game_over_screen(final_score, difficulty):
    from FrontPage import show_start_screen, reset_snake_animation

    # Save the final score with its difficulty
    save_score(final_score, difficulty)

    # Retrieve the best score for the current difficulty
    best_score_ever = get_best_score(difficulty)

    # Button - positioned closer to scores with bigger border
    play_again_rect = pygame.Rect(WIDTH // 2 - 130, 400, 260, 65)

    running = True
    while running:
        draw_grid_background()
        content_border = draw_content_border()

        # Draw game over text with dark red color
        game_over_text = game_over_font.render("GAME OVER", True, DARK_RED)
        shadow_text = game_over_font.render("GAME OVER", True, DARK_BROWN)
        text_rect = game_over_text.get_rect(center=(WIDTH // 2, 130))
        screen.blit(shadow_text, (text_rect.x + 3, text_rect.y + 3))
        screen.blit(game_over_text, text_rect)

        # Draw difficulty level below "Game Over"
        difficulty_text = game_over_font.render(difficulty.upper(), True, DARK_BROWN)
        difficulty_rect = difficulty_text.get_rect(center=(WIDTH // 2, 225))
        screen.blit(difficulty_text, difficulty_rect)

        # Draw scores with centered result numbers
        # Draw final score - centered
        score_text = score_font.render(f"YOUR SCORE: {final_score}", True, DARK_BROWN)
        screen.blit(score_text, score_text.get_rect(center=(WIDTH // 2, 300)))  # Adjusted Y-coordinate

        # Draw best score - centered
        best_score_text = score_font.render(f"HIGH SCORE: {best_score_ever}", True, DARK_BROWN)
        screen.blit(best_score_text, best_score_text.get_rect(center=(WIDTH // 2, 370)))  # Adjusted Y-coordinate

        # Draw separator line
        # Adjusted Y-coordinate to place the line exactly in the middle of the two score displays.
        pygame.draw.line(screen, DARK_BROWN, (WIDTH // 2 - 120, 335), (WIDTH // 2 + 120, 335),
                         2)  # Adjusted Y-coordinate

        # Draw Play Again button with bigger border to fit text nicely
        play_again_rect.y = 400 + 20
        shadow_rect = pygame.Rect(play_again_rect.x + 4, play_again_rect.y + 4,
                                  play_again_rect.width, play_again_rect.height)
        shadow_surface = pygame.Surface((play_again_rect.width, play_again_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, SHADOW_COLOR, shadow_surface.get_rect(), border_radius=15)
        screen.blit(shadow_surface, shadow_rect.topleft)

        pygame.draw.rect(screen, DARK_GREEN, play_again_rect, border_radius=15)
        pygame.draw.rect(screen, DARK_BROWN, play_again_rect, 4, border_radius=15)  # Thicker border
        play_again_text = button_font.render("PLAY AGAIN", True, CREAM)
        screen.blit(play_again_text, play_again_text.get_rect(center=play_again_rect.center))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if play_again_rect.collidepoint(event.pos):
                    # Reset the front page animation and return to front page
                    reset_snake_animation()
                    show_start_screen()
                    return "play_again"

        pygame.display.flip()