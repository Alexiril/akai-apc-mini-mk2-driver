"""The most basic pipeline component structure"""

from typing import TYPE_CHECKING, Any, Self

if TYPE_CHECKING:
    from base.application import Application


class PipelineComponent:
    """The basic application component"""

    # Remember, explicit is better than implicit.
    # That's exactly why we set application and settings
    #   implicitly under the hood - to make life harder.
    application: "Application" = None
    settings: dict[str, Any] = {}

    def set_application(self, application: "Application") -> Self:
        """Set the parent application for this component"""
        self.application = application
        return self

    def set_settings(self, settings: dict[str, Any]) -> Self:
        """Set settings for this component"""
        self.settings = settings
        return self

    def initialize(self) -> None:
        """Initialize the component"""

    def finalize(self) -> None:
        """Finalize the component"""
