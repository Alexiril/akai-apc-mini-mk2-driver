"""Module implementing the driver for the Akai APC mini mk2 device."""

from collections.abc import Generator
from enum import Enum
from queue import Empty, Queue
from threading import Thread
from time import sleep

from mido import Message
from mido.backends.backend import Backend
from mido.ports import BaseInput, BaseOutput

from base.color import Color
from base.event import ButtonPressedEvent, ButtonReleasedEvent, ControlChangedEvent, Event
from base.inputs import Control
from base.io_driver import IO
from base.output_data import OutputData

__all__ = ["Mk2Driver"]


class Mk2Driver(IO):
    """Driver for the Akai APC mini mk2 device."""

    PAD_RANGE = (0x00, 0x40)  # exclusive
    UI_RANGE = (0x64, 0x78)  # exclusive

    MIDI_SYSEX_START = 0xF0
    MANUFACTURER_ID = 0x47
    DEVICE_ID = 0x7F
    MODEL_ID = 0x4F
    MIDI_SYSEX_END = 0xF7

    INTRODUCTION_MESSAGE_ID = 0x60
    INTRODUCTION_RESPONSE_ID = 0x61

    PAD_COLORS_SETTING_ID = 0x24

    APPLICATION_SOFTWARE_VERSION = (0, 0, 0)

    INPUT_SOURCE = "APC mini mk2"

    class LEDState(Enum):
        """LED states for UI buttons."""

        OFF = 0
        ON = 1
        BLINKING = 2

    class OutputThread(Thread):
        """Thread for outputting leds data with queue"""

        def __init__(self, driver: "Mk2Driver") -> None:
            super().__init__()
            self.daemon = True
            self.driver = driver

        def run(self) -> None:
            while self.driver.output_thread_running:
                for _ in range(self.driver.output_queue.qsize()):
                    try:
                        message = self.driver.output_queue.get_nowait()
                        self.driver.output_port.send(Message.from_bytes(message))
                    except Empty:
                        pass
                sleep(self.driver.application.fixed_delta_time)

    def __init__(self) -> None:
        super().__init__()

        self.input_port: BaseInput | None = None
        self.output_port: BaseOutput | None = None

        self.output_queue: Queue[list[int]] = Queue(8192)
        self.output_thread_running: bool = True
        self.output_thread: Mk2Driver.OutputThread = Mk2Driver.OutputThread(self)

    def initialize(self) -> None:
        """Initialize the Mk2 driver."""
        backend = Backend()

        available_outputs = backend.get_output_names()
        for name in available_outputs:
            if "APC mini mk2" in name and "Contr" in name:
                self.output_port = backend.open_output(name)
                break

        if self.output_port is None:
            raise RuntimeError("APC mini mk2 output port not found.")

        available_inputs = backend.get_input_names()
        for name in available_inputs:
            if "APC mini mk2" in name and "Contr" in name:
                self.input_port = backend.open_input(name)
                break

        if self.input_port is None:
            raise RuntimeError("APC mini mk2 input port not found.")

        self._send_introduction()

        self._clear_device()

        self.output_thread.start()

    def finalize(self) -> None:
        """Finalize the Mk2 driver."""
        self._clear_device()
        self.output_thread_running = False
        if self.output_thread.is_alive():
            self.output_thread.join()
        if self.output_port is not None:
            self.output_port.close()

    def input(self) -> Generator[Event, None, None]:
        """Produce events from the Mk2 driver."""
        for message in self.input_port.iter_pending():
            try:
                if not isinstance(message, Message):
                    continue
                # do not support other message types for now
                if message.type == "note_on":
                    event = ButtonPressedEvent(self.INPUT_SOURCE, self._map_button(message.note))
                elif message.type == "note_off":
                    event = ButtonReleasedEvent(self.INPUT_SOURCE, self._map_button(message.note))
                elif message.type == "control_change":
                    event = ControlChangedEvent(
                        self.INPUT_SOURCE, self._map_control(message.control), message.value / 127.0
                    )
                elif message.type == "sysex":
                    # only introduction response supported for now
                    if not (
                        len(message.data) >= 4
                        and message.data[0] == Mk2Driver.MANUFACTURER_ID
                        and message.data[1] == Mk2Driver.DEVICE_ID
                        and message.data[2] == Mk2Driver.MODEL_ID
                        and message.data[3] == Mk2Driver.INTRODUCTION_RESPONSE_ID
                    ):
                        # ignore the rest of the sysex message for now
                        continue
                    faders_data = message.data[6:]
                    for i, x in enumerate(faders_data):
                        yield ControlChangedEvent(
                            self.INPUT_SOURCE,
                            Control(Control.SLIDER_CONTROL_0.value + i),
                            x / 127.0,
                        )
                    return
                else:
                    continue
                yield event
            except Exception:  # pylint: disable=broad-except
                continue  # drop event if queue is full or any other issue occurs

    def output(self, output_data: OutputData) -> None:
        """Render a frame onto the Mk2 device."""
        render_surface = output_data.render_surfaces.get("color")
        if render_surface is None:
            return

        scaled_surface = render_surface.scale_to(8, 8)

        colors = [scaled_surface.get_pixel(pad % 8, 7 - (pad // 8)) for pad in range(*Mk2Driver.PAD_RANGE)]
        self._send_pads_color(Mk2Driver.PAD_RANGE, colors)

        if output_data.fields.get("ui_button_states") is not None:
            ui_button_states: dict[Control, Mk2Driver.LEDState] = output_data.fields["ui_button_states"]
            ui_button_states_mapped: dict[int, Mk2Driver.LEDState] = {}
            for control, led_state in ui_button_states.items():
                # no mapping for first 8 UI buttons needed
                if Control.UI_BUTTON_0.value <= control.value <= Control.UI_BUTTON_7.value:
                    ui_button_states_mapped[control.value] = led_state

                # map remaining UI buttons
                if Control.UI_BUTTON_8.value <= control.value <= Control.UI_BUTTON_15.value:
                    ui_button_states_mapped[control.value - Control.UI_BUTTON_8.value + 0x70] = led_state

            for button in range(*Mk2Driver.UI_RANGE):
                if button not in ui_button_states_mapped:
                    continue
                led_state = ui_button_states_mapped.get(button, Mk2Driver.LEDState.OFF)
                self._send_ui_button_color(button, led_state)

    def _send_sysex(self, payload: list[int]) -> None:
        """Send a SysEx message with the given payload to the device."""
        if self.output_port is None:
            return

        sysex_message = (
            [self.MIDI_SYSEX_START, self.MANUFACTURER_ID, self.DEVICE_ID, self.MODEL_ID]
            + payload
            + [self.MIDI_SYSEX_END]
        )
        self.output_queue.put(sysex_message)

    def _split_byte(self, value: int) -> tuple[int, int]:
        """Split an 8-bit value into two MIDI-safe 7-bit chunks."""

        if not 0 <= value <= 0xFF:
            raise ValueError(f"Value {value} is outside 0-255 range")
        return (value >> 7) & 0x7F, value & 0x7F

    def _send_pads_color(self, pads: tuple[int, int], colors: list[Color]) -> None:
        """
        Send a color to a range of pads on the device.
        If length of pads/colors is greater or equal to 32, the message is split into multiple messages.
        """
        if self.output_port is None:
            return

        if pads[0] < 0 or pads[1] > 64 or pads[0] > pads[1]:
            raise ValueError(f"Invalid pad range: {pads}")

        if len(colors) != (pads[1] - pads[0]):
            raise ValueError(
                f"Number of colors ({len(colors)}) does "
                f"not match number of pads in range {pads} ({pads[1] - pads[0]})"
            )

        if len(colors) >= 32:
            # split into multiple messages with max 8 pads each
            messages_needed = (len(colors) + 7) // 8
            for i in range(messages_needed):
                start_index = i * 8
                end_index = min((i + 1) * 8, len(colors))
                self._send_pads_color(
                    (pads[0] + start_index, pads[0] + end_index),
                    colors[start_index:end_index],
                )
            return

        blocks = []
        for i, color in enumerate(colors):
            pad_index = pads[0] + i
            r, g, b = color.to_rgb255()
            blocks.extend([pad_index, pad_index, *self._split_byte(r), *self._split_byte(g), *self._split_byte(b)])

        length = len(blocks)
        length_msb, length_lsb = self._split_byte(length)
        blocks.insert(0, length_lsb)
        blocks.insert(0, length_msb)
        blocks.insert(0, self.PAD_COLORS_SETTING_ID)

        self._send_sysex(blocks)

    def _send_ui_button_color(self, button: int, led_state: LEDState) -> None:
        """Send a color to a specific UI button on the device."""
        if self.output_port is None:
            return

        # 0x90 is constant for UI buttons
        self.output_queue.put([0x90, button, led_state.value])

    def _send_introduction(self) -> None:
        """Send the introduction request to the device."""
        if self.output_port is None:
            return

        application_major, application_minor, application_patch = self.APPLICATION_SOFTWARE_VERSION

        self._send_sysex([0x60, 0x00, 0x04, 0x00, application_major, application_minor, application_patch])

    def _clear_device(self) -> None:
        """Clear all lights on the device."""
        if self.output_port is None:
            return

        self._send_pads_color(Mk2Driver.PAD_RANGE, [Color()] * 64)

        for button in range(*Mk2Driver.UI_RANGE):
            self._send_ui_button_color(button, Mk2Driver.LEDState.OFF)

    def _map_button(self, device_button_id: int) -> Control:
        """Map a device button ID to a Control enum value."""
        # no mapping for pads needed
        if device_button_id < 0x40:
            return Control(device_button_id)

        # no mapping for first 8 UI buttons needed
        if 0x64 <= device_button_id <= 0x6B:
            return Control(device_button_id)

        # map remaining UI buttons
        if 0x70 <= device_button_id <= 0x77:
            return Control(device_button_id - 0x70 + Control.UI_BUTTON_8.value)

        if device_button_id == 0x7A:
            return Control.UI_BUTTON_16

        return Control.UNKNOWN

    def _map_control(self, device_control_id: int) -> Control:
        """Map a device control ID to a Control enum value."""

        # map faders
        if 0x30 <= device_control_id <= 0x38:
            return Control(device_control_id - 0x30 + Control.SLIDER_CONTROL_0.value)

        return Control.UNKNOWN
