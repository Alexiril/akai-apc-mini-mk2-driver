"""
Module defining Vector type
"""

from random import uniform as rd_uniform
from typing import Any, Generic, TypeVar, overload

T = TypeVar("T", int, float)


__all__ = ["Vector"]


class Vector(Generic[T]):
    """Represents an 4d vector."""

    _self_type: "type[Vector[T]]"

    ATTRIBUTE_MAPPING = {
        "x": "_x",
        "y": "_y",
        "z": "_z",
        "w": "_w",
        "r": "_x",
        "g": "_y",
        "b": "_z",
        "a": "_w",
    }

    def __init__(self, x: T = 0, y: T = 0, z: T = 0, w: T = 0) -> None:
        super().__setattr__("_self_type", type(self))
        self._x = x
        self._y = y
        self._z = z
        self._w = w

    def __repr__(self) -> str:
        return f"Vector(x={self._x}, y={self._y}, z={self._z}, w={self._w})"

    def __eq__(self, value: "Vector[T]") -> bool:
        if not isinstance(value, Vector):
            return False
        return (
            abs(self._x - value._x) < 1e-6
            and abs(self._y - value._y) < 1e-6
            and abs(self._z - value._z) < 1e-6
            and abs(self._w - value._w) < 1e-6
        )

    # little bit of lovely dynamic magic (same stuff with static properties takes ~5k LOC)
    def __getattribute__(self, name: str) -> Any:
        if name in (
            "_x",
            "_y",
            "_z",
            "_w",
            "ATTRIBUTE_MAPPING",
        ):
            return super().__getattribute__(name)

        if all(c in ("x", "y", "z", "w", "r", "g", "b", "a") for c in name):
            if len(name) == 1:
                return super().__getattribute__(self.ATTRIBUTE_MAPPING[name])
            return self._self_type(*(self.__getattribute__(self.ATTRIBUTE_MAPPING[c]) for c in name))

        return super().__getattribute__(name)

    def __setattr__(self, name: str, value: Any) -> None:
        if name in (
            "_x",
            "_y",
            "_z",
            "_w",
        ):
            if not isinstance(value, (int, float)):
                raise AttributeError(f"Attribute {name} must have value of type int or float")
            super().__setattr__(name, value)
            return

        if all(c in ("x", "y", "z", "w", "r", "g", "b", "a") for c in name):
            if not isinstance(value, Vector) and (not isinstance(value, tuple) or len(value) != len(name)):
                raise AttributeError(f"Unmatched values for {name} - {value}")
            for i, c in enumerate(name):
                super().__setattr__(self.ATTRIBUTE_MAPPING[c], value[i])
            return

        raise AttributeError(f"Cannot set vector attribute {name}")

    def __getitem__(self, index: int) -> T:
        return (self._x, self._y, self._z, self._w)[index]

    def __setitem__(self, index: int, value: T) -> None:
        if index % 4 == 0:
            self._x = value
        elif index % 4 == 1:
            self._y = value
        elif index % 4 == 2:
            self._z = value
        elif index % 4 == 3:
            self._w = value

    def __add__(self, other: "Vector[T] | tuple[T, ...]") -> "Vector[T]":
        if isinstance(other, tuple):
            other = Vector.from_tuple(other)
        return self._self_type(
            self._x + other._x,
            self._y + other._y,
            self._z + other._z,
            self._w + other._w,
        )

    def __neg__(self) -> "Vector[T]":
        return self._self_type(
            -self._x,
            -self._y,
            -self._z,
            -self._w,
        )

    def __sub__(self, other: "Vector[T] | tuple[T, ...]") -> "Vector[T]":
        if isinstance(other, tuple):
            other = self._self_type.from_tuple(other)
        return self + (-other)

    @overload
    def __mul__(self, other: T) -> "Vector[T]":
        """Scale vector by scalar."""

    @overload
    def __mul__(self, other: "Vector[T] | tuple[T, ...]") -> "T":
        """Dot product of two vectors."""

    def __mul__(self, other: "T | Vector[T] | tuple[T, ...]") -> "T | Vector[T]":
        if isinstance(other, tuple):
            other = self._self_type.from_tuple(other)
        if isinstance(other, Vector):
            return self._x * other._x + self._y * other._y + self._z * other._z + self._w * other._w
        return self._self_type(
            self._x * other,
            self._y * other,
            self._z * other,
            self._w * other,
        )

    def __truediv__(self, scalar: T) -> "Vector[T]":
        return self._self_type(
            self._x / scalar,
            self._y / scalar,
            self._z / scalar,
            self._w / scalar,
        )

    def cross(self, other: "Vector[T] | tuple[T, ...]") -> "Vector[T]":
        """
        Cross product of two 3 dimensional vectors.
        Be careful - it ignores W value, and requires Z.
        """
        if isinstance(other, tuple):
            other = self._self_type.from_tuple(other)
        return self._self_type(
            self._y * other.z - self._z * other.y,
            self._z * other.x - self._x * other.z,
            self._x * other.y - self._y * other.x,
        )

    def shift_to_positive(self) -> "Vector[T]":
        """Returns new vector shifted to positive space compared to self."""
        negative_offset = min(self._x, self._y, self._z, self._w, 0)
        return self._self_type(
            self._x - negative_offset,
            self._y - negative_offset,
            self._z - negative_offset,
            self._w - negative_offset,
        )

    def normalized(self) -> "Vector[T]":
        """Returns new normalized vector (with magnitude of one)."""
        magnitude = self.magnitude()
        if magnitude < 1e-6:
            return self._self_type(0, 0, 0, 0)
        return self / magnitude

    def magnitude(self) -> float:
        """Returns magnitude (length) of the vector."""
        return self.sqr_magnitude() ** 0.5

    def sqr_magnitude(self) -> float:
        """
        Returns squared magnitude of the vector
        (faster than normal magnitude, because of lack of square root operation)
        """
        return self._x**2 + self._y**2 + self._z**2 + self._w**2

    def distance_to(self, other: "Vector[T] | tuple[T, ...]") -> float:
        """Returns distance to another vector."""
        if isinstance(other, tuple):
            other = self._self_type.from_tuple(other)
        return (self - other).magnitude()

    def round(self) -> "Vector[int]":
        """Returns new vector with rounded components."""
        return self._self_type(
            round(self._x),
            round(self._y),
            round(self._z),
            round(self._w),
        )

    def to_tuple2(self) -> tuple[T, T]:
        """Make tuple out of XY (RG) attributes"""
        return (self._x, self._y)

    def to_tuple3(self) -> tuple[T, T, T]:
        """Make tuple out of XYZ (RGB) attributes"""
        return (self._x, self._y, self._z)

    def to_tuple4(self) -> tuple[T, T, T, T]:
        """Make tuple out of XYZW (RGBA) attributes"""
        return (self._x, self._y, self._z, self._w)

    @classmethod
    def from_tuple(cls: "type[Vector[T]]", values: tuple[T, ...]) -> "Vector[T]":
        """Make vector from tuple of ints or floats"""
        if not 1 < len(values) < 5:
            raise ValueError(f"Cannot make vector from {values}")
        return cls(*values)

    @classmethod
    def random_uniform(cls: "type[Vector[T]]", low: T = 0, high: T = 0) -> "Vector[T]":
        """Generate a random vector with each component uniformly sampled between low and high."""
        if low > high:
            raise ValueError("Low must be less than or equal to high")

        return cls(
            rd_uniform(low, high),
            rd_uniform(low, high),
            rd_uniform(low, high),
            rd_uniform(low, high),
        )
