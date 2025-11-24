"""Module defining an idle animation controller."""

from enum import Enum

from base.color import Color
from base.controller import Controller
from base.output_data import OutputData
from base.render_surface import RenderSurface

__all__ = ["Animation"]


class Animation(Controller):
    """An idle animation controller."""

    class AnimationState(Enum):
        """States for the idle animation."""

        NONE = 0
        FALLING_BLOCKS = 1
        RAINBOW_WAVES = 2

    def __init__(self) -> None:
        super().__init__()

        self.animation_state: Animation.AnimationState = Animation.AnimationState.NONE
        self.animation_speed: float = 0.5  # units per second

        self.rainbow_wave_offset: float = 0.0
        self.height_offset: float = 0.0

    def initialize(self) -> None:
        """Initialize the idle animation controller."""
        self.application.inputs.listen_for_action("Change mode", self._toggle_animation_state)

    def update(self, delta_time: float) -> None:
        """Update the idle animation controller."""
        self.rainbow_wave_offset += self.animation_speed * delta_time
        self.height_offset = self.animation_speed * delta_time * 100.0

    def render(self, output_data: OutputData) -> None:
        """Render the animation."""
        render_surface = output_data.render_surfaces.get("color")
        if render_surface is None:
            return

        animation_map = {
            Animation.AnimationState.FALLING_BLOCKS: self._render_falling_blocks,
            Animation.AnimationState.RAINBOW_WAVES: self._render_rainbow_waves,
        }
        if self.animation_state in animation_map:
            animation_map[self.animation_state](render_surface)
        else:
            render_surface.clear()

    def finalize(self) -> None:
        """Finalize the idle animation controller."""
        self.application.inputs.remove_action_listener("Change mode", self._toggle_animation_state)

    def _toggle_animation_state(self) -> None:
        """Toggle the animation state when the button is released."""
        self.animation_state = Animation.AnimationState(
            (self.animation_state.value + 1) % len(Animation.AnimationState)
        )

    def _render_falling_blocks(self, render_surface: RenderSurface) -> None:
        """Render falling blocks animation."""
        move_height = self.height_offset
        render_surface.shift_down(move_height)
        for y in range(round(move_height)):
            if y >= render_surface.height - 2:
                continue

            for x in range(render_surface.width):
                if x == 0:
                    color = render_surface.get_pixel(x, y + 1) + render_surface.get_pixel(x + 1, y + 1)
                    color /= 2.0
                elif x == render_surface.width - 1:
                    color = render_surface.get_pixel(x - 1, y + 1) + render_surface.get_pixel(x, y + 1)
                    color /= 2.0
                else:
                    color = (
                        render_surface.get_pixel(x - 1, y + 1)
                        + render_surface.get_pixel(x, y + 1)
                        + render_surface.get_pixel(x + 1, y + 1)
                    )
                    color /= 3.0
                # slight random variation
                color += Color.random_uniform(-0.1, 0.1)
                render_surface.set_pixel(x, y, color)

    def _render_rainbow_waves(self, render_surface: RenderSurface) -> None:
        """Render rainbow waves animation."""
        width, height = render_surface.get_dimensions()
        for x in range(width):
            for y in range(height):
                h = self.rainbow_wave_offset + (x + y) * 0.1
                render_surface.set_pixel(x, y, Color.from_hsv(h % 1.0, 1.0, 1.0))
