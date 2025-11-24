"""Image rendering controller"""

from pathlib import Path

import numpy as np
from PIL.Image import Image
from PIL.Image import open as image_open
from PIL.ImageSequence import Iterator as ImageIterator

from base.controller import Controller
from base.output_data import OutputData
from base.render_surface import RenderSurface

__all__ = ["ImageRenderer"]


class ImageRenderer(Controller):
    """A controller for rendering images."""

    def __init__(self, image_path: Path) -> None:
        super().__init__()
        self.image_path: Path = image_path
        self.animation_speed: float = 1.0
        self.current_frame: Image | None = None
        self.image: Image | None = None
        self.iterator: ImageIterator | None = None

    def initialize(self) -> None:
        """Initialize the image renderer."""
        if self.image_path.is_file():
            self.image = image_open(self.image_path)
            if self.image.is_animated:
                self.iterator = ImageIterator(self.image)
                self.current_frame = next(self.iterator)
            else:
                self.current_frame = self.image

    def update(self, delta_time: float) -> None:
        """Update the image renderer."""
        if self.image is not None and self.image.is_animated and self.iterator is not None:
            frame_advance = delta_time * self.animation_speed * 1000 / self.image.info.get("duration", 100)
            for _ in range(int(frame_advance)):
                try:
                    self.current_frame = next(self.iterator)
                except StopIteration:
                    self.iterator = ImageIterator(self.image)
                    self.current_frame = next(self.iterator)

    def render(self, output_data: OutputData) -> None:
        """Render the current frame to the render surface."""
        if self.current_frame is None:
            return
        render_surface = output_data.render_surfaces.get("color")
        if render_surface is None:
            return

        frame_width, frame_height = self.current_frame.size
        surface_width, surface_height = render_surface.get_dimensions()

        scale_width = surface_width / frame_width
        scale_height = surface_height / frame_height
        scale_factor = min(scale_width, scale_height)

        new_width = max(8, round(frame_width * scale_factor))
        new_height = max(8, round(frame_height * scale_factor))

        scaled_surface = RenderSurface(new_width, new_height)

        frame_rgb = self.current_frame.convert("RGB")
        frame_pixels = frame_rgb.resize((new_width, new_height))
        frame_array = np.asarray(frame_pixels, dtype=np.float32) / 255.0
        scaled_surface.pixels[:, :, :] = frame_array

        # Center the scaled surface on the render surface
        x_offset = (surface_width - new_width) // 2
        y_offset = (surface_height - new_height) // 2

        render_surface.pixels[
            y_offset : y_offset + new_height,
            x_offset : x_offset + new_width,
            :,
        ] = scaled_surface.pixels

    def finalize(self) -> None:
        """Finalize the image renderer."""
        if self.image is not None:
            self.image.close()
