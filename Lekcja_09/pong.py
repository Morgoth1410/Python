# pong.py
"""Pong dla dwóch graczy albo gracz kontra komputer

Sterowanie:
    W / S        - lewa paletka
    UP / DOWN    - prawa paletka
    C            - włącza i wyłącza komputer na prawej paletce
    Q            - wyjście
Wygrywa ten kto pierwszy zdobędzie 11 punktów
"""
import math
import random
import pygame

# stałe, można zmieniać jak kto lubi
WIDTH, HEIGHT = 400, 400
FPS = 60
WIN_SCORE = 11

PADDLE_SIZE = (10, 50)
PADDLE_MARGIN = 10          # odstęp paletki od brzegu ekranu
PADDLE_SPEED = 10           # jak szybko jeździ paletka

BALL_RADIUS = 10
BALL_SPEED = 4
# o ile piłka przyspiesza po każdym odbiciu (0 = nie przyspiesza)
BALL_SPEED_STEP = 0.25
BALL_MAX_SPEED = 8
# największy kąt odbicia od paletki (w radianach)
MAX_BOUNCE_ANGLE = math.radians(60)
# największy kąt wylotu piłki na początku tury (w stopniach)
MAX_SERVE_ANGLE = 45
SERVE_DELAY_MS = 500        # pauza przed ruszeniem piłki na początku tury

AI_SPEED = 5                # wolniejszy niż gracz żeby dało się go pokonać
AI_DEAD_ZONE = 10           # żeby komputer się nie trząsł przy małej różnicy


class Paddle(pygame.sprite.Sprite):
    def __init__(self, color, size):
        super().__init__()
        self.image = pygame.Surface(size)
        self.image.fill(color)
        self.rect = self.image.get_rect()

    def move(self, dy):
        """przesuwa paletkę w pionie i pilnuje żeby nie wyjechała poza ekran"""
        self.rect.y += dy
        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))


class Ball(pygame.sprite.Sprite):
    def __init__(self, color, radius):
        super().__init__()
        # SRCALPHA daje przezroczyste rogi więc piłka jest okrągła
        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (radius, radius), radius)
        self.rect = self.image.get_rect()
        self.pos = pygame.Vector2()        # dokładna pozycja jako float
        self.velocity = pygame.Vector2()
        self.speed = BALL_SPEED
        self.reset()

    def reset(self):
        self.pos.update(WIDTH / 2, HEIGHT / 2)
        self.velocity.update(0, 0)
        self.speed = BALL_SPEED
        self.rect.center = (WIDTH // 2, HEIGHT // 2)

    def launch(self, direction):
        """direction: -1 w lewo, 1 w prawo"""
        angle = math.radians(random.uniform(-MAX_SERVE_ANGLE, MAX_SERVE_ANGLE))
        self.velocity.update(direction * self.speed * math.cos(angle),
                             self.speed * math.sin(angle))

    def bounce_off(self, paddle, direction):
        """odbicie piłki od paletki, kąt zależy tylko od miejsca przyłożenia

        direction to kierunek lotu po odbiciu (1 w prawo, -1 w lewo)
        """
        # offset: -1 to góra paletki, 0 środek, 1 dół
        offset = ((self.rect.centery - paddle.rect.centery)
                  / (paddle.rect.height / 2))
        offset = max(-1.0, min(1.0, offset))
        angle = offset * MAX_BOUNCE_ANGLE

        self.speed = min(self.speed + BALL_SPEED_STEP, BALL_MAX_SPEED)
        self.velocity.update(direction * self.speed * math.cos(angle),
                             self.speed * math.sin(angle))

        # wypychamy piłkę przed paletkę żeby nie utknęła w środku
        if direction > 0:
            self.rect.left = paddle.rect.right
        else:
            self.rect.right = paddle.rect.left
        self.pos.x = self.rect.centerx

    def bounce_off_walls(self):
        if self.rect.top <= 0:
            self.rect.top = 0
            self.pos.y = self.rect.centery
            self.velocity.y = abs(self.velocity.y)
        elif self.rect.bottom >= HEIGHT:
            self.rect.bottom = HEIGHT
            self.pos.y = self.rect.centery
            self.velocity.y = -abs(self.velocity.y)

    def update(self):
        self.pos += self.velocity
        self.rect.center = (round(self.pos.x), round(self.pos.y))


class Text(pygame.sprite.Sprite):
    def __init__(self, text, color, font, center, alpha=255):
        super().__init__()
        self.color = color
        self.font = font
        self.center = center
        self.alpha = alpha
        self.text = None
        self.set_text(text)

    def set_text(self, new_text):
        new_text = str(new_text)
        if new_text == self.text:
            return
        self.text = new_text
        self.image = self.font.render(self.text, True, self.color)
        self.image.set_alpha(self.alpha)
        self.rect = self.image.get_rect(center=self.center)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.font = pygame.font.Font(None, 30)
        self.clock = pygame.time.Clock()

        self.vs_computer = False
        self.update_caption()

        self.points_left = 0
        self.points_right = 0
        self.serve_to_left = random.choice([True, False])
        self.turn_start_time = 0
        self.game_over = False

        self.create_items()

    def create_items(self):
        self.paddle_left = Paddle('white', PADDLE_SIZE)
        self.paddle_right = Paddle('white', PADDLE_SIZE)
        self.paddle_left.rect.midleft = (PADDLE_MARGIN, HEIGHT // 2)
        self.paddle_right.rect.midright = (WIDTH - PADDLE_MARGIN, HEIGHT // 2)

        self.ball = Ball('red', BALL_RADIUS)
        self.score_left = Text(0, 'white', self.font, (WIDTH // 4, 30))
        self.score_right = Text(0, 'white', self.font, (3 * WIDTH // 4, 30))

        # grupy żeby rysować wszystko jednym draw()
        self.sprites = pygame.sprite.Group(
            self.paddle_left, self.paddle_right, self.ball,
            self.score_left, self.score_right,
        )
        self.messages = pygame.sprite.Group()   # napisy na koniec gry

    def update_caption(self):
        mode = 'komputer' if self.vs_computer else '2 graczy'
        pygame.display.set_caption(f'Pong | tryb: {mode} (C - zmień)')

    # --- logika rundy ---
    def start_turn(self):
        self.ball.reset()
        self.ball.launch(-1 if self.serve_to_left else 1)
        self.turn_start_time = pygame.time.get_ticks()

    def score_point(self, left_scored):
        if left_scored:
            self.points_left += 1
            self.score_left.set_text(self.points_left)
        else:
            self.points_right += 1
            self.score_right.set_text(self.points_right)
        # piłka leci w stronę tego kto zdobył punkt
        self.serve_to_left = left_scored

        if WIN_SCORE in (self.points_left, self.points_right):
            self.end_game(winner='Left' if left_scored else 'Right')
        else:
            self.start_turn()

    def end_game(self, winner):
        self.game_over = True
        self.ball.reset()
        self.messages.add(
            Text(f'{winner} wins!', 'yellow', self.font, (WIDTH // 2, 180)),
            Text('Press any button to play again', 'white', self.font,
                 (WIDTH // 2, 220), alpha=140),
        )

    def reset_game(self):
        self.points_left = 0
        self.points_right = 0
        self.score_left.set_text(0)
        self.score_right.set_text(0)
        self.messages.empty()
        self.game_over = False
        self.start_turn()

    # --- obsługa zdarzeń ---
    def handle_events(self):
        """zwraca False kiedy gra ma się zakończyć"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    return False
                if event.key == pygame.K_c:
                    self.vs_computer = not self.vs_computer
                    self.update_caption()
                if self.game_over:
                    self.reset_game()

        if self.game_over:
            return True

        keys = pygame.key.get_pressed()
        move_left = int(keys[pygame.K_s]) - int(keys[pygame.K_w])
        self.paddle_left.move(move_left * PADDLE_SPEED)
        if self.vs_computer:
            self.move_computer()
        else:
            move_right = int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP])
            self.paddle_right.move(move_right * PADDLE_SPEED)
        return True

    def move_computer(self):
        paddle = self.paddle_right
        # goni piłkę tylko jak leci w jego stronę a inaczej wraca na środek
        target = (self.ball.rect.centery if self.ball.velocity.x > 0
                  else HEIGHT // 2)
        diff = target - paddle.rect.centery
        if abs(diff) > AI_DEAD_ZONE:
            paddle.move(AI_SPEED if diff > 0 else -AI_SPEED)

    # --- aktualizacja ---
    def update(self):
        if self.game_over:
            return
        if pygame.time.get_ticks() - self.turn_start_time < SERVE_DELAY_MS:
            return

        self.ball.update()
        self.ball.bounce_off_walls()

        # sprawdzamy kierunek lotu żeby piłka nie odbiła się od paletki dwa razy
        if (self.ball.velocity.x < 0
                and pygame.sprite.collide_rect(self.ball, self.paddle_left)):
            self.ball.bounce_off(self.paddle_left, direction=1)
        elif (self.ball.velocity.x > 0
                and pygame.sprite.collide_rect(self.ball, self.paddle_right)):
            self.ball.bounce_off(self.paddle_right, direction=-1)
        elif self.ball.rect.right >= WIDTH:
            self.score_point(left_scored=True)
        elif self.ball.rect.left <= 0:
            self.score_point(left_scored=False)

    # --- rysowanie ---
    def draw(self):
        self.screen.fill('black')
        for y in range(0, HEIGHT, 20):   # przerywana linia środkowa
            pygame.draw.line(self.screen, (80, 80, 80),
                             (WIDTH // 2, y), (WIDTH // 2, y + 10), 2)
        self.sprites.draw(self.screen)
        self.messages.draw(self.screen)
        pygame.display.flip()

    def play(self):
        self.start_turn()
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == '__main__':
    Game().play()
