"""Module defining the main application loop."""

from os import getenv
from queue import Full, Queue
from time import perf_counter_ns, sleep
from traceback import format_exc

from dotenv import load_dotenv

from base.application_thread import ApplicationThread
from base.output_data import OutputData
from base.pipeline import Pipeline
from base.inputs import Inputs
from base.render_surface import RenderSurface
from threads.input_thread import InputThread
from threads.logs_thread import LogsThread
from threads.output_thread import OutputThread


__all__ = ["Application"]


class Application:
    """Main application class."""

    MAX_QUEUE_SIZE = 8192

    def __init__(self) -> None:
        load_dotenv()

        fps: int = int(getenv("FPS", "30"))
        rendering_width: int = int(getenv("WIDTH", "8"))
        rendering_height: int = int(getenv("HEIGHT", "8"))
        debug_events: bool = getenv("DEBUG_EVENTS", "0") == "1"
        debug_inputs: bool = getenv("DEBUG_INPUTS", "0") == "1"

        self.inputs: Inputs = Inputs(self, debug_inputs)

        self.threads: list[ApplicationThread] = [
            InputThread(self, debug_events),
            OutputThread(self),
            LogsThread(self),
        ]

        self.pipeline: Pipeline = Pipeline(self)

        self.output_data: OutputData = OutputData({}, {"color": RenderSurface(rendering_width, rendering_height)}, {})

        self.logs: Queue[str] = Queue(self.MAX_QUEUE_SIZE)

        # Calculate fixed delta time based on static FPS
        self.fixed_delta_time: float = 1.0 / fps
        self.real_delta_time: float = self.fixed_delta_time

        self.output_delta_time: float = self.fixed_delta_time / 3
        self.input_delta_time: float = self.fixed_delta_time

        self.running: bool = True

    def run(self) -> None:
        """Run the main application loop."""
        try:
            self.pipeline.initialize()
            for thread in self.threads:
                thread.start()
            while self.running:
                frame_start_time: int = perf_counter_ns()
                for thread in self.threads:
                    thread.in_frame_update()
                self.inputs.process_input_actions()
                self.pipeline.update()
                self.inputs.clear_for_new_frame()

                work_duration_seconds = (perf_counter_ns() - frame_start_time) / 1_000_000_000.0
                remaining_time = self.fixed_delta_time - work_duration_seconds
                if remaining_time > 0:
                    sleep(remaining_time)

                frame_end_time: int = perf_counter_ns()
                self.real_delta_time = (frame_end_time - frame_start_time) / 1_000_000_000.0
        except Exception:  # pylint: disable=broad-except
            self.put_log("Application encountered an error.")
            self.put_log(format_exc())
        finally:
            self.running = False
            for thread in self.threads:
                if not thread.is_alive():
                    continue
                thread.join()
            self.pipeline.finalize()

    def put_log(self, message: str) -> None:
        """Put a log message into the logs queue."""
        try:
            self.logs.put_nowait(message)
        except Full:
            pass
