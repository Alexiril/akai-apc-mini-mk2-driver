"""Module defining input thread type"""

from queue import Empty, Full, Queue
from time import sleep
from typing import TYPE_CHECKING

from base.application_thread import ApplicationThread
from base.event import ButtonPressedEvent, ButtonReleasedEvent, ControlChangedEvent, Event, QuitEvent

if TYPE_CHECKING:
    from base.application import Application


class InputThread(ApplicationThread):
    """Thread to handle input events."""

    def __init__(self, application: "Application", debug_events: bool) -> None:
        super().__init__(application)
        self.events: Queue[Event] = Queue(self.application.MAX_QUEUE_SIZE)
        self.debug_events = debug_events

    def run(self) -> None:
        """Run the input thread."""
        while self.application.running:
            for io in self.application.pipeline.io_devices:
                try:
                    for event in io.input():
                        self.events.put_nowait(event)
                        if self.debug_events:
                            self.application.put_log(f"Produced event: {event}")
                        if isinstance(event, QuitEvent):
                            self.application.running = False
                except Full:
                    pass
            sleep(self.application.input_delta_time)

    def in_frame_update(self) -> None:
        try:
            for _ in range(self.events.qsize()):
                event = self.events.get_nowait()
                if isinstance(event, ControlChangedEvent):
                    self.application.inputs.update(event.control, event.value)
                elif isinstance(event, ButtonPressedEvent):
                    self.application.inputs.update(event.control, 1.0)
                elif isinstance(event, ButtonReleasedEvent):
                    self.application.inputs.update(event.control, 0.0)
        except Empty:
            pass
