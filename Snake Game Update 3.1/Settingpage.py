import pygame
import sys
import json
import os
import pygame.mixer

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game - Settings")

# === EARTHY COLOR PALETTE ===
DARK_BROWN = (61, 43, 31)  # Rich dark brown
LIGHT_BROWN = (158, 121, 86)  # Warm light brown
SAGE_GREEN = (118, 150, 86)  # Muted green for elements
TERRACOTTA = (194, 92, 62)  # Warm red for accents
CREAM = (242, 230, 207)  # Cream for background/accents
DARK_GREEN = (53, 79, 47)  # Dark green for buttons
STEM_COLOR = (77, 45, 24)  # Dark brown for stems
LEAF_COLOR = (107, 191, 89)  # Bright green for leaves
MELLOW_BLUE = (92, 132, 164)  # Muted blue for snake color option
TILE_SIZE = 50

# Load fonts
try:
    title_font = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 36)
    button_font = pygame.font.Font(os.path.join("fonts", "04B_30__.TTF"), 20)  # Smaller font for music toggle
    text_font = pygame.font.Font(os.path.join("fonts", "Tommy Font.otf"), 20)
except:
    try:
        title_font = pygame.font.Font("fonts/04B_30__.TTF", 36)
        button_font = pygame.font.Font("fonts/04B_30__.TTF", 20)  # Smaller font for music toggle
        text_font = pygame.font.Font("fonts/Tommy Font.otf", 20)
    except:
        title_font = pygame.font.SysFont("Arial", 36, bold=True)
        button_font = pygame.font.SysFont("Arial", 20, bold=True)  # Smaller font for music toggle
        text_font = pygame.font.SysFont("Arial", 20)

SETTINGS_FILE = 'settings.json'

# Add these variables after the font loading section
sound_available = False
button_click_sound = None

# Add this function to load sounds
def load_sounds():
    global sound_available, button_click_sound
    try:
        button_sound_path = os.path.join("sounds", "Clicking Sfx.mp3")
        if os.path.exists(button_sound_path):
            button_click_sound = pygame.mixer.Sound(button_sound_path)
            button_click_sound.set_volume(0.7)
            sound_available = True
            print("Button click sound loaded successfully")
        else:
            print(f"ERROR: Button sound file not found at {button_sound_path}")
    except Exception as e:
        print(f"Error loading sounds: {e}")

load_sounds()

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, 'r') as f:
            try:
                data = json.load(f)
                if "snake_color" in data and isinstance(data["snake_color"], list):
                    data["snake_color"] = tuple(data["snake_color"])
                return data
            except json.JSONDecodeError:
                print("Error decoding settings.json. Using default settings.")
                return {
                    "volume": 0.5,
                    "music_on": True,
                    "food_type": "apple",
                    "snake_color": (118, 150, 86)  # SAGE_GREEN as default
                }
    else:
        return {
            "volume": 0.5,
            "music_on": True,
            "food_type": "apple",
            "snake_color": (118, 150, 86)  # SAGE_GREEN as default
        }


def save_settings(settings):
    settings_to_save = settings.copy()
    if isinstance(settings_to_save["snake_color"], tuple):
        settings_to_save["snake_color"] = list(settings_to_save["snake_color"])
    with open(SETTINGS_FILE, 'w') as f:
        json.dump(settings_to_save, f, indent=4)


def draw_grid_background():
    for row in range(HEIGHT // TILE_SIZE + 1):
        for col in range(WIDTH // TILE_SIZE + 1):
            color = DARK_BROWN if (row + col) % 2 == 0 else LIGHT_BROWN
            pygame.draw.rect(screen, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))


def draw_button(surface, rect, color, text, text_color=CREAM, radius=10):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    pygame.draw.rect(surface, DARK_BROWN, rect, 2, border_radius=radius)
    text_surface = button_font.render(text, True, text_color)
    surface.blit(text_surface, (
        rect.x + (rect.width - text_surface.get_width()) // 2,
        rect.y + (rect.height - text_surface.get_height()) // 2
    ))


def draw_3d_circle(surface, color, pos, radius=20):
    pygame.draw.circle(surface, color, pos, radius)
    pygame.draw.circle(surface, DARK_BROWN, pos, radius, 2)
    highlight = (min(color[0] + 80, 255), min(color[1] + 80, 255), min(color[2] + 80, 255))
    pygame.draw.circle(surface, highlight, (pos[0] - 5, pos[1] - 5), radius // 3)


def settings_loop():
    running = True
    settings = load_settings()

    # Update back button position
    back_button_rect = pygame.Rect(WIDTH // 2 - 50, 500, 100, 40)

    # Load food images
    try:
        apple_img = pygame.image.load(os.path.join("images", "apple.png"))
        apple_img = pygame.transform.scale(apple_img, (50, 50))
        mango_img = pygame.image.load(os.path.join("images", "mango.png"))
        mango_img = pygame.transform.scale(mango_img, (50, 50))
        watermelon_img = pygame.image.load(os.path.join("images", "watermelon.png"))
        watermelon_img = pygame.transform.scale(watermelon_img, (50, 50))
    except pygame.error as e:
        print(f"Error loading food images: {e}. Skipping food drawing.")
        apple_img, mango_img, watermelon_img = None, None, None

    # Position food options with proper spacing
    food_options = []
    if apple_img: food_options.append({"name": "apple", "image": apple_img, "pos": (WIDTH // 2 - 100, 300)})  # Moved down to 300
    if mango_img: food_options.append({"name": "mango", "image": mango_img, "pos": (WIDTH // 2, 300)})  # Moved down to 300
    if watermelon_img: food_options.append(
        {"name": "watermelon", "image": watermelon_img, "pos": (WIDTH // 2 + 100, 300)})  # Moved down to 300

    # Position snake colors with proper spacing
    snake_colors = [
        {"color": SAGE_GREEN, "pos": (WIDTH // 2 - 100, 420)},  # Moved down to 420
        {"color": TERRACOTTA, "pos": (WIDTH // 2, 420)},  # Moved down to 420
        {"color": MELLOW_BLUE, "pos": (WIDTH // 2 + 100, 420)}  # Moved down to 420
    ]

    # Position UI elements
    slider_rect = pygame.Rect(WIDTH // 2 - 150, 120, 300, 10)
    slider_knob_x = WIDTH // 2 - 150 + settings["volume"] * 300
    slider_knob_radius = 10
    dragging_slider = False

    music_button_rect = pygame.Rect(WIDTH // 2 - 100, 170, 200, 40)

    clock = pygame.time.Clock()

    while running:
        draw_grid_background()

        # Create content area
        content_rect = pygame.Rect(50, 50, WIDTH - 100, HEIGHT - 100)
        pygame.draw.rect(screen, CREAM, content_rect, border_radius=15)
        pygame.draw.rect(screen, DARK_BROWN, content_rect, 3, border_radius=15)

        # Draw "SETTINGS" title at the top center
        title_surface = title_font.render("SETTINGS", True, DARK_BROWN)
        screen.blit(title_surface, (WIDTH // 2 - title_surface.get_width() // 2, 70))

        # Draw slider
        pygame.draw.rect(screen, LIGHT_BROWN, slider_rect, border_radius=5)
        pygame.draw.rect(screen, DARK_BROWN, slider_rect, 2, border_radius=5)
        pygame.draw.circle(screen, DARK_GREEN, (int(slider_knob_x), slider_rect.centery), slider_knob_radius)

        # Draw volume percentage below slider
        vol_label = text_font.render(f"Volume: {int(settings['volume'] * 100)}%", True, DARK_BROWN)
        screen.blit(vol_label, (WIDTH // 2 - vol_label.get_width() // 2, 140))

        # Draw music toggle button with smaller font
        draw_button(screen, music_button_rect,
                    DARK_GREEN if settings["music_on"] else TERRACOTTA,
                    f"MUSIC: {'ON' if settings['music_on'] else 'OFF'}")

        # Draw food type selection with proper spacing between text and options
        food_label = text_font.render("Food Type:", True, DARK_BROWN)
        screen.blit(food_label, (WIDTH // 2 - food_label.get_width() // 2, 230))  # Moved up to 250

        for food in food_options:
            screen.blit(food["image"], (food["pos"][0] - 25, food["pos"][1] - 25))
            if settings["food_type"] == food["name"]:
                pygame.draw.circle(screen, DARK_BROWN, food["pos"], 30, 3)

        # Draw snake color selection with proper spacing between text and options
        snake_label = text_font.render("Snake Color:", True, DARK_BROWN)
        screen.blit(snake_label, (WIDTH // 2 - snake_label.get_width() // 2, 350))  # Moved up to 370

        for s_col in snake_colors:
            draw_3d_circle(screen, s_col["color"], s_col["pos"])
            if settings["snake_color"] == s_col["color"]:
                pygame.draw.circle(screen, DARK_BROWN, s_col["pos"], 26, 3)

        # Draw back button at the bottom center
        draw_button(screen, back_button_rect, DARK_GREEN, "BACK")

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_settings(settings)
                pygame.quit()
                sys.exit()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()

                if music_button_rect.collidepoint(mouse_pos):
                    settings["music_on"] = not settings["music_on"]
                    # Update music state immediately
                    if settings["music_on"]:
                        pygame.mixer.music.set_volume(settings["volume"])
                    else:
                        pygame.mixer.music.set_volume(0)
                    if sound_available:
                        button_click_sound.play()

                if back_button_rect.collidepoint(mouse_pos):
                    save_settings(settings)
                    # Reset the front page when returning
                    try:
                        from FrontPage import reset_snake_animation
                        reset_snake_animation()
                    except:
                        # If reset_snake_animation doesn't exist, just return
                        pass
                    return

                for food in food_options:
                    fx, fy = food["pos"]
                    if (mouse_pos[0] - fx) ** 2 + (mouse_pos[1] - fy) ** 2 < 25 ** 2:
                        if sound_available:
                            button_click_sound.play()
                        settings["food_type"] = food["name"]

                for s_col in snake_colors:
                    sx, sy = s_col["pos"]
                    if (mouse_pos[0] - sx) ** 2 + (mouse_pos[1] - sy) ** 2 < 20 ** 2:
                        if sound_available:
                            button_click_sound.play()
                        settings["snake_color"] = s_col["color"]

                if slider_rect.collidepoint(mouse_pos):
                    dragging_slider = True

            elif event.type == pygame.MOUSEBUTTONUP:
                dragging_slider = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging_slider:
                    slider_knob_x = min(max(event.pos[0], slider_rect.x), slider_rect.x + slider_rect.width)
                    settings["volume"] = (slider_knob_x - slider_rect.x) / slider_rect.width
                    # Update volume immediately while dragging
                    if settings["music_on"]:
                        pygame.mixer.music.set_volume(settings["volume"])

        pygame.display.flip()
        clock.tick(60)