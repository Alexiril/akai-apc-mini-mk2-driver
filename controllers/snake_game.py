"""
Module for the Snake game controller.
"""

from enum import Enum

from base.color import Color
from base.controller import Controller
from base.output_data import OutputData
from base.vector import Vector

__all__ = ["SnakeGame"]


class SnakeGame(Controller):
    """Snake game controller for the APC mini mk2."""

    class GameStates(Enum):
        """Game states."""

        PLAYING = 1
        GAME_OVER = 2
        WIN = 3

    def __init__(self) -> None:
        super().__init__()
        self.game_state: SnakeGame.GameStates = SnakeGame.GameStates.PLAYING
        self.snake_blocks: list[Vector[int]] = [Vector(3, 3)]
        self.snake_direction: Vector[int] = Vector(1, 0)
        self.apple_position: Vector[int] = Vector(5, 5)
        self.snake_speed: float = 0.5  # seconds for one block movement

        self._changed_direction_already: bool = False
        self._time_since_last_move: float = 0
        self._final_view_odd: bool = False

    def initialize(self) -> None:
        self.application.inputs.listen_for_action("Move Up", self._change_direction_up)
        self.application.inputs.listen_for_action("Move Down", self._change_direction_down)
        self.application.inputs.listen_for_action("Move Left", self._change_direction_left)
        self.application.inputs.listen_for_action("Move Right", self._change_direction_right)
        self.application.inputs.listen_for_action("Restart Game", self._restart_game)

    def update(self, delta_time: float) -> None:
        self._time_since_last_move += delta_time
        if self._time_since_last_move < self.snake_speed:
            return
        self._final_view_odd = not self._final_view_odd
        self._time_since_last_move = 0
        self._changed_direction_already = False
        if self.game_state == SnakeGame.GameStates.GAME_OVER:
            return
        if self.game_state == SnakeGame.GameStates.WIN:
            return
        for i in range(len(self.snake_blocks) - 1, 0, -1):
            self.snake_blocks[i] = self.snake_blocks[i - 1]
        self.snake_blocks[0] += self.snake_direction
        if (
            self.snake_blocks[0].x < 0
            or self.snake_blocks[0].x > 7
            or self.snake_blocks[0].y < 0
            or self.snake_blocks[0].y > 7
            or any(self.snake_blocks[0].distance_to(block) < 0.9 for block in self.snake_blocks[1:])
        ):
            self.game_state = SnakeGame.GameStates.GAME_OVER
        if self.snake_blocks[0].distance_to(self.apple_position) < 0.9:
            if all(Vector(x, y) in self.snake_blocks for x in range(8) for y in range(8)):
                self.game_state = SnakeGame.GameStates.WIN
                return
            while any(self.apple_position.distance_to(block) < 0.9 for block in self.snake_blocks):
                self.apple_position = Vector.random_uniform(0, 7).xy.round()
            tail = self.snake_blocks[-1]
            self.snake_blocks.append(Vector(tail.x, tail.y))

    def render(self, output_data: OutputData) -> None:
        render_surface = output_data.render_surfaces.get("color")
        if render_surface is None:
            return

        render_surface.clear()
        if self.game_state == SnakeGame.GameStates.GAME_OVER:
            for x in range(8):
                for y in range(8):
                    color = (
                        Color(255, 0, 0)
                        if (abs(x - 4) + abs(y - 4)) % 2 == (0 if self._final_view_odd else 1)
                        else Color(255, 150, 150)
                    )
                    render_surface.set_pixel(x, y, color)
            return
        if self.game_state == SnakeGame.GameStates.WIN:

            return

        for index, block in enumerate(self.snake_blocks):
            color = Color(0, 255, 0) if index % 2 == 0 else Color(100, 255, 100)
            render_surface.set_pixel(round(block.x), round(block.y), color)
        render_surface.set_pixel(round(self.apple_position.x), round(self.apple_position.y), Color(255, 0, 0))

    def _change_direction_up(self) -> None:
        # prevent going into itself
        if self.snake_direction.y == 1 or self._changed_direction_already:
            return
        self.snake_direction = Vector(0, -1)
        self._changed_direction_already = True

    def _change_direction_down(self) -> None:
        if self.snake_direction.y == -1 or self._changed_direction_already:
            return
        self.snake_direction = Vector(0, 1)
        self._changed_direction_already = True

    def _change_direction_left(self) -> None:
        if self.snake_direction.x == 1 or self._changed_direction_already:
            return
        self.snake_direction = Vector(-1, 0)
        self._changed_direction_already = True

    def _change_direction_right(self) -> None:
        if self.snake_direction.x == -1 or self._changed_direction_already:
            return
        self.snake_direction = Vector(1, 0)
        self._changed_direction_already = True

    def _restart_game(self) -> None:
        self.game_state = SnakeGame.GameStates.PLAYING
        self.snake_blocks = [Vector(3, 3)]
        self.snake_direction = Vector(1, 0)
        self.apple_position = Vector(5, 5)
        self._changed_direction_already = False
