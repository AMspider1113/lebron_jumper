import pygame
import sys
pygame.init()

# --- Display ---
WIDTH, HEIGHT = 900, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Advanced Platformer")

# --- Images ---
player_img_orig = pygame.image.load("assets/player.png").convert_alpha()
player_img_orig = pygame.transform.scale(player_img_orig, (50, 50))
player_img = player_img_orig

enemy_img = pygame.image.load("assets/dillon.png").convert_alpha()
enemy_img = pygame.transform.scale(enemy_img, (40, 40))
coin_img = pygame.image.load("assets/fried_chicken.png").convert_alpha()
coin_img = pygame.transform.scale(coin_img, (30, 30))
boss_img = pygame.image.load("assets/staph.png").convert_alpha()
boss_img = pygame.transform.scale(boss_img, (100, 100))
background_img = pygame.image.load("assets/POYADI.jpg").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (255, 0, 0)

# --- Game Variables ---
SPEED = 6
JUMP_FORCE = -13
GRAVITY = 0.7
coins_collected = 0
current_level = 0
player_health = 3
attack_cooldown = 0
bullets = []
BULLET_SPEED = 10

paused_time = 0

# --- Level Data ---
levels = [
    # LEVEL 1
    {
        "platforms": [
            pygame.Rect(0, HEIGHT - 40, WIDTH, 40),
            pygame.Rect(150, 450, 200, 20),
            pygame.Rect(450, 350, 200, 20),
            pygame.Rect(200, 250, 200, 20)
        ],
        "enemies": [
            {"rect": pygame.Rect(170, 410, 40, 40), "dir": 1, "range": (150, 310)},
            {"rect": pygame.Rect(470, 310, 40, 40), "dir": -1, "range": (450, 610)}
        ],
        "coins": [
            pygame.Rect(170, 420, 20, 20),
            pygame.Rect(470, 320, 20, 20)
        ],
        "goal": pygame.Rect(800, 500, 50, 50),
        "boss": None
    },
    # LEVEL 2
    {
        "platforms": [
            pygame.Rect(0, HEIGHT - 40, WIDTH, 40),
            pygame.Rect(200, 480, 200, 20),
            pygame.Rect(500, 380, 200, 20),
            pygame.Rect(250, 280, 200, 20),
            pygame.Rect(480, 180, 200, 20)
        ],
        "enemies": [
            {"rect": pygame.Rect(220, 440, 40, 40), "dir": 1, "range": (200, 380)},
            {"rect": pygame.Rect(530, 350, 40, 40), "dir": -1, "range": (500, 680)},
            {"rect": pygame.Rect(260, 260, 40, 40), "dir": 1, "range": (250, 430)}
        ],
        "coins": [
            pygame.Rect(220, 450, 20, 20),
            pygame.Rect(500, 350, 20, 20),
            pygame.Rect(300, 250, 20, 20)
        ],
        "goal": pygame.Rect(840, 500, 50, 50),
        "boss": None
    },
    # LEVEL 3 (Boss Fight)
    {
        "platforms": [
            pygame.Rect(0, HEIGHT - 40, WIDTH, 40),
            pygame.Rect(200, 480, 200, 20),
            pygame.Rect(500, 380, 200, 20)
        ],
        "enemies": [
            {"rect": pygame.Rect(220, 440, 40, 40), "dir": 1, "range": (200, 380)},
            {"rect": pygame.Rect(520, 340, 40, 40), "dir": -1, "range": (500, 680)}
        ],
        "coins": [
            pygame.Rect(220, 450, 20, 20),
            pygame.Rect(500, 350, 20, 20)
        ],
        "goal": None,
        "boss": {"rect": pygame.Rect(650, 300, 80, 80), "health": 10, "dir": 1, "range": (550, 750)}
    }
]

# --- Functions ---
def move_player(rect, vel_x, vel_y, platforms):
    rect.x += vel_x
    for p in platforms:
        if rect.colliderect(p):
            if vel_x > 0: rect.right = p.left
            if vel_x < 0: rect.left = p.right

    rect.y += vel_y
    on_ground = False
    for p in platforms:
        if rect.colliderect(p):
            if vel_y > 0:
                rect.bottom = p.top
                vel_y = 0
                on_ground = True
            elif vel_y < 0:
                rect.top = p.bottom
                vel_y = 0
    return vel_y, on_ground

def move_enemy(enemy):
    rect = enemy["rect"]
    rng = enemy["range"]
    rect.x += enemy["dir"] * 2
    if rect.x < rng[0]: enemy["dir"] = 1
    if rect.x > rng[1]: enemy["dir"] = -1

def move_boss(boss):
    rect = boss["rect"]
    rng = boss["range"]
    rect.x += boss["dir"] * 2
    if rect.x < rng[0] or rect.x > rng[1]:
        boss["dir"] *= -1

def draw_text_centered(text, size, color, y):
    font = pygame.font.SysFont(None, size)
    surf = font.render(text, True, color)
    x = (WIDTH - surf.get_width()) // 2
    WIN.blit(surf, (x, y))

def draw_text_topright(text, size, color, y, padding=20):
    font = pygame.font.SysFont(None, size)
    surf = font.render(text, True, color)
    x = WIDTH - surf.get_width() - padding
    WIN.blit(surf, (x, y))

# --- Menus ---
def main_menu():
    pause_start = pygame.time.get_ticks()
    while True:
        WIN.fill(WHITE)
        draw_text_centered("Advanced Platformer", 60, BLACK, 150)
        draw_text_centered("Press ENTER to Start", 40, BLACK, 300)
        draw_text_centered("Press Q to Quit", 40, BLACK, 350)
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RETURN]:
            global paused_time
            paused_time += pygame.time.get_ticks() - pause_start
            return
        if keys[pygame.K_q]:
            pygame.quit()
            sys.exit()

def level_complete_screen():
    pause_start = pygame.time.get_ticks()
    WIN.fill(WHITE)
    draw_text_centered("Level Complete!", 60, BLACK, 250)
    draw_text_centered("Press ENTER to Continue", 40, BLACK, 320)
    pygame.display.update()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RETURN]:
            global paused_time
            paused_time += pygame.time.get_ticks() - pause_start
            waiting = False

def game_over_screen():
    pause_start = pygame.time.get_ticks()
    WIN.fill(WHITE)
    draw_text_centered("💀 Game Over 💀", 60, RED, 250)
    draw_text_centered("Press Q to Quit", 40, BLACK, 320)
    pygame.display.update()
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        keys = pygame.key.get_pressed()
        if keys[pygame.K_q]:
            pygame.quit()
            sys.exit()

# --- Main Game ---
def main():
    global current_level, coins_collected, player_health, attack_cooldown, bullets, paused_time

    main_menu()
    clock = pygame.time.Clock()
    player = pygame.Rect(50, HEIGHT - 150, 50, 50)
    player_vel_y = 0
    player_facing = 1

    # --- Timer Variables ---
    game_start_time = pygame.time.get_ticks()
    paused_time = 0

    while True:
        dt = clock.tick(60)
        WIN.fill(WHITE)
        WIN.blit(background_img, (0,0))

        level = levels[current_level]
        platforms = level["platforms"]
        enemies = level["enemies"]
        coins = level["coins"]
        goal = level.get("goal")
        boss = level.get("boss")

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

        # --- Movement ---
        keys = pygame.key.get_pressed()
        vel_x = 0
        if keys[pygame.K_a]: 
            vel_x = -SPEED
            player_facing = -1
        if keys[pygame.K_d]: 
            vel_x = SPEED
            player_facing = 1

        player_vel_y += GRAVITY
        player_vel_y, on_ground = move_player(player, vel_x, player_vel_y, platforms)
        if keys[pygame.K_SPACE] and on_ground:
            player_vel_y = JUMP_FORCE

        if player.y > HEIGHT + 200:
            player.x, player.y = 50, HEIGHT - 150
            player_vel_y = 0
            player_health -= 1

        # --- Enemy & Boss Movement ---
        for enemy in enemies:
            move_enemy(enemy)
            if player.colliderect(enemy["rect"]):
                player.x, player.y = 50, HEIGHT - 150
                player_vel_y = 0
                player_health -= 1

        if boss:
            move_boss(boss)
            if player.colliderect(boss["rect"]):
                player.x, player.y = 50, HEIGHT - 150
                player_vel_y = 0
                player_health -= 1

        # --- Shooting ---
        if attack_cooldown > 0:
            attack_cooldown -= 1

        if keys[pygame.K_f] and attack_cooldown == 0:
            attack_cooldown = 20
            bullet_rect = pygame.Rect(player.x + 25, player.y + 20, 10, 5)
            bullets.append({"rect": bullet_rect, "dir": player_facing})

        # --- Update bullets ---
        for bullet in bullets[:]:
            bullet["rect"].x += bullet["dir"] * BULLET_SPEED
            if bullet["rect"].x < 0 or bullet["rect"].x > WIDTH:
                bullets.remove(bullet)
                continue
            if boss and bullet["rect"].colliderect(boss["rect"]):
                boss["health"] -= 1
                bullets.remove(bullet)

                if boss["health"] <= 0:
                    levels[current_level]['boss'] = None

                    elapsed_ms = pygame.time.get_ticks() - game_start_time - paused_time
                    minutes, seconds = divmod(elapsed_ms // 1000, 60)
                    milliseconds = (elapsed_ms % 1000) // 10
                    elapsed_seconds = elapsed_ms / 1000
                    score = elapsed_seconds / coins_collected if coins_collected > 0 else 0

                    WIN.fill(WHITE)
                    draw_text_centered("🎉 Boss Defeated! 🎉", 60, BLACK, 150)
                    draw_text_centered(f"Time: {minutes:02d}:{seconds:02d}:{milliseconds:02d}", 50, BLACK, 250)
                    draw_text_centered(f"Coins Collected: {coins_collected}", 40, BLACK, 330)
                    draw_text_centered(f"Score: {score:.2f}", 50, RED, 420)
                    draw_text_centered("Press ENTER to Continue", 36, BLACK, 520)
                    pygame.display.update()

                    waiting = True
                    pause_start = pygame.time.get_ticks()
                    while waiting:
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                        keys = pygame.key.get_pressed()
                        if keys[pygame.K_RETURN]:
                            paused_time += pygame.time.get_ticks() - pause_start
                            waiting = False
                continue

            for enemy in enemies:
                if bullet["rect"].colliderect(enemy["rect"]):
                    enemies.remove(enemy)
                    bullets.remove(bullet)
                    break

        # --- Coin collection ---
        for coin in coins[:]:
            if player.colliderect(coin):
                coins_collected += 1
                coins.remove(coin)

        # --- Level Switch ---
        if goal and player.colliderect(goal):
            current_level += 1
            if current_level >= len(levels):
                WIN.fill(WHITE)
                draw_text_centered("🎉 Game Completed! 🎉", 60, BLACK, 150)
                elapsed_ms = pygame.time.get_ticks() - game_start_time - paused_time
                minutes, seconds = divmod(elapsed_ms // 1000, 60)
                milliseconds = (elapsed_ms % 1000) // 10
                draw_text_centered(f"Total Time: {minutes:02d}:{seconds:02d}:{milliseconds:02d}", 50, BLACK, 250)
                draw_text_centered("Press Q to Quit", 40, BLACK, 350)
                pygame.display.update()
                while True:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_q]:
                        pygame.quit()
                        sys.exit()
            player.x, player.y = 50, HEIGHT - 150
            level_complete_screen()

        # --- Check Game Over ---
        if player_health <= 0:
            game_over_screen()

        # --- Draw Platforms ---
        for p in platforms:
            pygame.draw.rect(WIN, GREEN, p)

        # --- Draw Enemies ---
        for enemy in enemies:
            WIN.blit(enemy_img, (enemy["rect"].x, enemy["rect"].y))

        # --- Draw Boss ---
        if boss:
            WIN.blit(boss_img, (boss["rect"].x, boss["rect"].y))
            draw_text_centered(f"Boss HP: {boss['health']}", 30, RED, 50)

        # --- Draw Coins ---
        for coin in coins:
            WIN.blit(coin_img, (coin.x, coin.y))

        # --- Flip player based on direction ---
        if player_facing == 1:
            player_img = player_img_orig
        else:
            player_img = pygame.transform.flip(player_img_orig, True, False)

        # --- Draw Player ---
        WIN.blit(player_img, (player.x, player.y))

        # --- Draw Bullets ---
        for bullet in bullets:
            pygame.draw.rect(WIN, RED, bullet["rect"])

        # --- HUD ---
        elapsed_ms = pygame.time.get_ticks() - game_start_time - paused_time
        minutes, seconds = divmod(elapsed_ms // 1000, 60)
        milliseconds = (elapsed_ms % 1000) // 10

        # Timer (top-left)
        draw_text_centered(f"Time: {minutes:02d}:{seconds:02d}:{milliseconds:02d}", 36, BLACK, 20)
        # Coins (top-right)
        draw_text_topright(f"Coins: {coins_collected}", 36, BLACK, 20)
        # HP (top-right, below coins)
        draw_text_topright(f"HP: {player_health}", 36, RED, 60)

        pygame.display.update()

if __name__ == "__main__":
    main()
