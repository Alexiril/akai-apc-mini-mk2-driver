"""Module defining a generic RGB render surface."""

from dataclasses import dataclass

import numpy as np
from numpy import float32, zeros
from numpy.typing import NDArray

from base.color import Color

__all__ = ["RenderSurface"]


@dataclass(init=False)
class RenderSurface:
    """
    Class representing a generic RGB render surface.
    Does not support alpha!
    Float32 is used for each channel.
    """

    width: int
    height: int
    pixels: NDArray[float32]

    def __init__(self, width: int = 32, height: int = 32):
        if width < 8 or height < 8:
            raise ValueError("Width and height must be at least 8.")
        self.width: int = width
        self.height: int = height
        self.pixels: NDArray[float32] = zeros((self.height, self.width, 3), dtype=float32)

    # inefficient but simple methods for getting and setting pixels
    def get_pixel(self, x: int, y: int) -> Color:
        """Get the color of the pixel at (x, y)."""
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            raise IndexError("Pixel coordinates out of bounds.")
        return Color(*(self.pixels[y, x].tolist()))

    def set_pixel(self, x: int, y: int, color: Color) -> None:
        """Set the color of the pixel at (x, y)."""
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            raise IndexError("Pixel coordinates out of bounds.")
        r, g, b = color.to_rgb()
        self.pixels[y, x] = [r, g, b]

    def clear(self) -> None:
        """Clear the render surface (set all pixels to black)."""
        self.pixels.fill(0.0)

    def get_dimensions(self) -> tuple[int, int]:
        """Get the dimensions of the render surface."""
        return self.width, self.height

    def shift_left(self, amount: float = 1) -> None:
        """Shift the render surface left by the given amount."""
        pixels_amount = round(amount)
        if pixels_amount == 0:
            return
        self.pixels[:, :-pixels_amount, :] = self.pixels[:, pixels_amount:, :]

    def shift_right(self, amount: float = 1) -> None:
        """Shift the render surface right by the given amount."""
        pixels_amount = round(amount)
        if pixels_amount == 0:
            return
        self.pixels[:, pixels_amount:, :] = self.pixels[:, :-pixels_amount, :]

    def shift_up(self, amount: float = 1) -> None:
        """Shift the render surface up by the given amount."""
        pixels_amount = round(amount)
        if pixels_amount == 0:
            return
        self.pixels[:-pixels_amount, :, :] = self.pixels[pixels_amount:, :, :]

    def shift_down(self, amount: float = 1) -> None:
        """Shift the render surface down by the given amount."""
        pixels_amount = round(amount)
        if pixels_amount == 0:
            return
        self.pixels[pixels_amount:, :, :] = self.pixels[:-pixels_amount, :, :]

    def scale(self, width_factor: float, height_factor: float) -> "RenderSurface":
        """Scale the render surface by the given width and height factors."""
        return self.scale_to(
            round(self.width * width_factor),
            round(self.height * height_factor),
        )

    def scale_to(self, width: int, height: int) -> "RenderSurface":
        """Scale the render surface to the given width and height."""
        new_width = max(8, width)
        new_height = max(8, height)
        if new_height == self.height and new_width == self.width:
            return self

        new_surface = RenderSurface(new_width, new_height)

        width_indices = np.clip(
            ((np.arange(new_width, dtype=float) + 0.5) * self.width / new_width).astype(int),
            0,
            self.width - 1,
        )
        height_indices = np.clip(
            ((np.arange(new_height, dtype=float) + 0.5) * self.height / new_height).astype(int),
            0,
            self.height - 1,
        )

        new_surface.pixels = self.pixels[height_indices[:, None], width_indices[None, :], :]

        return new_surface
