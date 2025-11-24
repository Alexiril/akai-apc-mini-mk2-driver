"""Module defining logs thread type"""

from queue import Empty
from time import sleep

from base.application_thread import ApplicationThread


class LogsThread(ApplicationThread):
    """Thread to handle logs output."""

    def run(self) -> None:
        """Run the logs output thread."""
        while self.application.running:
            try:
                for _ in range(self.application.logs.qsize()):
                    print(self.application.logs.get_nowait())
            except Empty:
                pass
            sleep(self.application.fixed_delta_time)
