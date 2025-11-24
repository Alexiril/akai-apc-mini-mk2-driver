"""Module defining any device output data"""

from dataclasses import dataclass

from numpy import float32
from numpy.typing import NDArray

from base.color import Color
from base.render_surface import RenderSurface
from base.vector import Vector


@dataclass
class OutputData:
    """Represents the device output data"""

    # Yeah, could just do Any in value type
    fields: dict[str, Vector | Color | float | bool | str | dict | list | tuple]
    render_surfaces: dict[str, RenderSurface]
    sound_data: dict[str, NDArray[float32]]
