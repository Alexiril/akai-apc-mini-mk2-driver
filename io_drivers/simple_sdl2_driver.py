"""Module defining a window surface controller."""

from collections.abc import Generator
from ctypes import byref, c_int, c_void_p, memmove

import numpy as np
from numpy import uint8
from sdl2 import (
    SDL_KEYDOWN,
    SDL_KEYUP,
    SDL_PIXELFORMAT_ARGB8888,
    SDL_QUIT,
    SDL_RENDERER_ACCELERATED,
    SDL_RENDERER_PRESENTVSYNC,
    SDL_TEXTUREACCESS_STREAMING,
    SDL_CreateTexture,
    SDL_DestroyTexture,
    SDL_KeyboardEvent,
    SDL_LockTexture,
    SDL_RenderCopy,
    SDL_UnlockTexture,
)
from sdl2.ext import Color as Sdl2Color
from sdl2.ext import Renderer, Texture, Window
from sdl2.ext import get_events as sdl2_get_events
from sdl2.ext import init as sdl2_init
from sdl2.ext import quit as sdl2_quit
from sdl2.keycode import (
    SDLK_0,
    SDLK_1,
    SDLK_2,
    SDLK_3,
    SDLK_4,
    SDLK_5,
    SDLK_6,
    SDLK_7,
    SDLK_8,
    SDLK_9,
    SDLK_a,
    SDLK_b,
    SDLK_c,
    SDLK_d,
    SDLK_e,
    SDLK_f,
    SDLK_g,
    SDLK_h,
    SDLK_i,
    SDLK_j,
    SDLK_k,
    SDLK_l,
    SDLK_m,
    SDLK_n,
    SDLK_o,
    SDLK_p,
    SDLK_q,
    SDLK_r,
    SDLK_s,
    SDLK_t,
    SDLK_u,
    SDLK_v,
    SDLK_w,
    SDLK_x,
    SDLK_y,
    SDLK_z,
    SDLK_BACKQUOTE,
    SDLK_PERIOD,
    SDLK_COMMA,
    SDLK_COLON,
    SDLK_SEMICOLON,
    SDLK_UP,
    SDLK_DOWN,
    SDLK_LEFT,
    SDLK_RIGHT,
    SDLK_SPACE,
    SDLK_RETURN,
    SDLK_ESCAPE,
    SDLK_LSHIFT,
    SDLK_RSHIFT,
    SDLK_LCTRL,
    SDLK_RCTRL,
    SDLK_LALT,
    SDLK_RALT,
)

from base.event import ButtonPressedEvent, ButtonReleasedEvent, Event, QuitEvent
from base.inputs import Control
from base.io_driver import IO
from base.output_data import OutputData


__all__ = ["SimpleSDL2Driver"]


class SimpleSDL2Driver(IO):
    """A controller that manages a window surface."""

    INPUT_SOURCE = "Window Surface"

    def __init__(self) -> None:
        super().__init__()
        self.width: int = 512
        self.height: int = 512
        self.is_open: bool = False
        self.window: Window | None = None
        self.renderer: Renderer | None = None
        self.texture: Texture | None = None

    def initialize(self) -> None:
        """Initialize the window surface."""
        sdl2_init()
        self.window = Window("Window Surface", size=(self.width, self.height))
        self.renderer = Renderer(self.window, flags=SDL_RENDERER_ACCELERATED | SDL_RENDERER_PRESENTVSYNC)
        self.window.show()
        self.is_open = True
        self.texture = SDL_CreateTexture(
            self.renderer.renderer, SDL_PIXELFORMAT_ARGB8888, SDL_TEXTUREACCESS_STREAMING, self.width, self.height
        )
        if not self.texture:
            raise RuntimeError("Failed to create SDL2 texture for window surface.")

    def finalize(self) -> None:
        """Finalize the window surface."""
        self.is_open = False
        if self.texture:
            SDL_DestroyTexture(self.texture)
            self.texture = None
        if self.renderer:
            self.renderer = None
        if self.window:
            self.window = None

        sdl2_quit()

    def input(self) -> Generator[Event, None, None]:
        events = sdl2_get_events()
        for sdl_event in events:
            if sdl_event.type == SDL_QUIT:
                yield QuitEvent(source=self.INPUT_SOURCE)
            if sdl_event.type == SDL_KEYDOWN:
                yield ButtonPressedEvent(source=self.INPUT_SOURCE, control=self._map_keys(sdl_event.key))
            if sdl_event.type == SDL_KEYUP:
                yield ButtonReleasedEvent(source=self.INPUT_SOURCE, control=self._map_keys(sdl_event.key))

    def output(self, output_data: OutputData) -> None:
        """Render content to the window surface."""
        if not self.is_open:
            return

        render_surface = output_data.render_surfaces.get("color")
        if render_surface is None:
            return

        # downscale first to mk2 size
        pixel_data = render_surface.scale_to(8, 8).scale_to(self.width, self.height).pixels
        rgb_data = (pixel_data * 255).astype(uint8)
        bgr_data = rgb_data[:, :, ::-1]
        alpha_channel = np.full((self.height, self.width, 1), 255, dtype=uint8)
        converted_data = np.concatenate((bgr_data, alpha_channel), axis=2)

        pixels_ptr = c_void_p()
        pitch = c_int()
        if SDL_LockTexture(self.texture, None, byref(pixels_ptr), byref(pitch)) != 0:
            raise RuntimeError("Failed to lock SDL2 texture for window surface.")

        row_stride = self.width * 4  # bytes per row for ARGB8888
        if pitch.value == row_stride:
            memmove(pixels_ptr.value, converted_data.ctypes.data, converted_data.nbytes)
        else:
            # Texture rows can be padded; copy each row while honoring the pitch.
            for row in range(self.height):
                dest_offset = pixels_ptr.value + row * pitch.value
                src_offset = converted_data.ctypes.data + row * row_stride
                memmove(dest_offset, src_offset, row_stride)

        SDL_UnlockTexture(self.texture)

        self.renderer.clear(Sdl2Color(0, 0, 0, 255))
        SDL_RenderCopy(self.renderer.renderer, self.texture, None, None)
        self.renderer.present()

    def _map_keys(self, sdl_key: SDL_KeyboardEvent) -> Control:
        """Map SDL2 key codes to string representations."""
        keys_map: dict[int, Control] = {
            SDLK_0: Control.KEY_0,
            SDLK_1: Control.KEY_1,
            SDLK_2: Control.KEY_2,
            SDLK_3: Control.KEY_3,
            SDLK_4: Control.KEY_4,
            SDLK_5: Control.KEY_5,
            SDLK_6: Control.KEY_6,
            SDLK_7: Control.KEY_7,
            SDLK_8: Control.KEY_8,
            SDLK_9: Control.KEY_9,
            SDLK_a: Control.KEY_A,
            SDLK_b: Control.KEY_B,
            SDLK_c: Control.KEY_C,
            SDLK_d: Control.KEY_D,
            SDLK_e: Control.KEY_E,
            SDLK_f: Control.KEY_F,
            SDLK_g: Control.KEY_G,
            SDLK_h: Control.KEY_H,
            SDLK_i: Control.KEY_I,
            SDLK_j: Control.KEY_J,
            SDLK_k: Control.KEY_K,
            SDLK_l: Control.KEY_L,
            SDLK_m: Control.KEY_M,
            SDLK_n: Control.KEY_N,
            SDLK_o: Control.KEY_O,
            SDLK_p: Control.KEY_P,
            SDLK_q: Control.KEY_Q,
            SDLK_r: Control.KEY_R,
            SDLK_s: Control.KEY_S,
            SDLK_t: Control.KEY_T,
            SDLK_u: Control.KEY_U,
            SDLK_v: Control.KEY_V,
            SDLK_w: Control.KEY_W,
            SDLK_x: Control.KEY_X,
            SDLK_y: Control.KEY_Y,
            SDLK_z: Control.KEY_Z,
            SDLK_BACKQUOTE: Control.KEY_BACKQUOTE,
            SDLK_PERIOD: Control.KEY_PERIOD,
            SDLK_COMMA: Control.KEY_COMMA,
            SDLK_COLON: Control.KEY_COLON,
            SDLK_SEMICOLON: Control.KEY_SEMICOLON,
            SDLK_UP: Control.KEY_UP_ARROW,
            SDLK_DOWN: Control.KEY_DOWN_ARROW,
            SDLK_LEFT: Control.KEY_LEFT_ARROW,
            SDLK_RIGHT: Control.KEY_RIGHT_ARROW,
            SDLK_SPACE: Control.KEY_SPACE,
            SDLK_RETURN: Control.KEY_ENTER,
            SDLK_ESCAPE: Control.KEY_ESCAPE,
            SDLK_RSHIFT: Control.KEY_SHIFT,
            SDLK_LSHIFT: Control.KEY_SHIFT,
            SDLK_RCTRL: Control.KEY_CTRL,
            SDLK_LCTRL: Control.KEY_CTRL,
            SDLK_RALT: Control.KEY_ALT,
            SDLK_LALT: Control.KEY_ALT,
        }
        sym: int = sdl_key.keysym.sym
        if sym in keys_map:
            return keys_map[sym]
        return Control.UNKNOWN
