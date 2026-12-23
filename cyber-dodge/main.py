
import pygame
import random
import json
import os

pygame.init()
screen = pygame.display.set_mode((400, 700), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Cyber Dodge")
clock = pygame.time.Clock()

small_font = pygame.font.SysFont("Arial", 16, bold=True)
font = pygame.font.SysFont("Arial", 24, bold=True)
big_font = pygame.font.SysFont("Arial", 44, bold=True)

RED = (255, 60, 85)
GREEN = (0, 240, 130)
BLUE = (0, 185, 255)
ENEMY_COLOR = (255, 95, 20)
GOLD = (255, 215, 0)

skins = [
    {"id": 0, "color": RED,   "shape": "square",   "price": 0,   "owned": True},
    {"id": 1, "color": RED,   "shape": "circle",   "price": 200, "owned": False},
    {"id": 2, "color": RED,   "shape": "triangle", "price": 500, "owned": False},
    {"id": 3, "color": GREEN, "shape": "square",   "price": 1,   "owned": False},
    {"id": 4, "color": GREEN, "shape": "circle",   "price": 200, "owned": False},
    {"id": 5, "color": GREEN, "shape": "triangle", "price": 500, "owned": False},
    {"id": 6, "color": BLUE,  "shape": "square",   "price": 1,   "owned": False},
    {"id": 7, "color": BLUE,  "shape": "circle",   "price": 200, "owned": False},
    {"id": 8, "color": BLUE,  "shape": "triangle", "price": 500, "owned": False},
]

SAVE_FILE = "save.dat"
SECRET_KEY = 1337

def save_progress(coins_val, best_val, sel_skin, skins_list):
    data = {
        "coins": coins_val,
        "best_score": best_val,
        "selected_skin": sel_skin,
        "owned_ids": [s["id"] for s in skins_list if s["owned"]]
    }
    raw_text = json.dumps(data)
    encrypted_codes = [ord(ch) ^ SECRET_KEY for ch in raw_text]
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(encrypted_codes, f)

def load_progress():
    if not os.path.exists(SAVE_FILE):
        return 0, 0, 0
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            encrypted_codes = json.load(f)
        decrypted_text = "".join([chr(code ^ SECRET_KEY) for code in encrypted_codes])
        data = json.loads(decrypted_text)
        owned_ids = data.get("owned_ids", [0])
        for s in skins:
            if s["id"] in owned_ids:
                s["owned"] = True
        return data.get("coins", 0), data.get("best_score", 0), data.get("selected_skin", 0)
    except Exception:
        return 0, 0, 0

total_coins, best_score, selected_skin = load_progress()

# Живой фон: 45 звезд с разной скоростью (эффект глубины космоса)
stars = []
for _ in range(45):
    stars.append({
        "x": random.randint(0, 400),
        "y": random.randint(0, 700),
        "speed": random.uniform(1.0, 4.0),
        "size": random.randint(1, 3)
    })

# Система частиц (искры при сборе монет и взрывах)
particles = []
def spawn_particles(x, y, color, count=18):
    for _ in range(count):
        particles.append({
            "x": x,
            "y": y,
            "vx": random.uniform(-4.5, 4.5),
            "vy": random.uniform(-4.5, 4.5),
            "life": random.randint(18, 32),
            "color": color
        })

# Отрисовка объемного скина со световым бликом и контуром
def draw_skin(surface, skin, x, y, size):
    color = skin["color"]
    light_color = (min(255, color[0] + 80), min(255, color[1] + 80), min(255, color[2] + 80))
    shape = skin["shape"]
    if shape == "square":
        pygame.draw.rect(surface, color, (x, y, size, size), border_radius=8)
        pygame.draw.rect(surface, light_color, (x, y, size, size), width=2, border_radius=8)
        pygame.draw.rect(surface, light_color, (x + 8, y + 8, size // 3, size // 3), border_radius=3)
    elif shape == "circle":
        cx, cy = x + size // 2, y + size // 2
        pygame.draw.circle(surface, color, (cx, cy), size // 2)
        pygame.draw.circle(surface, light_color, (cx, cy), size // 2, width=2)
        pygame.draw.circle(surface, light_color, (cx - size // 6, cy - size // 6), size // 6)
    elif shape == "triangle":
        points = [(x + size // 2, y), (x, y + size), (x + size, y + size)]
        inner = [(x + size // 2, y + 10), (x + 10, y + size - 6), (x + size - 10, y + size - 6)]
        pygame.draw.polygon(surface, color, points)
        pygame.draw.polygon(surface, light_color, inner, width=2)

def create_enemy():
    return {"x": random.randint(0, 350), "y": random.randint(-250, -50)}

def reset_game():
    player_x = 175
    enemies = [create_enemy()]
    coin = {"x": random.randint(25, 355), "y": random.randint(-1200, -600)}
    return player_x, enemies, coin, 8.0, 0, []

player_x, enemies, coin, enemy_speed, score, trail = reset_game()
player_y = 600
player_size = 50
enemy_size = 50
coin_size = 28
speed = 7

play_button = pygame.Rect(100, 315, 200, 65)
shop_button = pygame.Rect(100, 400, 200, 65)
back_button = pygame.Rect(100, 600, 200, 55)

skin_rects = []
for i in range(9):
    col = i % 3
    row = i // 3
    skin_rects.append(pygame.Rect(35 + col * 115, 130 + row * 145, 100, 125))

game_state = "menu"
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            save_progress(total_coins, best_score, selected_skin, skins)
            running = False

        if game_state == "menu":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if play_button.collidepoint(event.pos):
                    player_x, enemies, coin, enemy_speed, score, trail = reset_game()
                    particles.clear()
                    game_state = "playing"
                elif shop_button.collidepoint(event.pos):
                    game_state = "shop"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                player_x, enemies, coin, enemy_speed, score, trail = reset_game()
                particles.clear()
                game_state = "playing"

        elif game_state == "shop":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    game_state = "menu"
                else:
                    for i, rect in enumerate(skin_rects):
                        if rect.collidepoint(event.pos):
                            skin = skins[i]
                            if skin["owned"]:
                                selected_skin = i
                                save_progress(total_coins, best_score, selected_skin, skins)
                            elif total_coins >= skin["price"]:
                                total_coins -= skin["price"]
                                skin["owned"] = True
                                selected_skin = i
                                save_progress(total_coins, best_score, selected_skin, skins)

        elif game_state == "game_over":
            if event.type == pygame.MOUSEBUTTONDOWN:
                if back_button.collidepoint(event.pos):
                    game_state = "menu"
                else:
                    player_x, enemies, coin, enemy_speed, score, trail = reset_game()
                    particles.clear()
                    game_state = "playing"
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                player_x, enemies, coin, enemy_speed, score, trail = reset_game()
                particles.clear()
                game_state = "playing"

    # Глубокий ночной фон и движение звезд на всех экранах
    screen.fill((10, 14, 24))
    for star in stars:
        star["y"] += star["speed"]
        if star["y"] > 700:
            star["y"] = 0
            star["x"] = random.randint(0, 400)
        brightness = int(80 + star["speed"] * 35)
        pygame.draw.circle(screen, (brightness, brightness, brightness + 30), (int(star["x"]), int(star["y"])), star["size"])

    if game_state == "menu":
        screen.blit(big_font.render("CYBER", True, BLUE), (125, 90))
        screen.blit(big_font.render("DODGE", True, RED), (120, 145))
        screen.blit(font.render(f"Best Score: {best_score}", True, GREEN), (115, 210))
        screen.blit(font.render(f"Coins: {total_coins}", True, GOLD), (145, 245))

        pygame.draw.rect(screen, GREEN, play_button, border_radius=15)
        screen.blit(big_font.render("PLAY", True, (10, 14, 24)), (145, 323))

        pygame.draw.rect(screen, GOLD, shop_button, border_radius=15)
        screen.blit(big_font.render("SHOP", True, (10, 14, 24)), (140, 408))

        screen.blit(small_font.render("Текущий скин:", True, (160, 170, 190)), (145, 505))
        draw_skin(screen, skins[selected_skin], 175, 535, 50)

    elif game_state == "shop":
        screen.blit(big_font.render("SHOP", True, GOLD), (140, 25))
        screen.blit(font.render(f"Coins: {total_coins}", True, (255, 255, 255)), (145, 80))

        for i, skin in enumerate(skins):
            rect = skin_rects[i]
            pygame.draw.rect(screen, (24, 32, 48), rect, border_radius=12)

            if i == selected_skin:
                pygame.draw.rect(screen, (255, 255, 255), rect, width=3, border_radius=12)
            elif skin["owned"]:
                pygame.draw.rect(screen, GREEN, rect, width=2, border_radius=12)

            draw_skin(screen, skin, rect.x + 27, rect.y + 18, 46)

            if i == selected_skin:
                status = small_font.render("ВЫБРАН", True, (255, 255, 255))
            elif skin["owned"]:
                status = small_font.render("КУПЛЕНО", True, GREEN)
            else:
                price_color = GOLD if total_coins >= skin["price"] else (150, 150, 160)
                status = small_font.render(f"{skin['price']} c.", True, price_color)

            screen.blit(status, (rect.x + 18, rect.y + 92))

        pygame.draw.rect(screen, RED, back_button, border_radius=15)
        screen.blit(font.render("BACK TO MENU", True, (255, 255, 255)), (118, 614))

    elif game_state == "playing":
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= speed
        if keys[pygame.K_RIGHT] and player_x < 400 - player_size:
            player_x += speed

        if pygame.mouse.get_pressed()[0]:
            touch_x, touch_y = pygame.mouse.get_pos()
            if touch_x < 200 and player_x > 0:
                player_x -= speed
            elif touch_x >= 200 and player_x < 400 - player_size:
                player_x += speed

        # Обновляем и рисуем шлейф (Trail) за героем
        trail.append((player_x, player_y))
        if len(trail) > 6:
            trail.pop(0)
        for idx, (tx, ty) in enumerate(trail):
            shrink = (6 - idx) * 4
            draw_skin(screen, skins[selected_skin], tx + shrink // 2, ty + shrink // 2, player_size - shrink)

        if score >= 50 and len(enemies) < 2:
            enemies.append(create_enemy())
        if score >= 150 and len(enemies) < 3:
            enemies.append(create_enemy())
        if score >= 300 and len(enemies) < 4:
            enemies.append(create_enemy())

        player_rect = pygame.Rect(player_x, player_y, player_size, player_size)
        draw_skin(screen, skins[selected_skin], player_x, player_y, player_size)

        # Объемная золотая монета с внутренним блеском
        coin["y"] += enemy_speed * 0.85
        if coin["y"] > 700:
            coin["y"] = random.randint(-1800, -900)
            coin["x"] = random.randint(25, 355)

        coin_rect = pygame.Rect(coin["x"], coin["y"], coin_size, coin_size)
        cx, cy = int(coin["x"] + coin_size // 2), int(coin["y"] + coin_size // 2)
        pygame.draw.circle(screen, GOLD, (cx, cy), coin_size // 2)
        pygame.draw.circle(screen, (255, 250, 180), (cx, cy), coin_size // 2 - 4, width=2)

        if player_rect.colliderect(coin_rect):
            spawn_particles(cx, cy, GOLD, count=16)
            total_coins += 1
            coin["y"] = random.randint(-1800, -900)
            coin["x"] = random.randint(25, 355)


        # Объемные вражеские блоки с неоновой рамкой
        for enemy in enemies:
            enemy["y"] += enemy_speed
            if enemy["y"] > 700:
                enemy["y"] = random.randint(-150, -50)
                enemy["x"] = random.randint(0, 400 - enemy_size)
                score += 1
                enemy_speed += 0.15

            enemy_rect = pygame.Rect(enemy["x"], enemy["y"], enemy_size, enemy_size)
            pygame.draw.rect(screen, ENEMY_COLOR, enemy_rect, border_radius=8)
            pygame.draw.rect(screen, (255, 190, 120), enemy_rect, width=2, border_radius=8)

            if player_rect.colliderect(enemy_rect):
                spawn_particles(player_x + 25, player_y + 25, skins[selected_skin]["color"], count=30)
                if score > best_score:
                    best_score = score
                save_progress(total_coins, best_score, selected_skin, skins)
                game_state = "game_over"

        screen.blit(font.render(f"Score: {score}", True, (255, 255, 255)), (15, 15))
        screen.blit(font.render(f"Coins: {total_coins}", True, GOLD), (155, 15))
        screen.blit(font.render(f"Blocks: {len(enemies)}", True, ENEMY_COLOR), (285, 15))

    elif game_state == "game_over":
        screen.blit(big_font.render("GAME OVER", True, RED), (75, 175))
        screen.blit(font.render(f"Счет раунда: {score}", True, (255, 255, 255)), (115, 255))
        screen.blit(font.render(f"Рекорд: {best_score}", True, GREEN), (135, 295))
        screen.blit(font.render(f"Всего монет: {total_coins}", True, GOLD), (110, 335))
        screen.blit(font.render("Кликни выше для рестарта", True, BLUE), (60, 415))

        pygame.draw.rect(screen, GOLD, back_button, border_radius=15)
        screen.blit(font.render("MENU / SHOP", True, (10, 14, 24)), (130, 614))

    # Отрисовка и физика всех активных частиц (искр)
    for p in particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1
        if p["life"] <= 0:
            particles.remove(p)
        else:
            pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), max(1, p["life"] // 6))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
