import pygame
import math
import sys
import random

# --- Global Constants ---
WIDTH, HEIGHT = 800, 600
FPS = 60

# Define neon-style colors
WHITE       = (255, 255, 255)
BLACK       = (0, 0, 0)
GRAY        = (180, 180, 180)
DARKGREEN   = (0, 255, 100)   # neon green head
LIGHTGREEN  = (0, 200, 80)    # neon green body
BLUE        = (0, 200, 255)   # neon cyan for food
BONUS_COLOR = (255, 20, 147)  # hot pink bonus
RED         = (255, 70, 70)   # bright red obstacles
YELLOW      = (255, 255, 0)   # yellow text highlights
PURPLE      = (200, 0, 255)   # title purple

# --- Background Class ---
class Background:
    def __init__(self, width, height, star_count=120):
        self.width = width
        self.height = height
        self.stars = []
        for _ in range(star_count):
            x = random.randint(0, width)
            y = random.randint(0, height)
            radius = random.randint(1, 3)
            speed = random.uniform(0.2, 0.7)
            self.stars.append([x, y, radius, speed])
    
    def update(self):
        for star in self.stars:
            star[1] += star[3]
            if star[1] > self.height:
                star[1] = 0
                star[0] = random.randint(0, self.width)
    
    def draw(self, surface):
        surface.fill(BLACK)
        for star in self.stars:
            pygame.draw.circle(surface, PURPLE, (int(star[0]), int(star[1])), star[2])

# --- Obstacle Class ---
class Obstacle:
    def __init__(self, x, y, size, speed, rotation_speed):
        self.x = x
        self.y = y
        self.size = size
        self.speed = speed
        self.rotation_speed = rotation_speed
        self.angle = 0

    def update(self):
        self.y += self.speed
        self.angle += self.rotation_speed

    def draw(self, surface):
        half = self.size / 2
        base_points = [(-half, -half), (half, -half), (half, half), (-half, half)]
        points = []
        for px, py in base_points:
            rx = px * math.cos(self.angle) - py * math.sin(self.angle)
            ry = px * math.sin(self.angle) + py * math.cos(self.angle)
            points.append((self.x + rx, self.y + ry))
        pygame.draw.polygon(surface, RED, points)
        pygame.draw.polygon(surface, WHITE, points, 2)
        pygame.draw.circle(surface, YELLOW, (int(self.x), int(self.y)), int(self.size * 0.15))

    def collision_radius(self):
        return self.size / 2

# --- Snake Class ---
class Snake:
    def __init__(self, pos, num_segments, base_speed, segment_length):
        self.segments = [[pos[0], pos[1]] for _ in range(num_segments)]
        self.speed = base_speed
        self.base_speed = base_speed
        self.segment_length = segment_length
        self.color_head = DARKGREEN
        self.color_body = LIGHTGREEN

    def update(self, target):
        head = self.segments[0]
        dx = target[0] - head[0]
        dy = target[1] - head[1]
        dist = math.hypot(dx, dy)
        if dist != 0:
            vx = self.speed * dx / dist
            vy = self.speed * dy / dist
        else:
            vx, vy = 0, 0
        head[0] += vx
        head[1] += vy

        for i in range(1, len(self.segments)):
            prev = self.segments[i - 1]
            curr = self.segments[i]
            dx = prev[0] - curr[0]
            dy = prev[1] - curr[1]
            d = math.hypot(dx, dy)
            if d > self.segment_length:
                move_amount = d - self.segment_length
                nx = dx / d if d != 0 else 0
                ny = dy / d if d != 0 else 0
                curr[0] += nx * move_amount
                curr[1] += ny * move_amount

    def draw(self, surface):
        head = self.segments[0]
        head_radius = self.segment_length
        pygame.draw.circle(surface, self.color_head, (int(head[0]), int(head[1])), head_radius)
        pygame.draw.circle(surface, BLACK, (int(head[0]), int(head[1])), head_radius, 2)

        if len(self.segments) > 1:
            dx = head[0] - self.segments[1][0]
            dy = head[1] - self.segments[1][1]
            angle = math.atan2(dy, dx)
        else:
            angle = 0

        eye_offset = head_radius // 2
        eye_radius = head_radius // 4
        left_eye = (int(head[0] + math.cos(angle + math.radians(30)) * eye_offset),
                    int(head[1] + math.sin(angle + math.radians(30)) * eye_offset))
        right_eye = (int(head[0] + math.cos(angle - math.radians(30)) * eye_offset),
                     int(head[1] + math.sin(angle - math.radians(30)) * eye_offset))
        pygame.draw.circle(surface, WHITE, left_eye, eye_radius)
        pygame.draw.circle(surface, WHITE, right_eye, eye_radius)
        pygame.draw.circle(surface, BLACK, left_eye, eye_radius // 2)
        pygame.draw.circle(surface, BLACK, right_eye, eye_radius // 2)

        tongue_length = head_radius
        tongue_start = (int(head[0] + math.cos(angle) * (head_radius - 2)),
                        int(head[1] + math.sin(angle) * (head_radius - 2)))
        tongue_end = (int(tongue_start[0] + math.cos(angle) * tongue_length * 0.6),
                      int(tongue_start[1] + math.sin(angle) * tongue_length * 0.6))
        pygame.draw.line(surface, RED, tongue_start, tongue_end, 3)

        for segment in self.segments[1:]:
            pygame.draw.circle(surface, self.color_body, (int(segment[0]), int(segment[1])), head_radius - 2)
            pygame.draw.circle(surface, BLACK, (int(segment[0]), int(segment[1])), head_radius - 2, 1)
            highlight_pos = (int(segment[0] - head_radius // 3), int(segment[1] - head_radius // 3))
            pygame.draw.circle(surface, WHITE, highlight_pos, head_radius // 6)

# --- Food Class ---
class Food:
    def __init__(self, x, y, size, speed):
        self.pos = [x, y]
        self.size = size
        self.speed = speed
        self.color_fill = BLUE
    
    def update(self, keys, screen_width, screen_height):
        if keys[pygame.K_LEFT]:
            self.pos[0] = max(0, self.pos[0] - self.speed)
        if keys[pygame.K_RIGHT]:
            self.pos[0] = min(screen_width - self.size, self.pos[0] + self.speed)
        if keys[pygame.K_UP]:
            self.pos[1] = max(0, self.pos[1] - self.speed)
        if keys[pygame.K_DOWN]:
            self.pos[1] = min(screen_height - self.size, self.pos[1] + self.speed)
    
    def draw(self, surface):
        center = (int(self.pos[0] + self.size // 2), int(self.pos[1] + self.size // 2))
        radius = self.size // 2
        pygame.draw.circle(surface, self.color_fill, center, radius)
        pygame.draw.circle(surface, WHITE, center, radius, 2)
        highlight_center = (center[0] - radius // 2, center[1] - radius // 2)
        pygame.draw.circle(surface, WHITE, highlight_center, radius // 4)

# --- Bonus Class ---
class Bonus:
    def __init__(self, x, y, size, duration):
        self.pos = [x, y]
        self.size = size
        self.duration = duration * 1000
        self.spawn_time = pygame.time.get_ticks()
        self.active = True
    
    def update(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.spawn_time > self.duration:
            self.active = False
    
    def draw(self, surface):
        center = (int(self.pos[0] + self.size // 2), int(self.pos[1] + self.size // 2))
        radius = self.size // 2
        points = [
            (center[0], center[1] - radius),
            (center[0] + radius, center[1]),
            (center[0], center[1] + radius),
            (center[0] - radius, center[1])
        ]
        pygame.draw.polygon(surface, BONUS_COLOR, points)
        pygame.draw.polygon(surface, WHITE, points, 2)

# --- Main Game Class ---
class ReverseSnakeGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Reverse Snake Game – The Food Runs Away!")
        self.clock = pygame.time.Clock()
        
        self.state = "menu"
        self.selected_menu_item = 0
        
        self.menu_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.game_font = pygame.font.SysFont("Arial", 36, bold=True)
        
        self.background = Background(WIDTH, HEIGHT)
        self.food = Food(WIDTH // 2, HEIGHT // 2, size=40, speed=5)
        self.base_snake_speed = 2
        self.snake = Snake(pos=(100, 100), num_segments=15,
                           base_speed=self.base_snake_speed, segment_length=20)
        
        self.start_time = 0
        self.score = 0
        self.high_score = 0
        self.paused = False
        self.pause_time = 0
        
        self.bonus = None
        self.last_bonus_spawn = pygame.time.get_ticks()
        self.next_bonus_interval = random.randrange(10000, 20000)
        self.bonus_effect_end = 0
        
        self.obstacles = []
        self.last_obstacle_spawn = pygame.time.get_ticks()
        self.next_obstacle_interval = random.randrange(8000, 12000)
        
    def run(self):
        running = True
        while running:
            self.clock.tick(FPS)
            self.handle_events()
            self.background.update()
            if self.state == "game" and not self.paused:
                self.update()
            self.draw()
            pygame.display.flip()
        pygame.quit()
        sys.exit()
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if self.state == "menu":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                        self.selected_menu_item = 1 - self.selected_menu_item
                    if event.key == pygame.K_RETURN:
                        if self.selected_menu_item == 0:
                            self.start_game()
                        else:
                            pygame.quit()
                            sys.exit()
            elif self.state == "game":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.paused = not self.paused
                        if self.paused:
                            self.pause_time = pygame.time.get_ticks()
                        else:
                            paused_duration = pygame.time.get_ticks() - self.pause_time
                            self.start_time += paused_duration
            elif self.state == "gameover":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.start_game()
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                        
    def start_game(self):
        self.state = "game"
        self.start_time = pygame.time.get_ticks()
        self.score = 0
        self.snake.segments = [[100, 100] for _ in range(15)]
        self.food.pos = [WIDTH // 2, HEIGHT // 2]
        self.bonus = None
        self.last_bonus_spawn = pygame.time.get_ticks()
        self.next_bonus_interval = random.randrange(10000, 20000)
        self.bonus_effect_end = 0
        self.snake.speed = self.base_snake_speed
        self.obstacles = []
        self.last_obstacle_spawn = pygame.time.get_ticks()
        self.next_obstacle_interval = random.randrange(8000, 12000)
        self.paused = False
        
    def update(self):
        current_time = pygame.time.get_ticks()
        self.score = (current_time - self.start_time) // 1000
        
        keys = pygame.key.get_pressed()
        self.food.update(keys, WIDTH, HEIGHT)
        self.snake.update(self.food.pos)
        
        desired_speed = self.base_snake_speed + (self.score / 40.0)  # slower scaling
        if current_time < self.bonus_effect_end:
            desired_speed *= 0.5
        self.snake.speed = desired_speed
        
        if self.bonus is None:
            if current_time - self.last_bonus_spawn > self.next_bonus_interval:
                bonus_x = random.randint(0, WIDTH - 40)
                bonus_y = random.randint(0, HEIGHT - 40)
                self.bonus = Bonus(bonus_x, bonus_y, size=40, duration=5)
        else:
            self.bonus.update()
            if not self.bonus.active:
                self.bonus = None
                self.last_bonus_spawn = current_time
                self.next_bonus_interval = random.randrange(10000, 20000)
            else:
                food_rect = pygame.Rect(self.food.pos[0], self.food.pos[1], self.food.size, self.food.size)
                bonus_rect = pygame.Rect(self.bonus.pos[0], self.bonus.pos[1], self.bonus.size, self.bonus.size)
                if food_rect.colliderect(bonus_rect):
                    self.bonus_effect_end = current_time + 3000
                    self.bonus = None
                    self.last_bonus_spawn = current_time
                    self.next_bonus_interval = random.randrange(10000, 20000)
                    
        if current_time - self.last_obstacle_spawn > self.next_obstacle_interval:
            obst_size = random.randint(30, 50)
            obst_x = random.randint(obst_size, WIDTH - obst_size)
            obst_y = -obst_size
            obst_speed = random.uniform(0.5, 1.0) + (self.score / 150.0)
            obst_rot_speed = random.uniform(0.005, 0.02)
            self.obstacles.append(Obstacle(obst_x, obst_y, obst_size, obst_speed, obst_rot_speed))
            self.last_obstacle_spawn = current_time
            self.next_obstacle_interval = random.randrange(8000, 12000)
        
        for obst in self.obstacles[:]:
            obst.update()
            if obst.y - obst.size > HEIGHT:
                self.obstacles.remove(obst)
            else:
                food_center = (self.food.pos[0] + self.food.size / 2, self.food.pos[1] + self.food.size / 2)
                dist = math.hypot(food_center[0] - obst.x, food_center[1] - obst.y)
                if dist < self.food.size / 2 + obst.collision_radius():
                    self.end_game()
        
        head = self.snake.segments[0]
        head_rect = pygame.Rect(int(head[0] - self.snake.segment_length),
                                int(head[1] - self.snake.segment_length),
                                self.snake.segment_length * 2,
                                self.snake.segment_length * 2)
        food_rect = pygame.Rect(self.food.pos[0], self.food.pos[1], self.food.size, self.food.size)
        if head_rect.colliderect(food_rect):
            self.end_game()
    
    def end_game(self):
        if self.score > self.high_score:
            self.high_score = self.score
        self.state = "gameover"
        
    def draw(self):
        self.background.draw(self.screen)
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "game":
            self.food.draw(self.screen)
            self.snake.draw(self.screen)
            if self.bonus:
                self.bonus.draw(self.screen)
            for obst in self.obstacles:
                obst.draw(self.screen)
            score_text = self.game_font.render(f"Score: {self.score}", True, YELLOW)
            self.screen.blit(score_text, (10, 10))
            pause_text = self.game_font.render("Press P to Pause", True, GRAY)
            self.screen.blit(pause_text, (10, 50))
            if self.paused:
                paused_overlay = self.game_font.render("Paused", True, WHITE)
                self.screen.blit(paused_overlay, (WIDTH // 2 - paused_overlay.get_width() // 2, HEIGHT // 2))
        elif self.state == "gameover":
            game_over_text = self.game_font.render("Game Over! Press R to Retry or Q to Quit", True, RED)
            self.screen.blit(game_over_text,
                             (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 50))
            score_text = self.game_font.render(f"Score: {self.score}", True, YELLOW)
            self.screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2))
            hs_text = self.game_font.render(f"High Score: {self.high_score}", True, PURPLE)
            self.screen.blit(hs_text, (WIDTH // 2 - hs_text.get_width() // 2, HEIGHT // 2 + 50))
    
    def draw_menu(self):
        self.background.draw(self.screen)
        title = self.menu_font.render("Reverse Snake Game", True, PURPLE)
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
        start_text = self.menu_font.render("Start Game", True,
                                           YELLOW if self.selected_menu_item == 0 else GRAY)
        quit_text = self.menu_font.render("Quit", True,
                                          YELLOW if self.selected_menu_item == 1 else GRAY)
        self.screen.blit(start_text, (WIDTH // 2 - start_text.get_width() // 2, 250))
        self.screen.blit(quit_text, (WIDTH // 2 - quit_text.get_width() // 2, 340))


if __name__ == "__main__":
    game = ReverseSnakeGame()
    game.run()
