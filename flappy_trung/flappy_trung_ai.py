import pygame
import random
import sys
import os
import neat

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
RED = (255, 50, 50)
GROUND_COLOR = (222, 203, 164)

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Trung - NEAT AI")
clock = pygame.time.Clock()
font_large = pygame.font.SysFont("Arial", 60, bold=True)
font_medium = pygame.font.SysFont("Arial", 30, bold=True)
font_small = pygame.font.SysFont("Arial", 20)

GROUND_HEIGHT = 100

gen = 0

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

    def draw(self, surface, color=ORANGE):
        bird_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        wing_color = (min(255, color[0] + 50), min(255, color[1] + 50), min(255, color[2] + 50))
        pygame.draw.ellipse(bird_surf, color, (0, 0, self.width, self.height))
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

def draw_background(surface):
    for i in range(SCREEN_HEIGHT):
        r = 135 + i * 0.05
        g = 206 + i * 0.02
        b = 235 - i * 0.1
        pygame.draw.line(surface, (min(255, int(r)), min(255, int(g)), max(0, int(b))), (0, i), (SCREEN_WIDTH, i))
    for cx in [50, 200, 350, 450]:
        pygame.draw.ellipse(surface, WHITE, (cx, 80, 60, 25))
        pygame.draw.ellipse(surface, WHITE, (cx + 20, 75, 40, 20))
    for cx in [100, 300]:
        pygame.draw.ellipse(surface, WHITE, (cx, 150, 50, 20))
        pygame.draw.ellipse(surface, WHITE, (cx + 15, 147, 35, 15))

def check_collision(bird, pipes):
    bird_rect = bird.get_rect()
    if bird_rect.top <= 0 or bird_rect.bottom >= SCREEN_HEIGHT - GROUND_HEIGHT:
        return True
    for pipe in pipes:
        for pipe_rect in pipe.get_rects():
            if bird_rect.colliderect(pipe_rect):
                return True
    return False

def eval_genomes(genomes, config):
    global gen
    gen += 1

    nets = []
    birds = []
    ge = []

    for _, genome in genomes:
        net = neat.nn.FeedForwardNetwork.create(genome, config)
        nets.append(net)
        birds.append(Bird())
        genome.fitness = 0
        ge.append(genome)

    pipes = [Pipe(SCREEN_WIDTH + 100)]
    ground = Ground()
    score = 0
    last_pipe = pygame.time.get_ticks()
    running = True

    while running and len(birds) > 0:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        now = pygame.time.get_ticks()
        pipe_ind = 0
        if len(birds) > 0:
            if len(pipes) > 1 and birds[0].x > pipes[0].x + pipes[0].width:
                pipe_ind = 1

        for i, bird in enumerate(birds[:]):
            bird.update()
            ge[i].fitness += 0.1

            if len(pipes) > 0:
                gap_center = pipes[pipe_ind].top_height + pipes[pipe_ind].gap // 2
                dist_to_pipe = pipes[pipe_ind].x - bird.x
                output = nets[i].activate((
                    bird.y,
                    gap_center,
                    dist_to_pipe,
                    bird.vel_y,
                    pipes[pipe_ind].top_height,
                ))
                if output[0] > 0.5:
                    bird.flap()

        add_pipe = False
        for pipe in pipes[:]:
            pipe.update()
            if pipe.offscreen():
                pipes.remove(pipe)
                add_pipe = True

        if add_pipe:
            pipes.append(Pipe(SCREEN_WIDTH + 100))

        ground.update()

        for i, bird in enumerate(birds[:]):
            for pipe in pipes:
                if not pipe.passed and pipe.x + pipe.width < bird.x:
                    pipe.passed = True
                    ge[i].fitness += 5
                    score += 1
                    break

            if check_collision(bird, pipes):
                ge[i].fitness -= 1
                nets.pop(i)
                birds.pop(i)
                ge.pop(i)

        draw_background(screen)
        for pipe in pipes:
            pipe.draw(screen)
        ground.draw(screen)

        colors = [
            ORANGE, (255, 100, 100), (100, 255, 100), (100, 100, 255),
            (255, 255, 100), (255, 100, 255), (100, 255, 255)
        ]
        for i, bird in enumerate(birds):
            bird.draw(screen, colors[i % len(colors)])

        score_text = font_large.render(str(score), True, WHITE)
        screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 50))

        gen_text = font_small.render(f"Gen: {gen} | Alive: {len(birds)}", True, WHITE)
        screen.blit(gen_text, (10, 10))

        if score >= 100:
            running = False

        pygame.display.flip()
        clock.tick(FPS)

def run_neat():
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config_feedforward.txt")
    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_path
    )

    population = neat.Population(config)
    population.add_reporter(neat.StdOutReporter(True))
    population.add_reporter(neat.StatisticsReporter())
    winner = population.run(eval_genomes, 50)
    print(f"\nBest genome:\n{winner}")
    return winner

if __name__ == "__main__":
    run_neat()
    pygame.quit()
    sys.exit()
