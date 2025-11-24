"""Module defining application thread base"""

from threading import Thread
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from base.application import Application


class ApplicationThread(Thread):
    """Base thread type with linked application"""

    def __init__(self, application: "Application") -> None:
        super().__init__()
        self.application = application
        self.daemon = True

    def in_frame_update(self) -> None:
        """ATTENTION: THIS FUNCTION RUNS FROM THE MAIN THREAD, NOT INPUT THREAD"""
