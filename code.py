import pygame
import random


# -----------------------------
# Constants
# -----------------------------
WIDTH = 600
HEIGHT = 600
GRID_SIZE = 20

ROWS = WIDTH // GRID_SIZE


BLACK = (0,0,0)
GREEN = (0,180,0)
RED = (220,30,30)
BLUE = (0,120,255)
GRAY = (200,200,200)

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")

clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 30)


# ======================================================
# Class 1 : Snake
# ======================================================

class Snake:

    def __init__(self):
        self.body = [(10,10)]
        self.direction = (1,0)
        self.grow = False

    def move(self):

        head = self.body[0]

        new_head = (
            head[0] + self.direction[0],
            head[1] + self.direction[1]
        )

        self.body.insert(0,new_head)

        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

    def draw(self,surface):

        for segment in self.body:
            rect = pygame.Rect(
                segment[0]*GRID_SIZE,
                segment[1]*GRID_SIZE,
                GRID_SIZE,
                GRID_SIZE
            )

            pygame.draw.rect(surface,GREEN,rect)

    def change_direction(self,new_dir):

        if (
            new_dir[0] != -self.direction[0]
            or
            new_dir[1] != -self.direction[1]
        ):
            self.direction = new_dir

    def check_wall_collision(self):

        x,y = self.body[0]

        return (
            x < 0
            or
            x >= ROWS
            or
            y < 0
            or
            y >= ROWS
        )

    def reset(self):

         self.body = [(10,10)]
         self.direction = (1,0)
         self.grow = False

    def check_self_collision(self):

        return self.body[0] in self.body[1:]


# ======================================================
# Class 2 : Food
# ======================================================

class Food:

    def __init__(self):

        self.position = (5,5)

        # Load bird image
        self.image = pygame.image.load("bird.jpeg")

        # Resize bird to fit the grid
        self.image = pygame.transform.scale(
            self.image,
            (GRID_SIZE, GRID_SIZE)
        )


    def randomize(self, snake):

        while True:

            pos = (
                random.randint(0, ROWS-1),
                random.randint(0, ROWS-1)
            )

            if pos not in snake.body:
                self.position = pos
                break


    def draw(self, surface):

        x = self.position[0] * GRID_SIZE
        y = self.position[1] * GRID_SIZE

        surface.blit(
            self.image,
            (x, y)
        )

# ======================================================
# Class 3 : Obstacle
# ======================================================
class Obstacle:

    def __init__(self):

        self.positions = []

        self.image = pygame.image.load("rock.jpeg")

        self.image = pygame.transform.scale(
            self.image,
            (GRID_SIZE, GRID_SIZE)
        )


    def add_obstacle(self, snake, food, amount):

        while len(self.positions) < amount:

            pos = (
                random.randint(0, ROWS-1),
                random.randint(0, ROWS-1)
            )

            if (
                pos not in snake.body
                and pos != food.position
                and pos not in self.positions
            ):
                self.positions.append(pos)


    def draw(self, surface):

        for pos in self.positions:

            x = pos[0] * GRID_SIZE
            y = pos[1] * GRID_SIZE

            surface.blit(
                self.image,
                (x, y)
            )


    def collision(self, snake):

        return snake.body[0] in self.positions
# ======================================================
# Class 4 : ScoreBoard
# ======================================================

class ScoreBoard:

    def __init__(self):
        self.score = 0

    def increase(self):
        self.score += 10

    def draw(self,surface):

        text = font.render(
            "Score : " + str(self.score),
            True,
            BLUE
        )

        surface.blit(text,(10,10))

    def draw_attempts(self, surface, attempts):

         text = font.render(
           "Lives: " + "X " * attempts,
            True,
            RED
        )

         surface.blit(
            text,
            (10,45)
        )

# ======================================================
# Class 5 : Button
# ======================================================

class Button:

    def __init__(self,text,x,y,w,h):

        self.text = text
        self.rect = pygame.Rect(x,y,w,h)

    def draw(self,surface):

        pygame.draw.rect(surface,GRAY,self.rect)

        txt = font.render(self.text,True,BLACK)

        surface.blit(
            txt,
            (
                self.rect.x+25,
                self.rect.y+10
            )
        )

    def clicked(self,pos):

        return self.rect.collidepoint(pos)


# ======================================================
# Class 6 : Game
# ======================================================

class Game:

    def __init__(self):
        self.background = pygame.image.load(
            "snake..jpeg"
        )

        self.background = pygame.transform.scale(
            self.background,
            (WIDTH, HEIGHT)
        )
        self.snake = Snake()

        self.food = Food()
        self.food.randomize(self.snake)

        self.scoreboard = ScoreBoard()
        self.obstacles = Obstacle()
        self.obstacles.add_obstacle(
                    self.snake,
                    self.food,
                    5
                )
        self.next_obstacle_score = 50

        self.button = Button(
            "Restart",
            220,
            320,
            160,
            60
        )
        self.attempts = 3

        # Load life image
        self.life_image = pygame.image.load("live.jpeg")

        self.life_image = pygame.transform.scale(
        self.life_image,
         (30,30)
        )

        self.game_over = False

    def reset(self):
        self.snake = Snake()

        self.food = Food()

        self.food.randomize(self.snake)

        self.scoreboard = ScoreBoard()

        self.obstacles = Obstacle()

        self.obstacles.add_obstacle(self.snake, self.food, 5)

        self.next_obstacle_score = 50

        self.attempts = 3

        self.game_over = False

    def update(self):

        if self.game_over:
            return

        self.snake.move()
        if self.snake.body[0] == self.food.position:

             self.snake.grow = True

             self.food.randomize(self.snake)

             self.scoreboard.increase()


    # Add 5 obstacles every 50 points
        if self.scoreboard.score >= self.next_obstacle_score:

             self.obstacles.add_obstacle(
             self.snake,
             self.food,
             len(self.obstacles.positions) + 5
        )

             self.next_obstacle_score += 50


        if (
            self.snake.check_wall_collision()
            or self.snake.check_self_collision()
            or self.obstacles.collision(self.snake)
            ):

                    self.lose_attempt()

    def lose_attempt(self):

        self.attempts -= 1


        if self.attempts <= 0:

            self.game_over = True


        else:

            # Keep score and length
            old_length = len(self.snake.body)


        # Move snake to starting position
            new_body = []

            for i in range(old_length):

                 new_body.append(
                 (10-i,10)
            )


            self.snake.body = new_body

             # Reset movement direction
            self.snake.direction = (1,0)


             # Put food somewhere else
            self.food.randomize(self.snake)

    def draw_lives(self):

         for i in range(self.attempts):

              screen.blit(
                self.life_image,
             (
                WIDTH - 40 - (i * 35),
                10
            )
        )
    def draw(self):

        screen.blit(self.background, (0,0))

        self.snake.draw(screen)

        self.food.draw(screen)

        self.scoreboard.draw(screen)

        self.draw_lives()

        self.obstacles.draw(screen)

        if self.game_over:

            text = font.render(
                "GAME OVER",
                True,
                RED
            )

            screen.blit(text,(200,250))

            self.button.draw(screen)

        pygame.display.update()
        

    def run(self):

        running = True

        MOVE_EVENT = pygame.USEREVENT

        pygame.time.set_timer(MOVE_EVENT,120)

        while running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    running = False

                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_UP:
                        self.snake.change_direction((0,-1))

                    elif event.key == pygame.K_DOWN:
                        self.snake.change_direction((0,1))

                    elif event.key == pygame.K_LEFT:
                        self.snake.change_direction((-1,0))

                    elif event.key == pygame.K_RIGHT:
                        self.snake.change_direction((1,0))

                if event.type == MOVE_EVENT:
                     self.update()
                if event.type == pygame.MOUSEBUTTONDOWN:
                   if self.game_over:
                      if self.button.clicked(event.pos):

                                 self.reset()

            self.draw()

            clock.tick(60)


        pygame.quit()


# ======================================================
# Main
# ======================================================

if __name__=="__main__":

    game=Game()

    game.run()