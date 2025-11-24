"""Module defining event-related classes and functions."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from base.inputs import Control


__all__ = ["Event", "QuitEvent", "ButtonPressedEvent", "ButtonReleasedEvent", "ControlChangedEvent"]


@dataclass(unsafe_hash=True)
class Event:
    """Base class for events."""

    source: str

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(source={self.source})"


@dataclass(unsafe_hash=True)
class QuitEvent(Event):
    """Event representing a quit action."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(source={self.source})"


@dataclass(unsafe_hash=True)
class ButtonPressedEvent(Event):
    """Event representing a button press."""

    control: "Control"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(source={self.source}, control={self.control})"


@dataclass(unsafe_hash=True)
class ButtonReleasedEvent(Event):
    """Event representing a button release."""

    control: "Control"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(source={self.source}, control={self.control})"


@dataclass(unsafe_hash=True)
class ControlChangedEvent(Event):
    """Event representing a control change."""

    control: "Control"
    value: float
    """Value *should* be between 0.0 and 1.0."""

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(source={self.source}, control={self.control}, value={self.value})"
