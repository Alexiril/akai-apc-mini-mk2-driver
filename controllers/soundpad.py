"""Module for the IdleLighter controller."""

from math import ceil
from threading import Lock

from numpy import abs as np_abs
from numpy import arange, clip, float32, float64, pi, sin, zeros
from numpy.typing import NDArray

from base.color import Color
from base.controller import Controller
from base.inputs import Control
from base.music_data import NOTES, SCALES, TNote, TScale, build_scale_octaves_line, get_note_frequency
from io_drivers.mk2_driver import Mk2Driver

__all__ = ["Soundpad"]


class Soundpad(Controller):
    """A simple controller that lights up pads when they are clicked."""

    DEFAULT_SCALE = "major"
    DEFAULT_ROOT = "C"
    DEFAULT_PAGE = 4
    DEFAULT_SOUND_ROUTE = "master"
    DEFAULT_SOUND_BLOCKSIZE = 512
    DEFAULT_SOUND_CHANNELS = 1
    DEFAULT_SOUND_SAMPLERATE = 96000

    ATTACK_DURATION_SECONDS = 0.1
    RELEASE_DURATION_SECONDS = 0.1
    MIX_GAIN_SMOOTHING = 0.05

    class WaveSettings:
        """Settings for a wave audio source."""

        def __init__(self, frequency: float, amplitude: float, triangle_mix: float) -> None:
            self.frequency = frequency
            self.amplitude = amplitude
            self.triangle_mix = triangle_mix
            self.phase = 0.0
            self.samples_generated = 0
            self.is_releasing = False
            self.release_samples_generated = 0

        def start_release(self) -> None:
            """Start the release phase of the wave."""
            if not self.is_releasing:
                self.is_releasing = True
                self.release_samples_generated = 0

    def __init__(self) -> None:
        super().__init__()
        self.rainbow_grid: list[list[Color]] = self.build_rainbow_grid()

        self.enabled_waves: dict[Control, Soundpad.WaveSettings] = {}
        self.enabled_waves_are_busy = Lock()
        self.mix_gain = 1.0

        self.current_scale: TScale = self.settings.get("scale", self.DEFAULT_SCALE)
        self.current_root_note: TNote = self.settings.get("root", self.DEFAULT_ROOT)
        self.current_note_page: int = self.settings.get("page", self.DEFAULT_PAGE)
        self.sound_route: str = self.settings.get("sound-route", self.DEFAULT_SOUND_ROUTE)
        self.sound_channels: int = self.settings.get("sound-channels", self.DEFAULT_SOUND_CHANNELS)
        self.sound_samplerate: int = self.settings.get("sound-samplerate", self.DEFAULT_SOUND_SAMPLERATE)
        self.sound_blocksize: int = self.DEFAULT_SOUND_BLOCKSIZE

    def initialize(self) -> None:
        if "sound-blocksize" not in self.settings and self.application is not None:
            frames_per_update = self.sound_samplerate * self.application.fixed_delta_time
            self.sound_blocksize = max(1, int(ceil(frames_per_update)))

        self.application.inputs.listen_for_action("Next Page", self.move_note_page_up)
        self.application.inputs.listen_for_action("Previous Page", self.move_note_page_down)
        self.application.inputs.listen_for_action("Next Scale", self.move_scale_left)
        self.application.inputs.listen_for_action("Previous Scale", self.move_scale_right)
        self.application.inputs.listen_for_action("Next Root", self.move_root_note_up)
        self.application.inputs.listen_for_action("Previous Root", self.move_root_note_down)

    def update(self) -> None:
        for control in range(Control.GENERIC_BUTTON_0.value, Control.GENERIC_BUTTON_63.value + 1):
            if self.application.inputs.is_active(Control(control)):
                with self.enabled_waves_are_busy:
                    if Control(control) not in self.enabled_waves:
                        scale_notes = build_scale_octaves_line(self.current_root_note, self.current_scale)
                        note_index = min(control % 8 + (self.current_note_page * 8), len(scale_notes) - 1)
                        self.enabled_waves[Control(control)] = Soundpad.WaveSettings(
                            frequency=get_note_frequency(scale_notes[note_index]),
                            amplitude=0.5,
                            triangle_mix=(control // 8) / 7.0,
                        )
                        self.application.put_log(f"Playing note: {scale_notes[note_index]}")
                    else:
                        wave = self.enabled_waves[Control(control)]
                        wave.is_releasing = False
                        wave.release_samples_generated = 0
            elif self.application.inputs.is_passive(Control(control)):
                with self.enabled_waves_are_busy:
                    if Control(control) in self.enabled_waves:
                        self.enabled_waves[Control(control)].start_release()

        output_data = self.application.output_data

        render_surface = output_data.render_surfaces.get("color")
        if render_surface is None:
            return

        render_surface.clear()
        for control in range(Control.GENERIC_BUTTON_0.value, Control.GENERIC_BUTTON_63.value + 1):
            if self.application.inputs.is_active(Control(control)):
                x = control % 8
                y = 7 - (control // 8)
                render_surface.set_pixel(x, y, self.rainbow_grid[y][x])
        ui_button_states: dict[int, Mk2Driver.LEDState] = {}
        for control in range(Control.UI_BUTTON_0.value, Control.UI_BUTTON_15.value + 1):
            if self.application.inputs.is_active(Control(control)):
                ui_button_states[Control(control)] = Mk2Driver.LEDState.ON
            else:
                ui_button_states[Control(control)] = Mk2Driver.LEDState.OFF
        if len(ui_button_states) > 0:
            output_data.fields["ui_button_states"] = ui_button_states

        output_data.sound_data[self.sound_route] = self.get_audio(self.sound_blocksize, self.sound_channels)

    def build_rainbow_grid(self) -> list[list[Color]]:
        """Build an 8x8 grid of rainbow colors."""
        grid: list[list[Color]] = []
        for row in range(8):
            grid_row: list[Color] = []
            for col in range(8):
                hue = (col / 8) + (row / 8) / 2
                hue = hue % 1.0
                saturation = 1.0
                brightness = 1.0
                grid_row.append(Color.from_hsv(hue, saturation, brightness))
            grid.append(grid_row)
        return grid

    def get_audio(self, frames: int, channels: int) -> NDArray:
        """Generate sine wave as audio output."""
        with self.enabled_waves_are_busy:
            waves_snapshot = list(self.enabled_waves.items())
        if len(waves_snapshot) == 0:
            return zeros((frames, channels), dtype=float32)

        samplerate = self.sound_samplerate
        attack_samples = int(self.ATTACK_DURATION_SECONDS * samplerate)
        release_samples = int(self.RELEASE_DURATION_SECONDS * samplerate)
        frame_offsets = arange(frames, dtype=float64)

        output: NDArray = zeros((frames, channels), dtype=float32)
        state_updates: list[tuple[Control, float, int, int, bool]] = []

        for control, wave_settings in waves_snapshot:
            frequency = wave_settings.frequency
            amplitude = wave_settings.amplitude
            triangle_mix = wave_settings.triangle_mix
            omega = 2 * pi * frequency / samplerate
            samples = wave_settings.phase + omega * frame_offsets
            sine_wave = sin(samples)
            normalized = (samples % (2 * pi)) / (2 * pi)
            triangle_wave = 2.0 * np_abs(2.0 * normalized - 1.0) - 1.0
            mix = clip(triangle_mix, 0.0, 1.0)
            blended_wave = (1.0 - mix) * sine_wave + mix * triangle_wave

            if attack_samples > 0 and wave_settings.samples_generated < attack_samples:
                sample_positions = wave_settings.samples_generated + frame_offsets
                attack_envelope = clip(sample_positions / attack_samples, 0.0, 1.0)
            else:
                attack_envelope = 1.0

            if wave_settings.is_releasing:
                if release_samples > 0:
                    release_positions = wave_settings.release_samples_generated + frame_offsets
                    release_envelope = 1.0 - clip(release_positions / release_samples, 0.0, 1.0)
                else:
                    release_envelope = 0.0
            else:
                release_envelope = 1.0

            envelope = attack_envelope * release_envelope
            output[:, 0] += amplitude * blended_wave * envelope

            new_phase = (wave_settings.phase + omega * frames) % (2 * pi)
            new_samples_generated = wave_settings.samples_generated + frames
            new_release_samples_generated = (
                wave_settings.release_samples_generated + frames
                if wave_settings.is_releasing
                else wave_settings.release_samples_generated
            )
            release_finished = wave_settings.is_releasing and (
                release_samples == 0 or new_release_samples_generated >= release_samples
            )
            state_updates.append(
                (control, new_phase, new_samples_generated, new_release_samples_generated, release_finished)
            )

        peak = float(np_abs(output[:, 0]).max(initial=0.0))
        if peak > 1e-9:
            target_gain = min(1.0, 1.0 / peak)
        else:
            target_gain = 1.0

        previous_gain = self.mix_gain
        if target_gain < previous_gain:
            self.mix_gain = target_gain
        else:
            self.mix_gain = previous_gain + (target_gain - previous_gain) * self.MIX_GAIN_SMOOTHING

        if abs(self.mix_gain - previous_gain) < 1e-6:
            output *= self.mix_gain
        else:
            gain_span = self.mix_gain - previous_gain
            if frames == 1:
                ramp = float32([self.mix_gain])
            else:
                ramp = (previous_gain + (gain_span * (frame_offsets / float(frames - 1)))).astype(float32)
            output *= ramp[:, None]

        output.clip(-1.0, 1.0, out=output)

        with self.enabled_waves_are_busy:
            for (
                control,
                new_phase,
                new_samples_generated,
                new_release_samples_generated,
                release_finished,
            ) in state_updates:
                wave_settings = self.enabled_waves.get(control)
                if wave_settings is None:
                    continue
                wave_settings.phase = new_phase
                wave_settings.samples_generated = new_samples_generated
                if wave_settings.is_releasing:
                    wave_settings.release_samples_generated = new_release_samples_generated
                    if release_finished:
                        self.enabled_waves.pop(control, None)

        return output

    def move_note_page_up(self) -> None:
        """Move the note page up."""
        self.current_note_page += 1
        self.application.put_log(f"Current note page: {self.current_note_page}")

    def move_note_page_down(self) -> None:
        """Move the note page down."""
        self.current_note_page -= 1
        self.application.put_log(f"Current note page: {self.current_note_page}")

    def move_scale_left(self) -> None:
        """Move the scale to the left."""
        current_index = SCALES.index(self.current_scale)
        new_index = (current_index - 1) % len(SCALES)
        self.current_scale = SCALES[new_index]
        self.application.put_log(f"Current scale: {self.current_scale}")

    def move_scale_right(self) -> None:
        """Move the scale to the right."""
        current_index = SCALES.index(self.current_scale)
        new_index = (current_index + 1) % len(SCALES)
        self.current_scale = SCALES[new_index]
        self.application.put_log(f"Current scale: {self.current_scale}")

    def move_root_note_up(self) -> None:
        """Move the root note up."""
        current_index = NOTES.index(self.current_root_note)
        new_index = (current_index + 1) % len(NOTES)
        self.current_root_note = NOTES[new_index]
        self.application.put_log(f"Current root note: {self.current_root_note}")

    def move_root_note_down(self) -> None:
        """Move the root note down."""
        current_index = NOTES.index(self.current_root_note)
        new_index = (current_index - 1) % len(NOTES)
        self.current_root_note = NOTES[new_index]
        self.application.put_log(f"Current root note: {self.current_root_note}")
