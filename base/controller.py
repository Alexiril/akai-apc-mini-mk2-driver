"""Module defining a rendering component."""

from base.pipeline_component import PipelineComponent


__all__ = ["Controller"]


class Controller(PipelineComponent):
    """A controller that can be added to a pipeline."""

    def update(self) -> None:
        """Update the controller's state."""
