"""Module defining output thread type"""

from copy import deepcopy
from queue import Empty, Full, Queue
from time import perf_counter_ns, sleep
from typing import TYPE_CHECKING
from base.application_thread import ApplicationThread
from base.output_data import OutputData

if TYPE_CHECKING:
    from base.application import Application


class OutputThread(ApplicationThread):
    """Thread to handle output"""

    def __init__(self, application: "Application") -> None:
        super().__init__(application)
        self.framed_output: Queue[OutputData] = Queue(1)

    def run(self) -> None:
        """Run the output thread."""
        while self.application.running:
            started = perf_counter_ns()
            try:
                output = self.framed_output.get(timeout=self.application.output_delta_time)
            except Empty:
                output = None

            if output is not None:
                for io in self.application.pipeline.io_devices:
                    io.output(output)

            worked = perf_counter_ns() - started
            remaining = self.application.output_delta_time - (worked / 1_000_000_000.0)
            if remaining > 0.001:
                sleep(remaining)

    def in_frame_update(self) -> None:
        snapshot = self.application.output_data
        frame = OutputData(
            fields=deepcopy(snapshot.fields),
            render_surfaces=snapshot.render_surfaces,
            sound_data={route: block.copy() for route, block in snapshot.sound_data.items()},
        )

        try:
            self.framed_output.put_nowait(frame)
        except Full:
            try:
                _ = self.framed_output.get_nowait()
            except Empty:
                pass
            self.framed_output.put_nowait(frame)
