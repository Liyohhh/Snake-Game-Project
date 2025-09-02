import pygame
import sys
from Snake import game_loop
from Settingpage import settings_loop, load_settings
import os

# Initialize Pygame
pygame.init()
pygame.mixer.init()  # Initialize mixer for audio

# Window setup
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - Choose Difficulty")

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

# Load fonts
try:
    button_font = pygame.font.Font(os.path.join("fonts", "04B_30__.ttf"), 26)
    title_font = pygame.font.Font(os.path.join("fonts", "04B_30__.ttf"), 36)
    instruction_font = pygame.font.Font(os.path.join("fonts", "Tommy Font.otf"), 18)
except:
    print("Fonts not found. Using fallback fonts.")
    button_font = pygame.font.SysFont("courier", 26, bold=True)
    title_font = pygame.font.SysFont("courier", 36, bold=True)
    instruction_font = pygame.font.SysFont("arial", 18)

# Load images
try:
    logo = pygame.image.load(os.path.join("images", "Main Logo.png"))
    logo = pygame.transform.scale(logo, (350, 140))
except pygame.error as e:
    print(f"Error loading Main Logo.png: {e}. Skipping logo.")
    logo = None

# Load difficulty icons - increased size
difficulty_icons = {}
try:
    difficulty_icons["easy"] = pygame.image.load(os.path.join("images", "easy icon.png"))
    difficulty_icons["easy"] = pygame.transform.scale(difficulty_icons["easy"], (90, 90))
except:
    print("Error loading easy icon.png")
    difficulty_icons["easy"] = None

try:
    difficulty_icons["medium"] = pygame.image.load(os.path.join("images", "medium icon.png"))
    difficulty_icons["medium"] = pygame.transform.scale(difficulty_icons["medium"], (90, 90))
except:
    print("Error loading medium icon.png")
    difficulty_icons["medium"] = None

try:
    difficulty_icons["hard"] = pygame.image.load(os.path.join("images", "hard icon.png"))
    difficulty_icons["hard"] = pygame.transform.scale(difficulty_icons["hard"], (90, 90))
except:
    print("Error loading hard icon.png")
    difficulty_icons["hard"] = None

try:
    back_icon = pygame.image.load(os.path.join("images", "back.png"))
    back_icon = pygame.transform.scale(back_icon, (40, 40))
    # Position the back button inside the border
    back_button = back_icon.get_rect(topleft=(45, 45))
except pygame.error as e:
    print(f"Error loading back icon: {e}. Back button will not be drawn.")
    back_button = None

# Load sounds
sound_available = False
try:
    # Background music
    pygame.mixer.music.load(os.path.join("sounds", "Background Music.mp3"))
    pygame.mixer.music.set_volume(0.5)

    # Button click sound
    button_click_sound = pygame.mixer.Sound(os.path.join("sounds", "Clicking Sfx.mp3"))
    button_click_sound.set_volume(0.7)

    sound_available = True
    print("Sounds loaded successfully")
except:
    print("Error loading sounds")
    sound_available = False


def draw_grid_background():
    """Draw the earthy grid background like FrontPage"""
    TILE_SIZE = 50
    for row in range(HEIGHT // TILE_SIZE + 1):
        for col in range(WIDTH // TILE_SIZE + 1):
            color = DARK_BROWN if (row + col) % 2 == 0 else LIGHT_BROWN
            pygame.draw.rect(screen, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))

    # Add shadow overlay like FrontPage
    shadow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shadow.fill(OVERLAY_SHADOW)
    screen.blit(shadow, (0, 0))


def draw_screen():
    draw_grid_background()

    # Draw border like FrontPage
    border_margin = 25
    border_rect = pygame.Rect(border_margin, border_margin,
                              WIDTH - 2 * border_margin, HEIGHT - 2 * border_margin)
    pygame.draw.rect(screen, CREAM, border_rect, border_radius=25)
    pygame.draw.rect(screen, DARK_BROWN, border_rect, 3, border_radius=25)

    # Draw logo at the top
    if logo:
        screen.blit(logo, (WIDTH // 2 - logo.get_width() // 2, 50))

    # Draw instructions below logo
    instruction_text1 = "Press the UP/DOWN/LEFT/RIGHT arrow to change direction."
    instruction_text2 = "Press SPACEBAR to pause the game."

    text_width1 = instruction_font.size(instruction_text1)[0]
    instruction_surface1 = instruction_font.render(instruction_text1, True, DARK_BROWN)
    screen.blit(instruction_surface1, (WIDTH // 2 - text_width1 // 2, 200))

    text_width2 = instruction_font.size(instruction_text2)[0]
    instruction_surface2 = instruction_font.render(instruction_text2, True, DARK_BROWN)
    screen.blit(instruction_surface2, (WIDTH // 2 - text_width2 // 2, 225))

    # Draw "CHOOSE DIFFICULTY" text
    title_text = "CHOOSE DIFFICULTY"
    title_width = title_font.size(title_text)[0]
    title_surface = title_font.render(title_text, True, DARK_GREEN)
    screen.blit(title_surface, (WIDTH // 2 - title_width // 2, 260))

    # Draw back button with a design that matches FrontPage
    if back_button:
        # Create a circular background for the back button
        back_circle_center = (back_button.centerx, back_button.centery)
        back_circle_radius = 28

        # Draw a subtle shadow behind the circle
        shadow_surface = pygame.Surface((back_circle_radius * 2 + 6, back_circle_radius * 2 + 6), pygame.SRCALPHA)
        pygame.draw.circle(shadow_surface, (0, 0, 0, 40), (back_circle_radius + 3, back_circle_radius + 3),
                           back_circle_radius + 3)
        screen.blit(shadow_surface,
                    (back_circle_center[0] - back_circle_radius - 3, back_circle_center[1] - back_circle_radius - 3))

        # Draw the circular background with earthy colors
        pygame.draw.circle(screen, CREAM, back_circle_center, back_circle_radius)
        pygame.draw.circle(screen, DARK_BROWN, back_circle_center, back_circle_radius, 2)

        # Draw the back icon
        screen.blit(back_icon, back_button)

    # Draw difficulty boxes with matching earthy colors
    box_width, box_height = 180, 180
    spacing = 25
    total_width = 3 * box_width + 2 * spacing
    start_x = (WIDTH - total_width) // 2

    difficulties = [
        {"label": "EASY", "icon": "easy", "pos": (start_x, 320), "color": SAGE_GREEN},
        {"label": "MEDIUM", "icon": "medium", "pos": (start_x + box_width + spacing, 320), "color": TERRACOTTA},
        {"label": "HARD", "icon": "hard", "pos": (start_x + 2 * (box_width + spacing), 320), "color": DARK_GREEN}
    ]

    for diff in difficulties:
        x, y = diff["pos"]

        # Draw button background with shadow effect (like Snake.py)
        shadow_rect = pygame.Rect(x + 4, y + 4, box_width, box_height)
        shadow_surface = pygame.Surface((box_width, box_height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, SHADOW_COLOR, shadow_surface.get_rect(), border_radius=20)
        screen.blit(shadow_surface, shadow_rect.topleft)

        # Draw button background with different colors for each difficulty
        pygame.draw.rect(screen, diff["color"], (x, y, box_width, box_height), border_radius=20)
        pygame.draw.rect(screen, DARK_BROWN, (x, y, box_width, box_height), 3, border_radius=20)

        # Draw icon if available (centered in the box)
        if diff["icon"] in difficulty_icons and difficulty_icons[diff["icon"]]:
            icon = difficulty_icons[diff["icon"]]
            screen.blit(icon, (x + box_width // 2 - icon.get_width() // 2, y + 20))
        else:
            # Fallback text if icon not available
            emoji = button_font.render("❓", True, DARK_BROWN)
            screen.blit(emoji, (x + box_width // 2 - emoji.get_width() // 2, y + 30))

        # Draw label with larger font
        label = button_font.render(diff["label"], True, CREAM)
        screen.blit(label, (x + box_width // 2 - label.get_width() // 2, y + 120))


def show_difficulty_menu():
    running = True  # Add this line to define the running variable

    # Load settings
    settings = load_settings()

    # Start background music only if it's not already playing and music is enabled
    if sound_available and not pygame.mixer.music.get_busy() and settings.get("music_on", True):
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(settings.get("volume", 0.5))

    while running:
        draw_screen()
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()

                # Define difficulty boxes
                box_width, box_height = 180, 180
                spacing = 25
                total_width = 3 * box_width + 2 * spacing
                start_x = (WIDTH - total_width) // 2

                difficulties = [
                    {"label": "EASY", "pos": (start_x, 320)},
                    {"label": "MEDIUM", "pos": (start_x + box_width + spacing, 320)},
                    {"label": "HARD", "pos": (start_x + 2 * (box_width + spacing), 320)}
                ]

                # Check difficulty buttons
                for diff in difficulties:
                    x, y = diff["pos"]
                    button_rect = pygame.Rect(x, y, box_width, box_height)

                    if button_rect.collidepoint(mouse_pos):
                        # Play sound if available
                        if sound_available:
                            button_click_sound.play()
                            pygame.time.delay(200)

                        difficulty = diff['label']
                        game_loop(difficulty)
                        break

                # Check back button - return to front page
                if back_button:
                    # Create a circular hitbox for the back button
                    back_circle_center = (back_button.centerx, back_button.centery)
                    back_circle_radius = 28

                    # Calculate distance from mouse to circle center
                    distance = ((mouse_pos[0] - back_circle_center[0]) ** 2 +
                                (mouse_pos[1] - back_circle_center[1]) ** 2) ** 0.5

                    if distance <= back_circle_radius:
                        # Play sound if available
                        if sound_available:
                            button_click_sound.play()
                            pygame.time.delay(200)

                        return  # Return to front page

        pygame.time.Clock().tick(60)