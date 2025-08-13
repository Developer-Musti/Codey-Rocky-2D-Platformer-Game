import codey
import time
import random

W, H = 16, 8

GRAVITY = 1
JUMP_POWER = -3

difficulties = [
    {"name": "Kolay", "speed": 0.3, "obstacle_rate": 0.15, "fall_rate": 0.05},
    {"name": "Normal", "speed": 0.25, "obstacle_rate": 0.2, "fall_rate": 0.1},
    {"name": "Zor", "speed": 0.18, "obstacle_rate": 0.3, "fall_rate": 0.15},
    {"name": "Maksimum", "speed": 0.12, "obstacle_rate": 0.4, "fall_rate": 0.2}
]

def display_text_center(text):
    codey.display.clear()
    start_x = (W - len(text)) // 2
    for i, ch in enumerate(text):
        codey.display.set_pixel(start_x + i, H // 2, True)

def choose_difficulty():
    index = 0
    while True:
        display_text_center(difficulties[index]["name"])
        time.sleep(0.1)
        if codey.button_a.is_pressed():
            index = (index - 1) % len(difficulties)
            time.sleep(0.2)
        if codey.button_b.is_pressed():
            index = (index + 1) % len(difficulties)
            time.sleep(0.2)
        if codey.button_c.is_pressed():
            return difficulties[index]

def display_score(score):
    codey.display.clear()
    score_str = str(score)
    start_x = (W - len(score_str)) // 2
    for i, ch in enumerate(score_str):
        codey.display.set_pixel(start_x + i, H // 2, True)

def game(settings):
    player_x = 2
    player_y = H - 2
    player_vy = 0
    on_ground = True
    platform = [1] * W
    obstacles = [0] * W
    coins = [0] * W
    falling = []
    score = 0
    speed = settings["speed"]
    obstacle_rate = settings["obstacle_rate"]
    fall_rate = settings["fall_rate"]
    last_move = time.ticks_ms()
    lives = 3
    running = True

    def draw():
        codey.display.clear()
        for i in range(lives):
            codey.display.set_pixel(i, 0, True)
        for x in range(W):
            if platform[x] == 1:
                codey.display.set_pixel(x, H - 1, True)
            if obstacles[x] == 1:
                codey.display.set_pixel(x, H - 2, True)
            if coins[x] == 1:
                codey.display.set_pixel(x, H - 3, True)
        for (fx, fy) in falling:
            if 0 <= fx < W and 0 <= fy < H:
                codey.display.set_pixel(fx, fy, True)
        codey.display.set_pixel(player_x, player_y, True)

    def shift_world():
        for i in range(W - 1):
            platform[i] = platform[i + 1]
            obstacles[i] = obstacles[i + 1]
            coins[i] = coins[i + 1]
        if random.random() < 0.15:
            platform[W - 1] = 0
            obstacles[W - 1] = 0
            coins[W - 1] = 0
        else:
            platform[W - 1] = 1
            obstacles[W - 1] = 1 if random.random() < obstacle_rate else 0
            coins[W - 1] = 1 if random.random() < 0.1 else 0

    def update_falling():
        new_falling = []
        for (fx, fy) in falling:
            fy += 1
            if fy < H:
                new_falling.append((fx, fy))
        return new_falling

    def spawn_falling():
        if random.random() < fall_rate:
            falling.append((W - 1, 0))

    def lose_life():
        nonlocal lives, player_x, player_y, player_vy, on_ground, falling
        lives -= 1
        codey.speaker.play_melody("sad")
        if lives > 0:
            player_x = 2
            player_y = H - 2
            player_vy = 0
            on_ground = True
            falling = []
        else:
            return False
        return True

    while running:
        if codey.button_a.is_pressed():
            player_x = max(0, player_x - 1)
        if codey.button_b.is_pressed():
            player_x = min(W - 1, player_x + 1)
        if codey.button_c.is_pressed() and on_ground:
            player_vy = JUMP_POWER
            on_ground = False
            codey.speaker.play_note("C5", 0.2)

        player_vy += GRAVITY
        player_y += player_vy

        if player_y >= H - 2 and platform[player_x] == 1:
            player_y = H - 2
            player_vy = 0
            on_ground = True
        elif player_y >= H - 1:
            if not lose_life():
                running = False

        if player_y == H - 2 and obstacles[player_x] == 1:
            if not lose_life():
                running = False

        for (fx, fy) in falling:
            if fx == player_x and fy == player_y:
                if not lose_life():
                    running = False

        if coins[player_x] == 1 and player_y <= H - 3:
            coins[player_x] = 0
            score += 5
            codey.speaker.play_note("E5", 0.1)

        now = time.ticks_ms()
        if time.ticks_diff(now, last_move) > int(speed * 1000):
            last_move = now
            shift_world()
            spawn_falling()
            falling = update_falling()
            score += 1
            if score % 10 == 0:
                speed = max(0.05, speed - 0.005)

        draw()
        time.sleep(0.05)

    while True:
        display_score(score)
        if codey.button_c.is_pressed():
            return

while True:
    settings = choose_difficulty()
    game(settings)
