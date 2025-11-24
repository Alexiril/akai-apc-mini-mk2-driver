"""Module definining an IO component"""

from collections.abc import Generator

from base.event import Event
from base.output_data import OutputData
from base.pipeline_component import PipelineComponent


__all__ = ["IO"]


class IO(PipelineComponent):
    """Input/output device handled by the application"""

    def input(self) -> Generator[Event, None, None]:
        """Produce events from device input"""
        return []

    def output(self, output_data: OutputData) -> None:
        """Write computed data to device output"""
