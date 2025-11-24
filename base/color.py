"""Module for color representation and manipulation."""

from colorsys import hls_to_rgb, hsv_to_rgb, rgb_to_hls, rgb_to_hsv

from base.vector import Vector


__all__ = ["Color"]


class Color(Vector[float]):
    """Represents an RGBA color."""

    def __repr__(self) -> str:
        return f"Color(r={self.r}, g={self.g}, b={self.b}, a={self.a})"

    def positive_normalized(self) -> "Color":
        """Normalize the color components to be between 0.0 and 1.0."""
        return self.shift_to_positive().normalized()

    def to_rgb(self) -> tuple[float, float, float]:
        """Get the RGB representation of the color."""
        normalized_color = self.positive_normalized()
        return (normalized_color.r, normalized_color.g, normalized_color.b)

    def to_rgb255(self) -> tuple[int, int, int]:
        """Get the RGB representation of the color scaled to 0-255."""
        normalized_color = self.positive_normalized()
        return (
            int(normalized_color.r * 255),
            int(normalized_color.g * 255),
            int(normalized_color.b * 255),
        )

    def to_hls(self) -> tuple[float, float, float]:
        """Get the HLS representation of the color."""
        normalized_color = self.positive_normalized()
        return rgb_to_hls(normalized_color.r, normalized_color.g, normalized_color.b)

    def to_hsv(self) -> tuple[float, float, float]:
        """Get the HSV representation of the color."""
        normalized_color = self.positive_normalized()
        return rgb_to_hsv(normalized_color.r, normalized_color.g, normalized_color.b)

    @classmethod
    def from_rgb(cls: "type[Color]", color_tuple: tuple[float, float, float]) -> "Color":
        """Create a Color from a tuple. Suppose that the color is already positive normalized."""
        return cls(*color_tuple)

    @classmethod
    def from_hls(cls: "type[Color]", hue: float, lightness: float, saturation: float) -> "Color":
        """Create a Color from HLS values."""
        if not 0.0 <= hue <= 1.0:
            raise ValueError("Hue must be between 0.0 and 1.0.")
        if not 0.0 <= lightness <= 1.0:
            raise ValueError("Lightness must be between 0.0 and 1.0.")
        if not 0.0 <= saturation <= 1.0:
            raise ValueError("Saturation must be between 0.0 and 1.0.")

        return cls(*hls_to_rgb(hue, lightness, saturation))

    @classmethod
    def from_hsv(cls: "type[Color]", hue: float, saturation: float, value: float) -> "Color":
        """Create a Color from HSV values."""
        if not 0.0 <= hue <= 1.0:
            raise ValueError("Hue must be between 0.0 and 1.0.")
        if not 0.0 <= saturation <= 1.0:
            raise ValueError("Saturation must be between 0.0 and 1.0.")
        if not 0.0 <= value <= 1.0:
            raise ValueError("Value must be between 0.0 and 1.0.")

        return cls(*hsv_to_rgb(hue, saturation, value))
