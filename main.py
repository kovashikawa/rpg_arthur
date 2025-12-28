import pygame
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
DARK_RED = (139, 0, 0)
DARK_GREEN = (0, 100, 0)
GRASS_GREEN = (34, 139, 34)
DIRT_BROWN = (101, 67, 33)
LIGHT_BLUE = (173, 216, 230)
GOLD = (255, 215, 0)
PURPLE = (128, 0, 128)
DARK_PURPLE = (75, 0, 130)
ORANGE = (255, 140, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (192, 192, 192)

# Game states
STATE_EXPLORING = "exploring"
STATE_COMBAT = "combat"

# Player stats
player_x = 400
player_y = 300
player_speed = 3
player_size = 30
player_hp = 100
player_max_hp = 100
player_level = 1
player_xp = 0
player_xp_to_next_level = 50
player_attack = 15

# Enemy stats
enemy_x = 600
enemy_y = 200
enemy_size = 35
enemy_hp = 50
enemy_max_hp = 50
enemy_attack = 8
enemy_alive = True
enemy_xp_reward = 30

# Combat state
game_state = STATE_EXPLORING
combat_turn = "player"  # "player" or "enemy"
combat_message = ""
combat_message_timer = 0

# Animation
player_bob = 0
enemy_pulse = 0
frame_count = 0

# Setup
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("RPG MVP")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 28)
large_font = pygame.font.Font(None, 40)

def handle_input(events):
    global player_x, player_y, game_state, combat_turn, combat_message, combat_message_timer
    global enemy_hp, enemy_alive, player_xp, player_level, player_max_hp, player_attack, player_xp_to_next_level

    keys = pygame.key.get_pressed()

    if game_state == STATE_EXPLORING:
        # Movement
        if keys[pygame.K_w]:
            player_y -= player_speed
        if keys[pygame.K_s]:
            player_y += player_speed
        if keys[pygame.K_a]:
            player_x -= player_speed
        if keys[pygame.K_d]:
            player_x += player_speed

        # Keep player in bounds
        player_x = max(player_size, min(SCREEN_WIDTH - player_size, player_x))
        player_y = max(player_size, min(SCREEN_HEIGHT - player_size, player_y))

    elif game_state == STATE_COMBAT:
        # Combat input
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and combat_turn == "player":
                    # Player attacks
                    enemy_hp -= player_attack
                    combat_message = f"You dealt {player_attack} damage!"
                    combat_message_timer = 60

                    if enemy_hp <= 0:
                        # Enemy defeated
                        combat_message = f"Enemy defeated! +{enemy_xp_reward} XP"
                        combat_message_timer = 120
                        player_xp += enemy_xp_reward
                        enemy_alive = False
                        game_state = STATE_EXPLORING

                        # Check level up
                        if player_xp >= player_xp_to_next_level:
                            player_level += 1
                            player_xp -= player_xp_to_next_level
                            player_xp_to_next_level = int(player_xp_to_next_level * 1.5)
                            player_max_hp += 20
                            player_hp = player_max_hp
                            player_attack += 5
                            combat_message = f"LEVEL UP! Now level {player_level}!"
                            combat_message_timer = 120
                    else:
                        combat_turn = "enemy"

def update_game():
    global game_state, enemy_hp, combat_turn, player_hp, combat_message_timer
    global enemy_x, enemy_y, enemy_alive, enemy_max_hp
    global player_bob, enemy_pulse, frame_count

    # Update animations
    frame_count += 1
    player_bob = abs((frame_count % 60) - 30) / 30 * 3
    enemy_pulse = abs((frame_count % 40) - 20) / 20 * 5
    
    # Check collision with enemy
    if game_state == STATE_EXPLORING and enemy_alive:
        distance = ((player_x - enemy_x) ** 2 + (player_y - enemy_y) ** 2) ** 0.5
        if distance < (player_size + enemy_size) / 2:
            game_state = STATE_COMBAT
            combat_turn = "player"
    
    # Enemy turn in combat
    if game_state == STATE_COMBAT and combat_turn == "enemy":
        player_hp -= enemy_attack
        combat_message = f"Enemy dealt {enemy_attack} damage!"
        combat_message_timer = 60
        
        if player_hp <= 0:
            # Game over
            player_hp = 0
        
        combat_turn = "player"
    
    # Update combat message timer
    if combat_message_timer > 0:
        combat_message_timer -= 1
    
    # Respawn enemy if defeated and player moved away
    if not enemy_alive:
        if abs(player_x - enemy_x) > 200 or abs(player_y - enemy_y) > 200:
            enemy_alive = True
            enemy_hp = enemy_max_hp + (player_level - 1) * 10
            enemy_max_hp = enemy_hp
            enemy_x = 600 if player_x < 400 else 200
            enemy_y = 200 if player_y > 300 else 400

def draw_player(x, y, size):
    """Draw player character with improved graphics"""
    # Shadow
    pygame.draw.ellipse(screen, (0, 0, 0, 100), (x - size//2, y + size//3, size, size//3))

    # Body (blue circle with gradient effect)
    pygame.draw.circle(screen, DARK_PURPLE, (int(x), int(y - player_bob)), size // 2)
    pygame.draw.circle(screen, BLUE, (int(x), int(y - player_bob)), size // 2 - 3)
    pygame.draw.circle(screen, LIGHT_BLUE, (int(x - 5), int(y - 5 - player_bob)), size // 6)

    # Eyes
    pygame.draw.circle(screen, WHITE, (int(x - 5), int(y - 2 - player_bob)), 4)
    pygame.draw.circle(screen, WHITE, (int(x + 5), int(y - 2 - player_bob)), 4)
    pygame.draw.circle(screen, BLACK, (int(x - 5), int(y - 2 - player_bob)), 2)
    pygame.draw.circle(screen, BLACK, (int(x + 5), int(y - 2 - player_bob)), 2)

    # Weapon (sword)
    sword_points = [(x + 12, y - player_bob), (x + 18, y - 5 - player_bob), (x + 16, y + 5 - player_bob)]
    pygame.draw.polygon(screen, GRAY, sword_points)
    pygame.draw.polygon(screen, WHITE, sword_points, 2)

def draw_enemy(x, y, size):
    """Draw enemy with improved graphics"""
    # Shadow
    pygame.draw.ellipse(screen, (0, 0, 0, 100), (x - size//2, y + size//3, size, size//3))

    # Body with pulse animation
    pulse_size = size // 2 + int(enemy_pulse)
    pygame.draw.circle(screen, DARK_RED, (int(x), int(y)), pulse_size)
    pygame.draw.circle(screen, RED, (int(x), int(y)), pulse_size - 3)
    pygame.draw.circle(screen, ORANGE, (int(x - 6), int(y - 6)), pulse_size // 4)

    # Horns
    horn_points_left = [(x - 10, y - 10), (x - 15, y - 20), (x - 8, y - 12)]
    horn_points_right = [(x + 10, y - 10), (x + 15, y - 20), (x + 8, y - 12)]
    pygame.draw.polygon(screen, DARK_RED, horn_points_left)
    pygame.draw.polygon(screen, DARK_RED, horn_points_right)

    # Eyes (glowing)
    pygame.draw.circle(screen, YELLOW, (int(x - 7), int(y - 3)), 5)
    pygame.draw.circle(screen, YELLOW, (int(x + 7), int(y - 3)), 5)
    pygame.draw.circle(screen, RED, (int(x - 7), int(y - 3)), 3)
    pygame.draw.circle(screen, RED, (int(x + 7), int(y - 3)), 3)

def draw():
    # Background gradient
    for i in range(SCREEN_HEIGHT):
        color_value = 20 + int(i / SCREEN_HEIGHT * 15)
        pygame.draw.line(screen, (color_value, color_value, color_value), (0, i), (SCREEN_WIDTH, i))

    if game_state == STATE_EXPLORING:
        # Draw grass patches
        for i in range(0, SCREEN_WIDTH, 80):
            for j in range(0, SCREEN_HEIGHT, 80):
                pygame.draw.circle(screen, GRASS_GREEN, (i + 20, j + 20), 25, 3)
                pygame.draw.circle(screen, DARK_GREEN, (i + 60, j + 60), 20, 2)

        # Draw player
        draw_player(player_x, player_y, player_size)

        # Draw enemy
        if enemy_alive:
            draw_enemy(enemy_x, enemy_y, enemy_size)
        
        # Draw HUD with styled panels
        # HP Panel
        pygame.draw.rect(screen, (40, 40, 40), (5, 5, 250, 90), border_radius=10)
        pygame.draw.rect(screen, LIGHT_BLUE, (5, 5, 250, 90), 3, border_radius=10)

        hp_text = font.render(f"HP: {player_hp}/{player_max_hp}", True, WHITE)
        level_text = font.render(f"Level: {player_level}", True, GOLD)
        xp_text = font.render(f"XP: {player_xp}/{player_xp_to_next_level}", True, LIGHT_BLUE)

        screen.blit(hp_text, (15, 12))
        screen.blit(level_text, (15, 38))
        screen.blit(xp_text, (15, 64))

        # HP Bar
        bar_width = 200
        bar_height = 15
        hp_ratio = player_hp / player_max_hp
        pygame.draw.rect(screen, DARK_RED, (270, 15, bar_width, bar_height), border_radius=5)
        pygame.draw.rect(screen, GREEN, (270, 15, int(bar_width * hp_ratio), bar_height), border_radius=5)
        pygame.draw.rect(screen, WHITE, (270, 15, bar_width, bar_height), 2, border_radius=5)

        # XP Bar
        xp_ratio = player_xp / player_xp_to_next_level
        pygame.draw.rect(screen, GRAY, (270, 40, bar_width, 10), border_radius=5)
        pygame.draw.rect(screen, GOLD, (270, 40, int(bar_width * xp_ratio), 10), border_radius=5)
        pygame.draw.rect(screen, WHITE, (270, 40, bar_width, 10), 2, border_radius=5)
        
        # Draw combat message with background
        if combat_message_timer > 0:
            msg_surface = font.render(combat_message, True, GOLD)
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 40))
            padding = 15
            pygame.draw.rect(screen, (40, 40, 40), (msg_rect.x - padding, msg_rect.y - padding, msg_rect.width + padding * 2, msg_rect.height + padding * 2), border_radius=10)
            pygame.draw.rect(screen, GOLD, (msg_rect.x - padding, msg_rect.y - padding, msg_rect.width + padding * 2, msg_rect.height + padding * 2), 3, border_radius=10)
            screen.blit(msg_surface, msg_rect)

    elif game_state == STATE_COMBAT:
        # Combat background with dramatic effect
        for i in range(SCREEN_HEIGHT):
            color_value = 30 + int(abs(i - SCREEN_HEIGHT // 2) / SCREEN_HEIGHT * 20)
            pygame.draw.line(screen, (color_value, 0, 0), (0, i), (SCREEN_WIDTH, i))

        # Combat title with glow effect
        title = large_font.render("COMBAT!", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 60))
        # Glow effect
        for offset in range(4, 0, -1):
            glow = large_font.render("COMBAT!", True, (255, 100, 0))
            screen.blit(glow, (title_rect.x - offset, title_rect.y))
            screen.blit(glow, (title_rect.x + offset, title_rect.y))
        screen.blit(title, title_rect)

        # Player panel
        pygame.draw.rect(screen, (20, 20, 60), (30, 180, 280, 140), border_radius=15)
        pygame.draw.rect(screen, BLUE, (30, 180, 280, 140), 4, border_radius=15)

        # Player character representation
        draw_player(90, 230, player_size)

        player_hp_text = font.render(f"HP: {player_hp}/{player_max_hp}", True, WHITE)
        player_atk_text = font.render(f"ATK: {player_attack}", True, ORANGE)
        player_lvl_text = font.render(f"LV: {player_level}", True, GOLD)

        screen.blit(player_hp_text, (140, 200))
        screen.blit(player_atk_text, (140, 230))
        screen.blit(player_lvl_text, (140, 260))

        # Player HP bar
        bar_width = 150
        bar_height = 20
        pygame.draw.rect(screen, DARK_RED, (140, 290, bar_width, bar_height), border_radius=5)
        if player_hp > 0:
            pygame.draw.rect(screen, GREEN, (140, 290, int(bar_width * (player_hp / player_max_hp)), bar_height), border_radius=5)
        pygame.draw.rect(screen, WHITE, (140, 290, bar_width, bar_height), 3, border_radius=5)

        # Enemy panel
        pygame.draw.rect(screen, (60, 20, 20), (490, 180, 280, 140), border_radius=15)
        pygame.draw.rect(screen, RED, (490, 180, 280, 140), 4, border_radius=15)

        # Enemy character representation
        draw_enemy(710, 230, enemy_size)

        enemy_hp_text = font.render(f"HP: {enemy_hp}/{enemy_max_hp}", True, WHITE)
        enemy_atk_text = font.render(f"ATK: {enemy_attack}", True, ORANGE)
        enemy_name_text = font.render("Demon", True, RED)

        screen.blit(enemy_name_text, (510, 200))
        screen.blit(enemy_hp_text, (510, 230))
        screen.blit(enemy_atk_text, (510, 260))

        # Enemy HP bar
        pygame.draw.rect(screen, DARK_RED, (510, 290, bar_width, bar_height), border_radius=5)
        if enemy_hp > 0:
            pygame.draw.rect(screen, RED, (510, 290, int(bar_width * (enemy_hp / enemy_max_hp)), bar_height), border_radius=5)
        pygame.draw.rect(screen, WHITE, (510, 290, bar_width, bar_height), 3, border_radius=5)

        # Turn indicator panel
        indicator_y = 380
        pygame.draw.rect(screen, (40, 40, 40), (150, indicator_y, 500, 60), border_radius=12)

        if combat_turn == "player":
            pygame.draw.rect(screen, GREEN, (150, indicator_y, 500, 60), 4, border_radius=12)
            turn_text = font.render("Your turn - Press SPACE to attack", True, YELLOW)
        else:
            pygame.draw.rect(screen, RED, (150, indicator_y, 500, 60), 4, border_radius=12)
            turn_text = font.render("Enemy's turn...", True, RED)

        turn_rect = turn_text.get_rect(center=(SCREEN_WIDTH // 2, indicator_y + 30))
        screen.blit(turn_text, turn_rect)

        # Combat message with styled background
        if combat_message_timer > 0:
            msg_surface = font.render(combat_message, True, GOLD)
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, 480))
            padding = 12
            pygame.draw.rect(screen, (60, 30, 0), (msg_rect.x - padding, msg_rect.y - padding, msg_rect.width + padding * 2, msg_rect.height + padding * 2), border_radius=8)
            pygame.draw.rect(screen, GOLD, (msg_rect.x - padding, msg_rect.y - padding, msg_rect.width + padding * 2, msg_rect.height + padding * 2), 3, border_radius=8)
            screen.blit(msg_surface, msg_rect)

        # Game over check
        if player_hp <= 0:
            # Dark overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            gameover_text = large_font.render("GAME OVER", True, RED)
            gameover_rect = gameover_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

            # Shadow effect
            shadow = large_font.render("GAME OVER", True, BLACK)
            screen.blit(shadow, (gameover_rect.x + 4, gameover_rect.y + 4))
            screen.blit(gameover_text, gameover_rect)
    
    pygame.display.flip()

# Main game loop
running = True
while running:
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False

    if player_hp > 0:
        handle_input(events)
        update_game()

    draw()
    clock.tick(FPS)

pygame.quit()
sys.exit()
