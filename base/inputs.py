"""Input models and controller bindings for the APC Mini MK2 driver."""

from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from base.application import Application


__all__ = ["Control", "InputAction", "Inputs"]


class Control(Enum):
    """Enumeration of controls on the device."""

    UNKNOWN = -1

    GENERIC_BUTTON_0 = 0
    GENERIC_BUTTON_1 = 1
    GENERIC_BUTTON_2 = 2
    GENERIC_BUTTON_3 = 3
    GENERIC_BUTTON_4 = 4
    GENERIC_BUTTON_5 = 5
    GENERIC_BUTTON_6 = 6
    GENERIC_BUTTON_7 = 7
    GENERIC_BUTTON_8 = 8
    GENERIC_BUTTON_9 = 9
    GENERIC_BUTTON_10 = 10
    GENERIC_BUTTON_11 = 11
    GENERIC_BUTTON_12 = 12
    GENERIC_BUTTON_13 = 13
    GENERIC_BUTTON_14 = 14
    GENERIC_BUTTON_15 = 15
    GENERIC_BUTTON_16 = 16
    GENERIC_BUTTON_17 = 17
    GENERIC_BUTTON_18 = 18
    GENERIC_BUTTON_19 = 19
    GENERIC_BUTTON_20 = 20
    GENERIC_BUTTON_21 = 21
    GENERIC_BUTTON_22 = 22
    GENERIC_BUTTON_23 = 23
    GENERIC_BUTTON_24 = 24
    GENERIC_BUTTON_25 = 25
    GENERIC_BUTTON_26 = 26
    GENERIC_BUTTON_27 = 27
    GENERIC_BUTTON_28 = 28
    GENERIC_BUTTON_29 = 29
    GENERIC_BUTTON_30 = 30
    GENERIC_BUTTON_31 = 31
    GENERIC_BUTTON_32 = 32
    GENERIC_BUTTON_33 = 33
    GENERIC_BUTTON_34 = 34
    GENERIC_BUTTON_35 = 35
    GENERIC_BUTTON_36 = 36
    GENERIC_BUTTON_37 = 37
    GENERIC_BUTTON_38 = 38
    GENERIC_BUTTON_39 = 39
    GENERIC_BUTTON_40 = 40
    GENERIC_BUTTON_41 = 41
    GENERIC_BUTTON_42 = 42
    GENERIC_BUTTON_43 = 43
    GENERIC_BUTTON_44 = 44
    GENERIC_BUTTON_45 = 45
    GENERIC_BUTTON_46 = 46
    GENERIC_BUTTON_47 = 47
    GENERIC_BUTTON_48 = 48
    GENERIC_BUTTON_49 = 49
    GENERIC_BUTTON_50 = 50
    GENERIC_BUTTON_51 = 51
    GENERIC_BUTTON_52 = 52
    GENERIC_BUTTON_53 = 53
    GENERIC_BUTTON_54 = 54
    GENERIC_BUTTON_55 = 55
    GENERIC_BUTTON_56 = 56
    GENERIC_BUTTON_57 = 57
    GENERIC_BUTTON_58 = 58
    GENERIC_BUTTON_59 = 59
    GENERIC_BUTTON_60 = 60
    GENERIC_BUTTON_61 = 61
    GENERIC_BUTTON_62 = 62
    GENERIC_BUTTON_63 = 63

    UI_BUTTON_0 = 100
    UI_BUTTON_1 = 101
    UI_BUTTON_2 = 102
    UI_BUTTON_3 = 103
    UI_BUTTON_4 = 104
    UI_BUTTON_5 = 105
    UI_BUTTON_6 = 106
    UI_BUTTON_7 = 107

    UI_BUTTON_8 = 108
    UI_BUTTON_9 = 109
    UI_BUTTON_10 = 110
    UI_BUTTON_11 = 111
    UI_BUTTON_12 = 112
    UI_BUTTON_13 = 113
    UI_BUTTON_14 = 114
    UI_BUTTON_15 = 115

    UI_BUTTON_16 = 116

    SLIDER_CONTROL_0 = 200
    SLIDER_CONTROL_1 = 201
    SLIDER_CONTROL_2 = 202
    SLIDER_CONTROL_3 = 203
    SLIDER_CONTROL_4 = 204
    SLIDER_CONTROL_5 = 205
    SLIDER_CONTROL_6 = 206
    SLIDER_CONTROL_7 = 207
    SLIDER_CONTROL_8 = 208

    KEY_A = 300
    KEY_B = 301
    KEY_C = 302
    KEY_D = 303
    KEY_E = 304
    KEY_F = 305
    KEY_G = 306
    KEY_H = 307
    KEY_I = 308
    KEY_J = 309
    KEY_K = 310
    KEY_L = 311
    KEY_M = 312
    KEY_N = 313
    KEY_O = 314
    KEY_P = 315
    KEY_Q = 316
    KEY_R = 317
    KEY_S = 318
    KEY_T = 319
    KEY_U = 320
    KEY_V = 321
    KEY_W = 322
    KEY_X = 323
    KEY_Y = 324
    KEY_Z = 325

    KEY_0 = 326
    KEY_1 = 327
    KEY_2 = 328
    KEY_3 = 329
    KEY_4 = 330
    KEY_5 = 331
    KEY_6 = 332
    KEY_7 = 333
    KEY_8 = 334
    KEY_9 = 335

    KEY_BACKQUOTE = 336
    KEY_PERIOD = 337
    KEY_COMMA = 338
    KEY_COLON = 339
    KEY_SEMICOLON = 340

    KEY_SPACE = 380
    KEY_ENTER = 381
    KEY_ESCAPE = 382

    KEY_LEFT_ARROW = 400
    KEY_RIGHT_ARROW = 401
    KEY_DOWN_ARROW = 402
    KEY_UP_ARROW = 403

    KEY_SHIFT = 450
    KEY_CTRL = 451
    KEY_ALT = 452


@dataclass(init=False)
class InputAction:
    """Represents an input action (for example, 'move forward' action)"""

    class InputActionEmmitterType(Enum):
        """Represents condition for the control to emit the input action."""

        ON_ANY_CHANGE = 1
        ON_ACTIVATE = 2
        ON_ACTIVE = 3
        ON_RELEASED = 4
        ON_PASSIVE = 5

    controls: list[tuple[tuple[InputActionEmmitterType, Control], ...]]
    """
    Controls work like this:
    Tuples in the list represent different possible controls activated
    Controls inside tuples represent combination that should be clicked
    """
    callbacks: list[Callable[[], None]]

    internal_frame_state: list[list[bool]]
    internal_frame_locked: bool

    def __init__(self, controls: list[tuple[Control, ...]]) -> None:
        self.controls = controls
        self.callbacks = []
        self.new_frame()

    def new_frame(self) -> None:
        """Clears current internal frame state"""
        self.internal_frame_state = [list(False for _ in group) for group in self.controls]
        self.internal_frame_locked = False


class Inputs:
    """Container object that stores the latest input states."""

    def __init__(self, application: "Application", debug_inputs: bool) -> None:
        self.application = application
        self.input_actions: dict[str, InputAction] = self.default_input_actions()

        self._previous_state: dict[Control, float] = {}
        self.state: dict[Control, float] = {}
        self.clear()

        if debug_inputs:
            for name, action in self.input_actions.items():
                action.callbacks.append(lambda name=name: self.application.put_log(f"Action triggered: {name}"))

    def is_active(self, control: Control) -> bool:
        """Returns true if the current state of control is greater than 0.5"""
        return self.state[control] > 0.5

    def is_passive(self, control: Control) -> bool:
        """Returns true if the current state of control is less than 0.5"""
        return self.state[control] < 0.5

    def listen_for_action(self, action: str, callback: Callable[[], None]) -> None:
        """Adds callback listener to the action if it exists."""
        if action in self.input_actions:
            self.input_actions[action].callbacks.append(callback)

    def remove_action_listener(self, action: str, callback: Callable[[], None]) -> None:
        """
        Removes callback listener from the action if action and callback are stored.
        Not really efficient though - not recommended to use. Especially from the callback action.
        """
        if action in self.input_actions and callback in self.input_actions[action].callbacks:
            self.input_actions[action].callbacks.remove(callback)

    def clear(self) -> None:
        """Reset all input states to default values."""
        self.state: dict[Control, float] = {control: 0.0 for control in Control}
        self._previous_state = self.state.copy()

    def update(self, control: Control, value: float) -> None:
        """Update the state of a control and trigger any onchange callbacks."""
        self._previous_state[control] = self.state.get(control, 0.0)
        self.state[control] = value

    def process_input_actions(self) -> None:
        """Process input actions based on the current and previous control states."""
        for action in self.input_actions.values():
            # action was fired in this frame already
            if action.internal_frame_locked:
                continue

            for group_index, group in enumerate(action.controls):
                for emit_control_index, emit_control in enumerate(group):
                    emit_type, comb_control = emit_control
                    previous_value = self._previous_state.get(comb_control, 0.0)
                    value = self.state.get(comb_control, 0.0)
                    action.internal_frame_state[group_index][emit_control_index] = (
                        (emit_type == InputAction.InputActionEmmitterType.ON_ANY_CHANGE and previous_value != value)
                        or (emit_type == InputAction.InputActionEmmitterType.ON_ACTIVE and value > 0.5)
                        or (emit_type == InputAction.InputActionEmmitterType.ON_PASSIVE and value < 0.5)
                        or (
                            emit_type == InputAction.InputActionEmmitterType.ON_ACTIVATE
                            and (previous_value < 0.5 < value)
                        )
                        or (
                            emit_type == InputAction.InputActionEmmitterType.ON_RELEASED
                            and (value < 0.5 < previous_value)
                        )
                    )

                if all(action.internal_frame_state[group_index]):
                    # Input action emitted
                    action.internal_frame_locked = True
                    for callback in action.callbacks:
                        callback()

    def clear_for_new_frame(self) -> None:
        """Clears internal frame state of input actions."""
        for action in self.input_actions.values():
            action.new_frame()
        for control, value in self.state.items():
            self._previous_state[control] = value

    def default_input_actions(self) -> dict[str, InputAction]:
        """Returs default input actions dictionary."""
        return {
            "Change mode": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_16),),
                    (
                        (InputAction.InputActionEmmitterType.ON_ACTIVE, Control.KEY_SHIFT),
                        (InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_RIGHT_ARROW),
                    ),
                ]
            ),
            "Move Up": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.KEY_UP_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.UI_BUTTON_4),),
                ]
            ),
            "Move Down": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.KEY_DOWN_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.UI_BUTTON_5),),
                ]
            ),
            "Move Left": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.KEY_LEFT_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.UI_BUTTON_6),),
                ]
            ),
            "Move Right": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.KEY_RIGHT_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_ACTIVE, Control.UI_BUTTON_7),),
                ]
            ),
            "Restart Game": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_ENTER),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_3),),
                ]
            ),
            "Next Page": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_UP_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_4),),
                ]
            ),
            "Previous Page": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_DOWN_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_5),),
                ]
            ),
            "Next Scale": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_RIGHT_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_7),),
                ]
            ),
            "Previous Scale": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_LEFT_ARROW),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_6),),
                ]
            ),
            "Next Root": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_PERIOD),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_2),),
                ],
            ),
            "Previous Root": InputAction(
                controls=[
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.KEY_COMMA),),
                    ((InputAction.InputActionEmmitterType.ON_RELEASED, Control.UI_BUTTON_3),),
                ]
            ),
        }
