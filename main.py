import pygame
import random
import math
import sys

pygame.init()

# ==================== CÀI ĐẶT ====================
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
CYAN = (0, 255, 255)

GRAVITY = 0.08
PLAYER_SPEED = 10
ASTEROID_SPEED = 4
CRYSTAL_SPEED = 5
OXYGEN_SPEED = 5
SHIELD_RADIUS = 100
SHIELD_DURATION = 60

# ==================== CÁC CLASS ====================

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        try:
            self.image = pygame.image.load('astronaut.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (150, 150))  # Tăng từ 100→150
        except:
            self.image = pygame.Surface((150, 150))
            self.image.fill(CYAN)
        self.rect = self.image.get_rect(center=(120, SCREEN_HEIGHT // 2))
        self.vel_y = 0
        self.shield_active = False
        self.shield_timer = 0

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            self.vel_y -= 0.6
        if keys[pygame.K_DOWN]:
            self.vel_y += 0.6
        if keys[pygame.K_LEFT]:
            self.rect.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            self.rect.x += PLAYER_SPEED

        self.vel_y += GRAVITY
        self.rect.y += self.vel_y

        # Giới hạn trong màn hình
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel_y = 0
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT
            self.vel_y = 0

        # Shield (Shift)
        if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
            if not self.shield_active:
                self.shield_active = True
                self.shield_timer = SHIELD_DURATION
        if self.shield_active:
            self.shield_timer -= 1
            if self.shield_timer <= 0:
                self.shield_active = False


class Asteroid(pygame.sprite.Sprite):
    def __init__(self, level):
        super().__init__()
        sizes = [64, 96, 128]  # Tăng từ [32,48,64]
        self.size = random.choice(sizes)
        imgs = ['brown_asteroid.png', 'purple_asteroid.png', 'green_asteroid.png']
        try:
            self.image = pygame.image.load(random.choice(imgs)).convert_alpha()
            self.image = pygame.transform.scale(self.image, (self.size, self.size))
        except:
            self.image = pygame.Surface((self.size, self.size))
            self.image.fill((139, 69, 19))
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(0, 120)
        self.rect.y = random.randint(0, SCREEN_HEIGHT - self.size)

        base_speed = ASTEROID_SPEED + (level - 1) * 0.8
        self.speed_x = -base_speed - random.randint(0, 2)
        self.speed_y = 0
        if level >= 4:
            self.speed_y = random.choice([-1.2, 1.2]) * random.randint(2, 4)
        if level == 5 and random.random() < 0.6:
            self.rect.x = random.randint(0, SCREEN_WIDTH)
            self.rect.y = -self.size
            self.speed_x = random.uniform(-1.5, 1.5)
            self.speed_y = base_speed + random.randint(3, 6)

    def update(self):
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y
        if self.rect.right < 0 or self.rect.top > SCREEN_HEIGHT or self.rect.bottom < 0:
            self.kill()


class Crystal(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        imgs = ['blue_crystal.png', 'yellow_crystal.png', 'purple_crystal.png', 'red_crystal.png']
        selected_img = random.choice(imgs)
        try:
            original = pygame.image.load(selected_img).convert_alpha()
            self.image = pygame.transform.scale(original, (128, 128))  # Tăng mạnh lên 128×128
            print(f"Crystal loaded successfully: {selected_img} → scaled to 128x128")  # Debug: in ra console nếu load OK
        except Exception as e:
            print(f"Crystal load FAILED: {selected_img} | Error: {e}")  # Debug: báo lỗi nếu không load được
            self.image = pygame.Surface((128, 128))
            self.image.fill((0, 255, 255))
            pygame.draw.circle(self.image, (255, 255, 255), (64, 64), 50)  # Vẽ vòng tròn fallback để dễ thấy

        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(0, 150)  # Tăng khoảng cách spawn để crystal lớn không bị cắt ngay
        self.rect.y = random.randint(100, SCREEN_HEIGHT - 100)  # Tránh sát biên trên/dưới
        self.speed = -4

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0:
            self.kill()


class Oxygen(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        try:
            self.image = pygame.image.load('oxygen.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (80, 80))  # Tăng từ 40→80
        except:
            self.image = pygame.Surface((80, 80))
            self.image.fill(CYAN)
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(0, 120)
        self.rect.y = random.randint(50, SCREEN_HEIGHT - 50)
        self.speed = -OXYGEN_SPEED

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0:
            self.kill()


class SpaceGoo(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        try:
            self.image = pygame.image.load('space_goo.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (96, 96))  # Tăng từ 48→96
        except:
            self.image = pygame.Surface((96, 96))
            self.image.fill((255, 255, 0))
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(80, 180)
        self.rect.y = random.randint(80, SCREEN_HEIGHT - 80)
        self.speed = -4

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0:
            self.kill()


class BlackHole(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (20, 20, 40), (30, 30), 28)
        pygame.draw.circle(self.image, (0, 100, 255), (30, 30), 28, 4)
        self.rect = self.image.get_rect()
        self.rect.x = SCREEN_WIDTH + random.randint(100, 250)
        self.rect.y = random.randint(80, SCREEN_HEIGHT - 80)
        self.speed = -2.2

    def update(self):
        self.rect.x += self.speed
        if self.rect.right < 0:
            self.kill()


class Particle(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((6, 6))
        self.image.fill((200, 200, 200))
        self.rect = self.image.get_rect(center=(x, y))
        self.vx = random.uniform(-4, 4)
        self.vy = random.uniform(-4, 4)
        self.life = 25

    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.life -= 1
        if self.life <= 0:
            self.kill()


class Star:
    def __init__(self):
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        self.size = random.randint(1, 3)
        self.brightness = random.randint(120, 255)
        self.speed = random.uniform(0.02, 0.08)

    def update(self):
        self.brightness += self.speed
        if self.brightness > 255 or self.brightness < 120:
            self.speed *= -1

    def draw(self, screen):
        c = int(self.brightness)
        pygame.draw.circle(screen, (c, c, c), (self.x, self.y), self.size)


# ==================== HÀM RESET GAME ====================
def reset_game():
    global player, all_sprites, asteroids, crystals, oxygens, black_holes, goos, particles
    global level, score, time_left, asteroid_spawn_rate, crystal_spawn_rate, oxygen_spawn_rate, black_hole_spawn_rate

    player = Player()
    all_sprites.empty()
    asteroids.empty()
    crystals.empty()
    oxygens.empty()
    black_holes.empty()
    goos.empty()
    particles.empty()
    all_sprites.add(player)

    level = 1
    score = 0
    time_left = 60 * FPS
    asteroid_spawn_rate = 90
    crystal_spawn_rate = 140
    oxygen_spawn_rate = 280
    black_hole_spawn_rate = 220


# ==================== HÀM CHÍNH ====================
def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("COSMIC EXPLORER - Thợ Săn Sao Băng")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 36)
    big_font = pygame.font.SysFont("consolas", 60)

    # Nền và sao
    try:
        background = pygame.image.load('space_background.png').convert()
        background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except:
        background = None

    stars = [Star() for _ in range(120)]

    # Khai báo global
    global player, level, score, time_left
    global asteroid_spawn_rate, crystal_spawn_rate, oxygen_spawn_rate, black_hole_spawn_rate
    global all_sprites, asteroids, crystals, oxygens, black_holes, goos, particles

    all_sprites = pygame.sprite.Group()
    asteroids = pygame.sprite.Group()
    crystals = pygame.sprite.Group()
    oxygens = pygame.sprite.Group()
    black_holes = pygame.sprite.Group()
    goos = pygame.sprite.Group()
    particles = pygame.sprite.Group()

    reset_game()
    running = True
    game_over = False
    high_score = 0

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        keys = pygame.key.get_pressed()

        if not game_over:
            # Spawn vật thể
            if random.randint(1, max(20, asteroid_spawn_rate // level)) == 1:
                ast = Asteroid(level)
                all_sprites.add(ast)
                asteroids.add(ast)

            if random.randint(1, crystal_spawn_rate) == 1:
                cr = Crystal()
                all_sprites.add(cr)
                crystals.add(cr)

            if random.randint(1, oxygen_spawn_rate) == 1:
                ox = Oxygen()
                all_sprites.add(ox)
                oxygens.add(ox)

            if level >= 2 and random.randint(1, black_hole_spawn_rate) == 1:
                bh = BlackHole()
                all_sprites.add(bh)
                black_holes.add(bh)

            if level >= 3 and random.randint(1, 420) == 1:
                goo = SpaceGoo()
                all_sprites.add(goo)
                goos.add(goo)

            # Update
            all_sprites.update()
            for s in stars:
                s.update()

            # Hút của Black Hole
            for bh in black_holes:
                dx = bh.rect.centerx - player.rect.centerx
                dy = bh.rect.centery - player.rect.centery
                dist = math.hypot(dx, dy)
                if 20 < dist < 180:
                    force = 8 / dist
                    player.rect.x += force * dx
                    player.rect.y += force * dy

            # Va chạm
            for _ in pygame.sprite.spritecollide(player, crystals, True):
                score += 10

            for _ in pygame.sprite.spritecollide(player, oxygens, True):
                time_left += 12 * FPS

            for _ in pygame.sprite.spritecollide(player, goos, True):
                player.shield_active = True
                player.shield_timer = SHIELD_DURATION * 2
                score += 50

            for ast in pygame.sprite.spritecollide(player, asteroids, False):
                if player.shield_active:
                    for _ in range(14):
                        p = Particle(ast.rect.centerx, ast.rect.centery)
                        all_sprites.add(p)
                        particles.add(p)
                    ast.kill()
                else:
                    game_over = True

            time_left -= 1
            if time_left <= 0:
                game_over = True

            # Lên level
            if score > level * 40:
                level += 1
                if level > 5:
                    level = 5

        # Vẽ
        if background:
            screen.blit(background, (0, 0))
        else:
            screen.fill(BLACK)

        for s in stars:
            s.draw(screen)

        all_sprites.draw(screen)

        if player.shield_active:
            pygame.draw.circle(screen, CYAN, player.rect.center, SHIELD_RADIUS, 3)

        if level >= 3:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.fill(RED)
            overlay.set_alpha(40)
            screen.blit(overlay, (0, 0))

        # HUD
        screen.blit(font.render(f"Score: {score}", True, WHITE), (15, 15))
        screen.blit(font.render(f"Level: {level}", True, WHITE), (15, 55))
        screen.blit(font.render(f"Time: {time_left // FPS}", True, WHITE), (15, 95))

        if game_over:
            high_score = max(high_score, score)
            try:
                pod = pygame.image.load('destroyed_pod.png').convert_alpha()
                pod = pygame.transform.scale(pod, (600, 375))  # Tăng từ 400x250
                screen.blit(pod, (100, 100))  # Điều chỉnh vị trí để căn giữa đẹp hơn
            except:
                pass

            screen.blit(big_font.render("GAME OVER", True, RED), (180, 220))
            screen.blit(font.render(f"Score: {score}   High: {high_score}", True, WHITE), (220, 320))
            screen.blit(font.render("Nhấn R để chơi lại", True, WHITE), (260, 380))

            if keys[pygame.K_r]:
                reset_game()
                game_over = False

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()