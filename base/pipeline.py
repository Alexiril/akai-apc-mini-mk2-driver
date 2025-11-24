"""Module definining application pipeline"""

from typing import TYPE_CHECKING

from base.controller import Controller
from base.io_driver import IO
from controllers.soundpad import Soundpad
from io_drivers.mk2_driver import Mk2Driver
from io_drivers.sounddevice_driver import SounddeviceDriver

if TYPE_CHECKING:
    from base.application import Application


__all__ = ["Pipeline"]


class Pipeline:
    """System that run other controllers depending on JSON config"""

    def __init__(self, application: "Application") -> None:
        self.application = application
        self.controllers: list[Controller] = [Soundpad()]
        self.io_devices: list[IO] = [Mk2Driver(), SounddeviceDriver()]

    def initialize(self) -> None:
        """Initialize all controllers in the pipeline."""
        for component in (*self.controllers, *self.io_devices):
            component.set_application(self.application).set_settings({}).initialize()

    def update(self) -> None:
        """Update all controllers in the pipeline."""
        for controller in self.controllers:
            controller.update()

    def finalize(self) -> None:
        """Finalize all controllers in the pipeline."""
        for component in (*self.controllers, *self.io_devices):
            component.finalize()
