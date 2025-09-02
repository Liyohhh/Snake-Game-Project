import pygame
import sys
import os
import json
from snakemenu import show_difficulty_menu
from Settingpage import settings_loop, load_settings

pygame.init()
pygame.mixer.init()  # Initialize the mixer for audio


# Helper function to load images from the images folder
def load_image(filename):
    """Load an image from the images folder and handle errors gracefully"""
    try:
        image = pygame.image.load(os.path.join("images", filename)).convert_alpha()
        return image
    except pygame.error as e:
        print(f"Error loading image {filename}: {e}")
        return None


WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

# EARTHY NATURAL PALETTE
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_BROWN = (61, 43, 31)
LIGHT_BROWN = (158, 121, 86)
SAGE_GREEN = (118, 150, 86)
TERRACOTTA = (194, 92, 62)
CREAM = (242, 230, 207)
DARK_GREEN = (53, 79, 47)
STEM_COLOR = (77, 45, 24)
LEAF_COLOR = (107, 191, 89)
SHADOW_COLOR = (50, 50, 50, 80)
OVERLAY_SHADOW = (0, 0, 0, 100)

# Load 04B_30 font
try:
    button_font = pygame.font.Font(os.path.join("fonts", "04B_30__.ttf"), 24)
    title_font = pygame.font.Font(os.path.join("fonts", "04B_30__.ttf"), 50)
except:
    print("04B_30 font not found. Using fallback font.")
    button_font = pygame.font.SysFont("courier", 24, bold=True)
    title_font = pygame.font.SysFont("courier", 50, bold=True)

clock = pygame.time.Clock()
TILE_SIZE = 50
snake_block_size = 40
apple_size = 50

snake_length = 8
snake_start_x = 100
snake_y = 250
sound_cooldown = 0
offset_x = (TILE_SIZE - snake_block_size) // 2
offset_y = (TILE_SIZE - snake_block_size) // 2
snake_segments = [[snake_start_x - i * TILE_SIZE, snake_y] for i in range(snake_length)]
snake_speed = 3

snake_move_timer = 0
snake_move_delay = 15

apple_grid_x = 13
apple_grid_y = 5
apple_pos = [apple_grid_x * TILE_SIZE, apple_grid_y * TILE_SIZE]

apple_visible = True
snake_moving = True

# Logo Loading code
try:
    logo = load_image("Main Logo.png")
    if logo:
        print(f"✓ Logo loaded successfully!")
        print(f"  Original size: {logo.get_size()}")
        print(f"  Type: {type(logo)}")
        target_width = 700
        target_height = 280
        logo = pygame.transform.smoothscale(logo, (target_width, target_height))
        print(f"  Scaled size: {logo.get_size()}")
    else:
        print("✗ Logo failed to load - load_image returned None")
except Exception as e:
    logo = None
    print(f"✗ Error loading Main Logo.png: {e}")
    import traceback

    traceback.print_exc()

# Load sounds
sound_available = False
try:
    if not os.path.exists("sounds"):
        print("ERROR: 'sounds' folder not found!")
    else:
        print("Found sounds folder. Contents:", os.listdir("sounds"))
    bg_music_path = os.path.join("sounds", "Background Music.mp3")
    if not os.path.exists(bg_music_path):
        print(f"ERROR: Background music file not found at {bg_music_path}")
    else:
        pygame.mixer.music.load(bg_music_path)
        pygame.mixer.music.set_volume(0.5)
        print("Background music loaded successfully")
    button_sound_path = os.path.join("sounds", "Clicking Sfx.mp3")
    apple_sound_path = os.path.join("sounds", "Chomp Sfx.wav")
    if not os.path.exists(button_sound_path):
        print(f"ERROR: Button sound file not found at {button_sound_path}")
    else:
        button_click_sound = pygame.mixer.Sound(button_sound_path)
        button_click_sound.set_volume(0.7)
        print("Button click sound loaded successfully")
    if not os.path.exists(apple_sound_path):
        print(f"ERROR: Apple crunch sound file not found at {apple_sound_path}")
    else:
        apple_crunch_sound = pygame.mixer.Sound(apple_sound_path)
        apple_crunch_sound.set_volume(0.8)
        print("Apple crunch sound loaded successfully")
    if (os.path.exists(bg_music_path) and
            os.path.exists(button_sound_path) and
            os.path.exists(apple_sound_path)):
        sound_available = True
        print("All sound files loaded successfully.")
except pygame.error as e:
    print(f"Error loading sound files: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")

# This dictionary maps the food type string to the image filename
FOOD_IMAGES = {
    "apple": "apple.png",
    "mango": "mango.png",
    "watermelon": "watermelon.png",
}


class Button:

    def __init__(self, x, y, width, height, text, color=DARK_GREEN, hover_color=(73, 109, 65),
                 border_width=2, border_radius=5, border_color=CREAM):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.border_width = border_width
        self.border_radius = border_radius
        self.border_color = border_color

    def draw(self, surface, mouse_pos):
        if self.rect.collidepoint(mouse_pos):
            color = self.hover_color
        else:
            color = self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        if self.border_width > 0:
            pygame.draw.rect(surface, self.border_color, self.rect,
                             self.border_width, border_radius=self.border_radius)
        text_surf = button_font.render(self.text, True, CREAM)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

    def resize(self, width, height):
        center = self.rect.center
        self.rect.width = width
        self.rect.height = height
        self.rect.center = center

    def reposition(self, x, y):
        self.rect.x = x
        self.rect.y = y

    def set_border(self, width=None, radius=None, color=None):
        if width is not None:
            self.border_width = width
        if radius is not None:
            self.border_radius = radius
        if color is not None:
            self.border_color = color


def draw_grid_background():

    for row in range(HEIGHT // TILE_SIZE):
        for col in range(WIDTH // TILE_SIZE):
            color = DARK_BROWN if (row + col) % 2 == 0 else LIGHT_BROWN
            pygame.draw.rect(screen, color, (col * TILE_SIZE, row * TILE_SIZE, TILE_SIZE, TILE_SIZE))
    shadow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shadow.fill(OVERLAY_SHADOW)
    screen.blit(shadow, (0, 0))


def draw_food_on_screen(x, y, food_type):
    # This is the new/modified function
    if apple_visible:
        food_filename = FOOD_IMAGES.get(food_type, "apple.png")
        food_image = load_image(food_filename)

        if food_image:
            scaled_image = pygame.transform.scale(food_image, (apple_size, apple_size))
            image_rect = scaled_image.get_rect()
            image_rect.x = x + (TILE_SIZE - apple_size) // 2
            image_rect.y = y + (TILE_SIZE - apple_size) // 2
            screen.blit(scaled_image, image_rect)
        else:
            center_x = x + TILE_SIZE // 2
            center_y = y + TILE_SIZE // 2
            pygame.draw.circle(screen, TERRACOTTA, (center_x, center_y), apple_size // 2)
            pygame.draw.rect(screen, STEM_COLOR, (center_x - 3, center_y - 30, 6, 12), border_radius=3)


def draw_snake():

    settings = load_settings()
    snake_color = settings.get("snake_color", SAGE_GREEN)
    offset_x = (TILE_SIZE - snake_block_size) // 2
    offset_y = (TILE_SIZE - snake_block_size) // 2
    for i, segment in enumerate(snake_segments):
        x, y = segment
        centered_x = x + offset_x
        centered_y = y + offset_y
        shadow_rect = pygame.Rect(centered_x + 4, centered_y + 4, snake_block_size, snake_block_size)
        shadow_surface = pygame.Surface((snake_block_size, snake_block_size), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, SHADOW_COLOR, shadow_surface.get_rect(), border_radius=8)
        screen.blit(shadow_surface, shadow_rect.topleft)
        pygame.draw.rect(screen, snake_color, (centered_x, centered_y, snake_block_size, snake_block_size),
                         border_radius=8)
        if i > 0:
            inner_rect = pygame.Rect(centered_x + 4, centered_y + 4, snake_block_size - 8, snake_block_size - 8)
            darker_color = (max(snake_color[0] - 20, 0), max(snake_color[1] - 20, 0), max(snake_color[2] - 20, 0))
            pygame.draw.rect(screen, darker_color, inner_rect, border_radius=5)
    head_x, head_y = snake_segments[0]
    centered_head_x = head_x + offset_x
    centered_head_y = head_y + offset_y
    darker_color = (max(snake_color[0] - 20, 0), max(snake_color[1] - 20, 0), max(snake_color[2] - 20, 0))
    pygame.draw.rect(screen, darker_color, (centered_head_x, centered_head_y, snake_block_size, snake_block_size),
                     border_radius=10)
    eye_size = 8
    left_eye_pos = (centered_head_x + snake_block_size - 15, centered_head_y + 10)
    right_eye_pos = (centered_head_x + snake_block_size - 15, centered_head_y + snake_block_size - 10)
    pygame.draw.circle(screen, WHITE, left_eye_pos, eye_size)
    pygame.draw.circle(screen, WHITE, right_eye_pos, eye_size)
    pupil_size = 4
    pygame.draw.circle(screen, BLACK, left_eye_pos, pupil_size)
    pygame.draw.circle(screen, BLACK, right_eye_pos, pupil_size)
    tongue_length = 12
    tongue_start = (centered_head_x + snake_block_size, centered_head_y + snake_block_size // 2)
    tongue_end = (centered_head_x + snake_block_size + tongue_length, centered_head_y + snake_block_size // 2)
    fork1_end = (centered_head_x + snake_block_size + tongue_length + 5,
                 centered_head_y + snake_block_size // 2 - 4)
    fork2_end = (centered_head_x + snake_block_size + tongue_length + 5,
                 centered_head_y + snake_block_size // 2 + 4)
    pygame.draw.line(screen, (200, 60, 60), tongue_start, tongue_end, 3)
    pygame.draw.line(screen, (200, 60, 60), tongue_end, fork1_end, 2)
    pygame.draw.line(screen, (200, 60, 60), tongue_end, fork2_end, 2)


def check_apple_collision():

    global apple_visible, snake_moving, sound_cooldown
    head_x, head_y = snake_segments[0]
    head_centered_x = head_x + offset_x + snake_block_size // 2
    head_centered_y = head_y + offset_y + snake_block_size // 2
    apple_center_x = apple_pos[0] + TILE_SIZE // 2
    apple_center_y = apple_pos[1] + TILE_SIZE // 2
    distance = ((head_centered_x - apple_center_x) ** 2 +
                (head_centered_y - apple_center_y) ** 2)
    if distance < (snake_block_size // 2 + apple_size // 2) ** 2:
        apple_visible = False
        snake_moving = False
        if sound_available and sound_cooldown == 0:
            apple_crunch_sound.play()
            sound_cooldown = 30
        return True
    if sound_cooldown > 0:
        sound_cooldown -= 1
    return False


def show_start_screen():
    global apple_visible, snake_moving, sound_cooldown, snake_move_timer
    sound_cooldown = 0
    snake_move_timer = 0

    settings = load_settings()
    food_type = settings.get("food_type", "apple")

    if sound_available:
        if settings.get("music_on", True):
            pygame.mixer.music.play(-1)
            pygame.mixer.music.set_volume(settings.get("volume", 0.5))
        else:
            pygame.mixer.music.stop()

    button_width, button_height = 200, 50
    button_spacing = 15
    total_buttons_height = 3 * button_height + 2 * button_spacing
    start_y = HEIGHT - total_buttons_height - 50

    start_button = Button(WIDTH // 2 - button_width // 2, start_y,
                          button_width, button_height, "START")
    setting_button = Button(WIDTH // 2 - button_width // 2, start_y + button_height + button_spacing,
                            button_width, button_height, "SETTINGS")
    exit_button = Button(WIDTH // 2 - button_width // 2, start_y + 2 * (button_height + button_spacing),
                         button_width, button_height, "EXIT", (180, 30, 30), (220, 50, 50))
    start_button.set_border(width=3, radius=7)
    setting_button.set_border(width=3, radius=7)
    exit_button.set_border(width=3, radius=7, color=(255, 200, 200))

    running = True
    try:
        logo = pygame.image.load(os.path.join("images", "Main Logo.png"))
        logo = pygame.transform.scale(logo, (500, 160))
    except pygame.error as e:
        logo = None
        print(f"Error loading logo1.png: {e}")

    while running:
        mouse_pos = pygame.mouse.get_pos()
        draw_grid_background()
        if not logo:
            title_text = title_font.render("SNAKE GAME", True, SAGE_GREEN)
            title_rect = title_text.get_rect(center=(WIDTH // 2, 80))
            screen.blit(title_text, title_rect)
        else:
            screen.blit(logo, (WIDTH // 2 - logo.get_width() // 2, 50))
        snake_move_timer += 1
        if snake_moving and snake_move_timer >= snake_move_delay and snake_segments[0][0] < WIDTH + 100:
            snake_move_timer = 0
            for segment in snake_segments:
                segment[0] += TILE_SIZE
        check_apple_collision()
        draw_food_on_screen(*apple_pos, food_type)  # Pass food_type here
        draw_snake()
        start_button.draw(screen, mouse_pos)
        setting_button.draw(screen, mouse_pos)
        exit_button.draw(screen, mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if sound_available:
                    pygame.mixer.music.stop()
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.is_clicked(event.pos):
                    if sound_available:
                        button_click_sound.play()
                        pygame.time.delay(200)
                    running = False
                elif setting_button.is_clicked(event.pos):
                    if sound_available:
                        button_click_sound.play()
                    settings_loop()
                    settings = load_settings()
                    food_type = settings.get("food_type", "apple")
                elif exit_button.is_clicked(event.pos):
                    if sound_available:
                        button_click_sound.play()
                        pygame.time.delay(200)
                    if sound_available:
                        pygame.mixer.music.stop()
                    pygame.quit()
                    sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    new_width = start_button.rect.width + 10
                    new_height = start_button.rect.height + 5
                    start_button.resize(new_width, new_height)
                    setting_button.resize(new_width, new_height)
                    exit_button.resize(new_width, new_height)
                elif event.key == pygame.K_MINUS:
                    new_width = max(100, start_button.rect.width - 10)
                    new_height = max(30, start_button.rect.height - 5)
                    start_button.resize(new_width, new_height)
                    setting_button.resize(new_width, new_height)
                    exit_button.resize(new_width, new_height)
                elif event.key == pygame.K_m:
                    if sound_available:
                        if pygame.mixer.music.get_volume() > 0:
                            pygame.mixer.music.set_volume(0)
                        else:
                            pygame.mixer.music.set_volume(0.5)

        pygame.display.update()
        clock.tick(60)
    if sound_available:
        pygame.mixer.music.stop()


def reset_snake_animation():

    global apple_visible, snake_moving, snake_segments, snake_move_timer
    apple_visible = True
    snake_moving = True
    snake_move_timer = 0
    snake_segments = [[snake_start_x - i * TILE_SIZE, snake_y] for i in range(snake_length)]


if __name__ == "__main__":
    settings = load_settings()
    if sound_available and settings.get("music_on", True):
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(settings.get("volume", 0.5))
    while True:
        show_start_screen()
        reset_snake_animation()
        show_difficulty_menu()