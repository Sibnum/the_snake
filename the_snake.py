"""Игра "Змейка" (The Snake).

Игра представляет собой простую аркадную игру, где игроку необходимо управлять
змейкой и съедать яблоки. Каждое съеденное яблоко увеличивает змейку
на 1 сегмент. Границы игрового поля перемещают змейку на противоположную
сторону. Если змейка "кусает" себя - игра начинается заново.

Основные компоненты модуля:

**GameObject** - базовый класс для всех объектов.
**Apple** - класс, описывающий яблоко в игре. Наследует от класса GameObject.
**Snake** - класс, описывающий змейку в игре. Наследует от класса GameObject.
**occupied_cells** - функция, возвращающая занятые змейкой клетки.
**handle_keys** - функция, обрабатывающая нажатия клавиш игрока.
**main** - функция, обрабатывающая основную логику игры.
"""

from random import choice, randint

import pygame

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480

GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)

SPEED = 20

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pygame.display.set_caption('Змейка')
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для игровых объектов.

    Содержит общие атрибуты всех объектов:
    - позицию на экране (координаты x и y)
    - цвет объекта в формате RGB
    """

    def __init__(self):
        """Инициализирует базовый игровой объект.

        Устанавливает атрибуты объекта:
        * position - положение по центру экрана.
        * body_color - цвет объекта. По умолчанию None.
        """
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = None

    def draw(self) -> None:
        """Отрисовывает объект на игровом поле.

        Метод должен быть переопределён в наследуемых классах.
        """
        raise NotImplementedError(
            'Переопределите метод draw() в наследуемых классах.'
        )


class Apple(GameObject):
    """Класс описывает яблоко в игре.

    Устанавливает следующие характеристики объекта яблоко:
    - цвет тела
    - случайную позицию
    """

    def __init__(self, occupied_cells=None):
        """Инициализирует игровой объект яблоко.

        Наследует от класса GameObject.
        Устанавливает атрибуты объекта:
        * body_color - цвет тела.
        * randomize_position - случайную позицию.
        * occupied_cells - занятые змейкой позиции.
        """
        super().__init__()
        if occupied_cells is None:
            occupied_cells = []
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells: list[tuple]) -> None:
        """Генерирует случайную позицию яблока на игровом поле.

        Случайная позиция учитывает занятые змейкой позиции.
        """
        while True:
            apple_x = (
                randint(0, (SCREEN_WIDTH - GRID_SIZE) // GRID_SIZE)
                * GRID_SIZE
            )
            apple_y = (
                randint(0, (SCREEN_HEIGHT - GRID_SIZE) // GRID_SIZE)
                * GRID_SIZE
            )
            if (apple_x, apple_y) not in occupied_cells:
                self.position = (apple_x, apple_y)
                break

    def draw(self) -> None:
        """Отрисовывает яблоко на игровом поле."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс описывает змейку в игре.

    Отвечает за следующее:
    - управление движением змейки
    - отрисовку тела
    - действиями пользователя
    """

    def __init__(self):
        """Инициализирует игровой объект змейка.

        Наследует от класса GameObject.
        Устанавливает атрибуты объекта:
        * body_color - цвет тела.
        * length - размер тела (кол-во сегметов).
        * positions - список кортежей с координатами тела.
        * direction - направление движения (по умолчанию право).
        * next_direction - следующее направление движения (по умолчанию None).
        * last - координаты последнего сегмента (хвоста).
        """
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self) -> None:
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self) -> None:
        """Описывает движение змейки.

        Обновляет позицию змейки путём добавления сегмента.
        Добавляет новую голову в начало списка.
        Определяет координаты для перехода на противоположную сторону поля.
        Удаляет последний элемент списка.
        """
        snake_head_x, snake_head_y = self.get_head_position()
        direction_x, direction_y = self.direction
        new_snake_head_x = snake_head_x + (direction_x * GRID_SIZE)
        new_snake_head_y = snake_head_y + (direction_y * GRID_SIZE)
        new_snake_head_x = (new_snake_head_x + SCREEN_WIDTH) % SCREEN_WIDTH
        new_snake_head_y = (new_snake_head_y + SCREEN_HEIGHT) % SCREEN_HEIGHT
        self.last = self.positions[-1]
        self.positions.insert(0, (new_snake_head_x, new_snake_head_y))
        if len(self.positions) > self.length:
            self.positions.pop()
        else:
            self.last = None

    def draw(self) -> None:
        """Отрисовывает змейку на игровом поле.

        К голове добавляет сегмент, а последний убирает.
        """
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        head_rect = pygame.Rect(
            self.get_head_position(), (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def get_head_position(self) -> tuple:
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def reset(self) -> None:
        """Перезапускает змейку после столкновением с собой.

        Возвращает начальные параметры змейки и случайное направление движения.
        Закрашивает хвост змейки по каждому сегменту.
        """
        self.length = 1
        self.positions = [self.position]
        self.direction = choice((UP, DOWN, RIGHT, LEFT))
        self.last = None


def occupied_cells(snake) -> list[tuple]:
    """Возвращает занятые змейкой клетки."""
    return snake.positions


def handle_keys(game_object) -> None:
    """Обрабатывает нажатия клавиш и меняет направление движения змейки."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit('Выход из игры. Возвращайтесь!')
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Обрабатывает основную логику игры змейка.

    Случайная позиция яблока определяется до начала цикла игры.
    Поедания (столкновения) с яблоком и телом змейки описано условиями.
    """
    pygame.init()
    snake = Snake()
    apple = Apple(occupied_cells(snake))
    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(occupied_cells(snake))
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)
            apple.randomize_position(occupied_cells(snake))
        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
