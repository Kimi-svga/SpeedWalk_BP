import pygame
import random
import sys

pygame.init()

CELL = 20
COLS, ROWS = 30, 20
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 24)

BLACK = (15, 15, 15)
GREEN = (0, 200, 80)
DARK_GREEN = (0, 140, 60)
RED = (220, 50, 50)
WHITE = (240, 240, 240)
GRAY = (40, 40, 40)


def draw_grid():
    for x in range(0, WIDTH, CELL):
        pygame.draw.line(screen, GRAY, (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, CELL):
        pygame.draw.line(screen, GRAY, (0, y), (WIDTH, y))


def random_food(snake):
    while True:
        pos = (random.randrange(COLS), random.randrange(ROWS))
        if pos not in snake:
            return pos


def game_over(score):
    while True:
        screen.fill(BLACK)
        text1 = font.render(f"Game Over! Score: {score}", True, WHITE)
        text2 = font.render("Press R to restart or Q to quit", True, WHITE)
        screen.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 30))
        screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 + 10))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    return
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()


def main():
    while True:
        snake = [(COLS // 2, ROWS // 2)]
        direction = (1, 0)
        pending_direction = direction
        food = random_food(snake)
        score = 0
        speed = 10
        move_timer = 0

        running = True
        while running:
            dt = clock.tick(60)
            move_timer += dt
            move_interval = 1000 // speed

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, 1):
                        pending_direction = (0, -1)
                    elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -1):
                        pending_direction = (0, 1)
                    elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (1, 0):
                        pending_direction = (-1, 0)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-1, 0):
                        pending_direction = (1, 0)

            if move_timer >= move_interval:
                move_timer = 0
                direction = pending_direction
                head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

                if (head[0] < 0 or head[0] >= COLS or
                        head[1] < 0 or head[1] >= ROWS or
                        head in snake):
                    running = False
                    break

                snake.insert(0, head)

                if head == food:
                    score += 1
                    speed = min(25, 10 + score // 3)
                    food = random_food(snake)
                else:
                    snake.pop()

            screen.fill(BLACK)
            draw_grid()

            pygame.draw.rect(screen, RED,
                             (food[0] * CELL + 2, food[1] * CELL + 2, CELL - 4, CELL - 4),
                             border_radius=5)

            for i, segment in enumerate(snake):
                color = GREEN if i == 0 else DARK_GREEN
                pygame.draw.rect(screen, color,
                                 (segment[0] * CELL + 1, segment[1] * CELL + 1,
                                  CELL - 2, CELL - 2),
                                 border_radius=4)

            score_text = font.render(f"Score: {score}", True, WHITE)
            screen.blit(score_text, (10, 10))

            pygame.display.flip()

        game_over(score)


if __name__ == "__main__":
    main()
