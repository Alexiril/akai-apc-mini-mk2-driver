"""Module defining sounddevice driver"""

from collections import deque
from math import ceil
from threading import Lock

from numpy import ascontiguousarray, float32
from numpy.typing import NDArray
from sounddevice import CallbackFlags, OutputStream, stop as sd_stop

from base.io_driver import IO
from base.output_data import OutputData


class SounddeviceDriver(IO):
    """Sound output device"""

    DEFAULT_CHANNELS = 1
    DEFAULT_SAMPLERATE = 96000  # Hz
    DEFAULT_BLOCKSIZE = 512
    DEFAULT_LATENCY = "high"
    DEFAULT_LISTEN_ROUTE = "master"
    QUEUED_BLOCKS = 12

    def __init__(self) -> None:
        super().__init__()
        self.output_stream: OutputStream | None = None
        self.listen_route: str = self.DEFAULT_LISTEN_ROUTE
        self.blocksize: int = self.DEFAULT_BLOCKSIZE
        self.channels: int = self.DEFAULT_CHANNELS
        self.samplerate: int = self.DEFAULT_SAMPLERATE
        self._pending_blocks: deque[NDArray[float32]] = deque(maxlen=self.QUEUED_BLOCKS)
        self._pending_lock = Lock()

    def _recommended_blocksize(self) -> int:
        if self.application is None:
            return self.DEFAULT_BLOCKSIZE
        frames_per_update = self.samplerate * self.application.fixed_delta_time
        return max(1, int(ceil(frames_per_update)))

    def initialize(self) -> None:
        channels = self.settings.get("channels")
        samplerate = self.settings.get("samplerate")
        blocksize = self.settings.get("blocksize")

        self.channels = int(channels or self.DEFAULT_CHANNELS)
        self.samplerate = int(samplerate or self.DEFAULT_SAMPLERATE)

        if blocksize is None:
            blocksize = self._recommended_blocksize()

        self.blocksize = int(blocksize)

        self.output_stream = OutputStream(
            channels=self.channels,
            samplerate=self.samplerate,
            blocksize=self.blocksize,
            latency=self.settings.get("latency", self.DEFAULT_LATENCY),
            dtype="float32",
            callback=self._callback,
        )
        self.output_stream.start()
        self.listen_route = self.settings.get("listen-route", self.DEFAULT_LISTEN_ROUTE)

    def output(self, output_data: OutputData) -> None:
        if self.output_stream is None:
            return

        sd = output_data.sound_data.get(self.listen_route)
        if sd is None:
            return

        if sd.ndim == 1:
            sd = sd[:, None]

        if sd.shape[1] != self.channels:
            if sd.shape[1] == 1:
                sd = sd.repeat(self.channels, axis=1)
            else:
                sd = sd[:, : self.channels]

        if sd.shape[0] != self.blocksize and self.application is not None:
            # Stream expects roughly one frame-chunk per application frame to avoid underruns.
            self.application.put_log(
                f"Sound chunk size {sd.shape[0]} does not match driver blocksize {self.blocksize}."
            )

        block = ascontiguousarray(sd, dtype=float32)
        block.clip(-1.0, 1.0, out=block)

        with self._pending_lock:
            if len(self._pending_blocks) == self.QUEUED_BLOCKS:
                self._pending_blocks.popleft()
            self._pending_blocks.append(block)

    def finalize(self) -> None:
        if self.output_stream is None:
            return

        if self.output_stream.active:
            self.output_stream.stop()
        self.output_stream.close()
        self.output_stream = None
        with self._pending_lock:
            self._pending_blocks.clear()
        sd_stop()

    def _callback(self, outdata: NDArray[float32], frames: int, _time, status: CallbackFlags) -> None:
        _ = _time
        if status and self.application is not None:
            if status.output_overflow:
                self.application.put_log("Sounddevice driver reported output overflow.")
            if status.output_underflow:
                self.application.put_log("Sounddevice driver reported output underflow.")

        block: NDArray[float32] | None = None
        with self._pending_lock:
            if self._pending_blocks:
                block = self._pending_blocks.popleft()

        if block is None:
            outdata.fill(0)
            return

        if block.shape[0] == frames:
            outdata[:] = block
            return

        if block.shape[0] > frames:
            outdata[:] = block[:frames]
            remainder = block[frames:]
            with self._pending_lock:
                self._pending_blocks.appendleft(remainder)
            return

        outdata.fill(0)
        outdata[: block.shape[0]] = block
