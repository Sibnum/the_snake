from random import choice, randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


# Тут опишите все классы игры.
class GameObject:
    """
    Базовый класс для игровых объектов.
    Содержит общие атрибуты всех объектов:
    - позицию на экране (координаты x и y)
    - цвет объекта в формате RGB
    """

    def __init__(self) -> None:
        self.position = ((SCREEN_WIDTH // 2), (SCREEN_HEIGHT // 2))
        self.body_color = None

    def draw(self):
        """Отрисовывает объект на игровом поле"""
        pass


class Apple(GameObject):
    """
    Класс описывает яблоко в игре:
    Содержит:
    - цвет тела
    - отрисовку тела
    """

    def __init__(self):
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self):
        """Генерирует случайную позициию яблока на игровом поле."""
        self.position = (
            randint(0, (SCREEN_WIDTH - GRID_SIZE) // GRID_SIZE) * GRID_SIZE,
            randint(0, (SCREEN_HEIGHT - GRID_SIZE) // GRID_SIZE) * GRID_SIZE
        )

    def draw(self):
        """Отрисовывает яблоко на игровом поле"""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """
    Класс описывает змейку в игре.
    Отвечает за следующее:
    - управление движением змейки
    - отрисовку тела
    - действиями пользователя
    """

    def __init__(self):
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Обновляет направление движения змейки"""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, apple):
        """
        Обновляет позицию змейки путём добавления.
        Добавляет новую голову в начало списка.
        Удаляет последний элемент списка.
        """
        snake_head_x, snake_head_y = Snake.get_head_position(self)
        direction_x, direction_y = self.direction
        new_snake_head_x = snake_head_x + (direction_x * GRID_SIZE)
        new_snake_head_y = snake_head_y + (direction_y * GRID_SIZE)
        if new_snake_head_x < 0:
            new_snake_head_x = SCREEN_WIDTH - GRID_SIZE
        elif new_snake_head_x >= SCREEN_WIDTH:
            new_snake_head_x = 0
        if new_snake_head_y < 0:
            new_snake_head_y = SCREEN_HEIGHT - GRID_SIZE
        elif new_snake_head_y >= SCREEN_HEIGHT:
            new_snake_head_y = 0
        if (new_snake_head_x, new_snake_head_y) == apple.position:
            self.length += 1
            apple.randomize_position()
        self.last = self.positions[-1]
        self.positions.insert(0, (new_snake_head_x, new_snake_head_y))
        if len(self.positions) > self.length:
            self.positions.pop()
        if (new_snake_head_x, new_snake_head_y) in self.positions[1:]:
            self.reset()

    def draw(self):
        """
        Отрисовывает змейку на игровом поле.
        К голове добавляет блок, а последний убирает
        """
        for position in self.positions[:-1]:
            rect = (pygame.Rect(position, (GRID_SIZE, GRID_SIZE)))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        # Отрисовка головы змейки
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        # Затирание последнего сегмента
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def get_head_position(self):
        """Возвращает позицию головы змейки"""
        return self.positions[0]

    def reset(self):
        """
        Перезапускает змейку после столкновением с собой.
        Возвращает начальные параметры змейки и случайное направление движения
        """
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, RIGHT, LEFT])
        screen.fill(BOARD_BACKGROUND_COLOR) 


def handle_keys(game_object):
    """Обрабатывает нажатия клавишь и меняет направление движения змейки"""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Обрабатывает основную логику игры змейка"""
    pygame.init()
    apple = Apple()
    snake = Snake()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        apple.draw()
        snake.draw()
        snake.move(apple)
        snake.update_direction()
        pygame.display.update()


if __name__ == '__main__':
    main()
