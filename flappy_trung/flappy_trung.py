import pygame
import random
import sys

pygame.init()

SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700
FPS = 60
GRAVITY = 0.5
FLAP_STRENGTH = -9
PIPE_WIDTH = 80
PIPE_GAP = 200
PIPE_SPEED = 4
PIPE_FREQUENCY = 1500

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
DARK_GREEN = (0, 150, 0)
BLUE = (135, 206, 235)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BROWN = (139, 69, 19)
GREY = (200, 200, 200)
RED = (255, 50, 50)
GROUND_COLOR = (222, 203, 164)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Trung")
clock = pygame.time.Clock()
font_large = pygame.font.SysFont("Arial", 60, bold=True)
font_medium = pygame.font.SysFont("Arial", 30, bold=True)
font_small = pygame.font.SysFont("Arial", 20)

class Bird:
    def __init__(self):
        self.x = 150
        self.y = SCREEN_HEIGHT // 2
        self.vel_y = 0
        self.width = 40
        self.height = 30
        self.angle = 0

    def flap(self):
        self.vel_y = FLAP_STRENGTH

    def update(self):
        self.vel_y += GRAVITY
        self.y += self.vel_y
        if self.vel_y < 0:
            self.angle = min(30, self.angle + 5)
        else:
            self.angle = max(-90, self.angle - 5)

    def draw(self, surface):
        bird_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        body_color = ORANGE
        wing_color = (255, 140, 0)
        pygame.draw.ellipse(bird_surf, body_color, (0, 0, self.width, self.height))
        pygame.draw.ellipse(bird_surf, wing_color, (5, 5, 15, 10))
        pygame.draw.ellipse(bird_surf, wing_color, (20, 5, 15, 10))
        eye = pygame.Surface((8, 8), pygame.SRCALPHA)
        pygame.draw.circle(eye, BLACK, (4, 4), 4)
        pygame.draw.circle(eye, WHITE, (2, 2), 2)
        bird_surf.blit(eye, (25, 5))
        beak = pygame.Surface((10, 6), pygame.SRCALPHA)
        pygame.draw.polygon(beak, (255, 200, 0), [(0, 0), (10, 3), (0, 6)])
        bird_surf.blit(beak, (30, 12))
        rotated = pygame.transform.rotate(bird_surf, self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        surface.blit(rotated, rect)

    def get_mask(self):
        mask_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.ellipse(mask_surf, (255, 255, 255), (0, 0, self.width, self.height))
        return pygame.mask.from_surface(mask_surf)

    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height // 2, self.width, self.height)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = PIPE_WIDTH
        self.gap = PIPE_GAP
        self.top_height = random.randint(100, SCREEN_HEIGHT - GROUND_HEIGHT - self.gap - 100)
        self.bottom_y = self.top_height + self.gap
        self.passed = False

    def update(self):
        self.x -= PIPE_SPEED

    def draw(self, surface):
        top_rect = pygame.Rect(self.x, 0, self.width, self.top_height)
        bottom_rect = pygame.Rect(self.x, self.bottom_y, self.width, SCREEN_HEIGHT - self.bottom_y)
        for rect, flip_y in [(top_rect, True), (bottom_rect, False)]:
            pipe_surf = pygame.Surface((self.width, rect.height), pygame.SRCALPHA)
            pygame.draw.rect(pipe_surf, GREEN, (0, 0, self.width, rect.height))
            pygame.draw.rect(pipe_surf, DARK_GREEN, (0, 0, self.width, rect.height), 3)
            cap_h = 20
            cap_w = self.width + 12
            cap_x = -6
            if flip_y:
                cap_rect = pygame.Rect(cap_x, 0, cap_w, cap_h)
            else:
                cap_rect = pygame.Rect(cap_x, rect.height - cap_h, cap_w, cap_h)
            pygame.draw.rect(pipe_surf, GREEN, cap_rect)
            pygame.draw.rect(pipe_surf, DARK_GREEN, cap_rect, 3)
            surface.blit(pipe_surf, (self.x, 0))

    def get_rects(self):
        return (
            pygame.Rect(self.x, 0, self.width, self.top_height),
            pygame.Rect(self.x, self.bottom_y, self.width, SCREEN_HEIGHT - self.bottom_y)
        )

    def offscreen(self):
        return self.x + self.width < 0

GROUND_HEIGHT = 100

class Ground:
    def __init__(self):
        self.x1 = 0
        self.x2 = SCREEN_WIDTH
        self.height = GROUND_HEIGHT
        self.y = SCREEN_HEIGHT - self.height

    def update(self):
        self.x1 -= PIPE_SPEED
        self.x2 -= PIPE_SPEED
        if self.x1 + SCREEN_WIDTH <= 0:
            self.x1 = self.x2 + SCREEN_WIDTH
        if self.x2 + SCREEN_WIDTH <= 0:
            self.x2 = self.x1 + SCREEN_WIDTH

    def draw(self, surface):
        for x in [self.x1, self.x2]:
            pygame.draw.rect(surface, GROUND_COLOR, (x, self.y, SCREEN_WIDTH, self.height))
            pygame.draw.rect(surface, BROWN, (x, self.y, SCREEN_WIDTH, 5))
            for i in range(0, SCREEN_WIDTH, 30):
                pygame.draw.line(surface, BROWN, (x + i, self.y + 10), (x + i + 15, self.y + 10), 1)

def check_collision(bird, pipes):
    bird_rect = bird.get_rect()
    if bird_rect.top <= 0 or bird_rect.bottom >= SCREEN_HEIGHT - GROUND_HEIGHT:
        return True
    for pipe in pipes:
        for pipe_rect in pipe.get_rects():
            if bird_rect.colliderect(pipe_rect):
                return True
    return False

def draw_background(surface):
    sky = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for i in range(SCREEN_HEIGHT):
        r = 135 + i * 0.05
        g = 206 + i * 0.02
        b = 235 - i * 0.1
        pygame.draw.line(sky, (min(255, int(r)), min(255, int(g)), max(0, int(b))), (0, i), (SCREEN_WIDTH, i))
    surface.blit(sky, (0, 0))
    cloud_y = 80
    for cx in [50, 200, 350, 450]:
        pygame.draw.ellipse(surface, WHITE, (cx, cloud_y, 60, 25))
        pygame.draw.ellipse(surface, WHITE, (cx + 20, cloud_y - 5, 40, 20))
    cloud_y = 150
    for cx in [100, 300]:
        pygame.draw.ellipse(surface, WHITE, (cx, cloud_y, 50, 20))
        pygame.draw.ellipse(surface, WHITE, (cx + 15, cloud_y - 3, 35, 15))

def reset_game():
    bird = Bird()
    pipes = []
    ground = Ground()
    score = 0
    return bird, pipes, ground, score

def game_loop():
    bird, pipes, ground, score = reset_game()
    last_pipe = pygame.time.get_ticks()
    running = True
    game_over = False

    while running:
        dt = clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE or event.key == pygame.K_UP:
                    if game_over:
                        bird, pipes, ground, score = reset_game()
                        game_over = False
                        last_pipe = pygame.time.get_ticks()
                    else:
                        bird.flap()
                if event.key == pygame.K_ESCAPE:
                    running = False
                    return False

        if not game_over:
            bird.update()

            now = pygame.time.get_ticks()
            if now - last_pipe > PIPE_FREQUENCY:
                pipes.append(Pipe(SCREEN_WIDTH))
                last_pipe = now

            for pipe in pipes[:]:
                pipe.update()
                if pipe.offscreen():
                    pipes.remove(pipe)

            ground.update()

            for pipe in pipes:
                if not pipe.passed and pipe.x + pipe.width < bird.x:
                    pipe.passed = True
                    score += 1

            if check_collision(bird, pipes):
                game_over = True

        draw_background(screen)

        for pipe in pipes:
            pipe.draw(screen)

        ground.draw(screen)
        bird.draw(screen)

        score_text = font_large.render(str(score), True, WHITE)
        score_shadow = font_large.render(str(score), True, BLACK)
        screen.blit(score_shadow, (SCREEN_WIDTH // 2 - score_text.get_width() // 2 + 2, 52))
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 50))

        title_text = font_medium.render("Flappy Trung", True, WHITE)
        title_shadow = font_medium.render("Flappy Trung", True, BLACK)
        screen.blit(title_shadow, (12, 12))
        screen.blit(title_text, (10, 10))

        if game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 128))
            screen.blit(overlay, (0, 0))

            go_text = font_large.render("GAME OVER", True, RED)
            screen.blit(go_text, (SCREEN_WIDTH // 2 - go_text.get_width() // 2, SCREEN_HEIGHT // 2 - 60))

            restart_text = font_small.render("Press SPACE to restart | ESC to quit", True, WHITE)
            screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

        pygame.display.flip()

    return True

def main():
    running = True
    while running:
        running = game_loop()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
