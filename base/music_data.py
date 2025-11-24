"""Module defining musical notes, scales, and other music-related data."""

from typing import Literal

__all__ = [
    "TNote",
    "NOTES",
    "NOTES_FREQUENCIES",
    "map_note_to_standard",
    "get_note_frequency",
    "TScale",
    "SCALES",
    "SCALES_NOTES",
    "build_scale_octaves_line",
]

TNote = Literal["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]

NOTES: list[TNote] = [
    "C",
    "C#",
    "D",
    "D#",
    "E",
    "F",
    "F#",
    "G",
    "G#",
    "A",
    "A#",
    "B",
]

NOTES_FREQUENCIES: dict[TNote, list[float]] = {
    "A": [27.5, 55.0, 110.0, 220.0, 440.0, 880.0, 1760.0, 3520.0, 7040.0],
    "A#": [29.14, 58.27, 116.54, 233.08, 466.16, 932.33, 1864.66, 3729.31, 7458.62],
    "B": [30.87, 61.74, 123.47, 246.94, 493.88, 987.77, 1975.53, 3951.07, 7902.13],
    "C": [16.35, 32.7, 65.41, 130.81, 261.63, 523.25, 1046.5, 2093.0, 4186.01, 8372.02],
    "C#": [17.32, 34.65, 69.3, 138.59, 277.18, 554.37, 1108.73, 2217.46, 4434.92, 8869.84],
    "D": [18.35, 36.71, 73.42, 146.83, 293.66, 587.33, 1174.66, 2349.32, 4698.64, 9397.27],
    "D#": [19.45, 38.89, 77.78, 155.56, 311.13, 622.25, 1244.51, 2489.02, 4978.03, 9956.06],
    "E": [20.60, 41.2, 82.41, 164.81, 329.63, 659.25, 1318.51, 2637.02, 5274.04, 10548.08],
    "F": [21.83, 43.65, 87.31, 174.61, 349.23, 698.46, 1396.91, 2793.83, 5587.65, 11175.3],
    "F#": [23.12, 46.25, 92.5, 185.0, 369.99, 739.99, 1479.98, 2959.96, 5919.91, 11839.82],
    "G": [24.50, 49.0, 98.0, 196.0, 392.0, 783.99, 1567.98, 3135.96, 6271.93, 12543.85],
    "G#": [25.96, 51.91, 103.83, 207.65, 415.3, 830.61, 1661.22, 3322.44, 6644.88, 13289.75],
}
"""Dictionary mapping note names to their frequencies across octaves (from 0 to 8)."""


def map_note_to_standard(note: str) -> TNote:
    """Map a note name to its standard representation (using sharps)."""
    start_note = note[0]
    accidental = note[1:]
    for x in accidental:
        if x == "b":
            start_note = NOTES[NOTES.index(start_note) - 1]
        elif x == "#":
            start_note = NOTES[(NOTES.index(start_note) + 1) % len(NOTES)]
    return start_note


def get_note_frequency(note: str) -> float:
    """Get the frequency of a given note in the format 'Note/Octave', e.g., 'C#/4'."""
    actual_note = map_note_to_standard(note.split("/")[0])
    octave = int(note.split("/")[1])
    return NOTES_FREQUENCIES[map_note_to_standard(actual_note)][octave]


TScale = Literal[
    "major",
    "natural minor (aeolian)",
    "harmonic minor",
    "melodic minor",
    "whole tone",
    "chromatic",
    "ionian mode",
    "dorian mode",
    "phrygian mode",
    "lydian mode",
    "mixolydian mode",
    "locrian mode",
    "major pentatonic",
    "minor pentatonic",
    "major blues",
    "minor blues",
    "diminished w-h",
    "diminished h-w",
]

SCALES: list[TScale] = [
    "major",
    "natural minor (aeolian)",
    "harmonic minor",
    "melodic minor",
    "whole tone",
    "chromatic",
    "ionian mode",
    "dorian mode",
    "phrygian mode",
    "lydian mode",
    "mixolydian mode",
    "locrian mode",
    "major pentatonic",
    "minor pentatonic",
    "major blues",
    "minor blues",
    "diminished w-h",
    "diminished h-w",
]

SCALES_NOTES: dict[TScale, dict[TNote, list[TNote]]] = {
    "major": {
        "A": ["A", "B", "C#", "D", "E", "F#", "G#"],
        "A#": ["A#", "C", "D", "D#", "F", "G", "A"],
        "B": ["B", "C#", "D#", "E", "F#", "G#", "A#"],
        "C": ["C", "D", "E", "F", "G", "A", "B"],
        "C#": ["C#", "D#", "F", "F#", "G#", "A#", "C"],
        "D": ["D", "E", "F#", "G", "A", "B", "C#"],
        "D#": ["D#", "F", "G", "G#", "A#", "C", "D"],
        "E": ["E", "F#", "G#", "A", "B", "C#", "D#"],
        "F": ["F", "G", "A", "A#", "C", "D", "E"],
        "F#": ["F#", "G#", "A#", "B", "C#", "D#", "E#"],
        "G": ["G", "A", "B", "C", "D", "E", "F#"],
        "G#": ["G#", "A#", "C", "C#", "D#", "F", "G"],
    },
    "natural minor (aeolian)": {
        "A": ["A", "B", "C", "D", "E", "F", "G"],
        "A#": ["A#", "C", "C#", "D#", "F", "F#", "G#"],
        "B": ["B", "C#", "D", "E", "F#", "G", "A"],
        "C": ["C", "D", "D#", "F", "G", "G#", "A#"],
        "C#": ["C#", "D#", "E", "F#", "G#", "A", "B"],
        "D": ["D", "E", "F", "G", "A", "A#", "C"],
        "D#": ["D#", "E#", "F#", "G#", "A#", "B", "C#"],
        "E": ["E", "F#", "G", "A", "B", "C", "D"],
        "F": ["F", "G", "G#", "A#", "C", "C#", "D#"],
        "F#": ["F#", "G#", "A", "B", "C#", "D", "E"],
        "G": ["G", "A", "A#", "C", "D", "D#", "F"],
        "G#": ["G#", "A#", "B", "C#", "D#", "E", "F#"],
    },
    "harmonic minor": {
        "A": ["A", "B", "C", "D", "E", "F", "G#"],
        "A#": ["A#", "C", "C#", "D#", "F", "F#", "A"],
        "B": ["B", "C#", "D", "E", "F#", "G", "A#"],
        "C": ["C", "D", "D#", "F", "G", "G#", "B"],
        "C#": ["C#", "D#", "E", "F#", "G#", "A", "B#"],
        "D": ["D", "E", "F", "G", "A", "A#", "C#"],
        "D#": ["D#", "E#", "F#", "G#", "A#", "B", "D"],
        "E": ["E", "F#", "G", "A", "B", "C", "D#"],
        "F": ["F", "G", "G#", "A#", "C", "C#", "E"],
        "F#": ["F#", "G#", "A", "B", "C#", "D", "E#"],
        "G": ["G", "A", "A#", "C", "D", "D#", "F#"],
        "G#": ["G#", "A#", "B", "C#", "D#", "E", "G"],
    },
    "melodic minor": {
        "A": ["A", "B", "C", "D", "E", "F#", "G#"],
        "A#": ["A#", "C", "C#", "D#", "F", "G", "A"],
        "B": ["B", "C#", "D", "E", "F#", "G#", "A#"],
        "C": ["C", "D", "D#", "F", "G", "A", "B"],
        "C#": ["C#", "D#", "E", "F#", "G#", "A#", "B#"],
        "D": ["D", "E", "F", "G", "A", "B", "C#"],
        "D#": ["D#", "E#", "F#", "G#", "A#", "B#", "C"],
        "E": ["E", "F#", "G", "A", "B", "C#", "D#"],
        "F": ["F", "G", "G#", "A#", "C", "D", "E"],
        "F#": ["F#", "G#", "A", "B", "C#", "D#", "E#"],
        "G": ["G", "A", "A#", "C", "D", "E", "F#"],
        "G#": ["G#", "A#", "B", "C#", "D#", "E#", "F"],
    },
    "whole tone": {
        "A": ["A", "B", "C#", "D#", "E#", "G"],
        "A#": ["A#", "C", "D", "E", "F#", "G#"],
        "B": ["B", "C#", "D#", "E#", "G", "A"],
        "C": ["C", "D", "E", "F#", "G#", "A#"],
        "C#": ["C#", "D#", "F", "G", "A", "B"],
        "D": ["D", "E", "F#", "G#", "A#", "B#"],
        "D#": ["D#", "F", "G", "A", "B", "C#"],
        "E": ["E", "F#", "G#", "A#", "B#", "D"],
        "F": ["F", "G", "A", "B", "C#", "D#"],
        "F#": ["F#", "G#", "A#", "B#", "D", "E"],
        "G": ["G", "A", "B", "C#", "D#", "E#"],
        "G#": ["G#", "A#", "C", "D", "E", "F#"],
    },
    "chromatic": {
        "A": ["A", "A#", "B", "B#", "C#", "D", "D#", "E", "E#", "F#", "G", "G#"],
        "A#": ["A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A"],
        "B": ["B", "B#", "C#", "D", "D#", "E", "E#", "F#", "G", "G#", "A", "A#"],
        "C": ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"],
        "C#": ["C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "C"],
        "D": ["D", "D#", "E", "E#", "F#", "G", "G#", "A", "A#", "B", "B#", "C#"],
        "D#": ["D#", "E", "F", "F#", "G", "G#", "A", "A#", "B", "C", "C#", "D"],
        "E": ["E", "E#", "F#", "G", "G#", "A", "A#", "B", "B#", "C#", "D", "D#"],
        "F": ["F", "F#", "G", "G#", "A", "A#", "B", "C", "C#", "D", "D#", "E"],
        "F#": ["F#", "G", "G#", "A", "A#", "B", "B#", "C#", "D", "D#", "E", "E#"],
        "G": ["G", "G#", "A", "A#", "B", "C", "C#", "D", "D#", "E", "E#", "F#"],
        "G#": ["G#", "A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G"],
    },
    "ionian mode": {
        "A": ["A", "B", "C#", "D", "E", "F#", "G#"],
        "A#": ["A#", "C", "D", "D#", "F", "G", "A"],
        "B": ["B", "C#", "D#", "E", "F#", "G#", "A#"],
        "C": ["C", "D", "E", "F", "G", "A", "B"],
        "C#": ["C#", "D#", "F", "F#", "G#", "A#", "C"],
        "D": ["D", "E", "F#", "G", "A", "B", "C#"],
        "D#": ["D#", "F", "G", "G#", "A#", "C", "D"],
        "E": ["E", "F#", "G#", "A", "B", "C#", "D#"],
        "F": ["F", "G", "A", "A#", "C", "D", "E"],
        "F#": ["F#", "G#", "A#", "B", "C#", "D#", "E#"],
        "G": ["G", "A", "B", "C", "D", "E", "F#"],
        "G#": ["G#", "A#", "C", "C#", "D#", "F", "G"],
    },
    "dorian mode": {
        "A": ["A", "B", "C", "D", "E", "F#", "G"],
        "A#": ["A#", "C", "C#", "D#", "F", "G", "G#"],
        "B": ["B", "C#", "D", "E", "F#", "G#", "A"],
        "C": ["C", "D", "D#", "F", "G", "A", "A#"],
        "C#": ["C#", "D#", "E", "F#", "G#", "A#", "B"],
        "D": ["D", "E", "F", "G", "A", "B", "C"],
        "D#": ["D#", "F", "F#", "G#", "A#", "C", "C#"],
        "E": ["E", "F#", "G", "A", "B", "C#", "D"],
        "F": ["F", "G", "G#", "A#", "C", "D", "D#"],
        "F#": ["F#", "G#", "A", "B", "C#", "D#", "E"],
        "G": ["G", "A", "A#", "C", "D", "E", "F"],
        "G#": ["G#", "A#", "B", "C#", "D#", "E#", "F#"],
    },
    "phrygian mode": {
        "A": ["A", "A#", "C", "D", "E", "F", "G"],
        "A#": ["A#", "B", "C#", "D#", "E#", "F#", "G#"],
        "B": ["B", "C", "D", "E", "F#", "G", "A"],
        "C": ["C", "C#", "D#", "F", "G", "G#", "A#"],
        "C#": ["C#", "D", "E", "F#", "G#", "A", "B"],
        "D": ["D", "D#", "F", "G", "A", "A#", "C"],
        "D#": ["D#", "E", "F#", "G#", "A#", "B", "C#"],
        "E": ["E", "F", "G", "A", "B", "C", "D"],
        "F": ["F", "F#", "G#", "A#", "C", "C#", "D#"],
        "F#": ["F#", "G", "A", "B", "C#", "D", "E"],
        "G": ["G", "G#", "A#", "C", "D", "D#", "F"],
        "G#": ["G#", "A", "B", "C#", "D#", "E", "F#"],
    },
    "lydian mode": {
        "A": ["A", "B", "C#", "D#", "E", "F#", "G#"],
        "A#": ["A#", "C", "D", "E", "F", "G", "A"],
        "B": ["B", "C#", "D#", "E#", "F#", "G#", "A#"],
        "C": ["C", "D", "E", "F#", "G", "A", "B"],
        "C#": ["C#", "D#", "F", "G", "G#", "A#", "C"],
        "D": ["D", "E", "F#", "G#", "A", "B", "C#"],
        "D#": ["D#", "F", "G", "A", "A#", "C", "D"],
        "E": ["E", "F#", "G#", "A#", "B", "C#", "D#"],
        "F": ["F", "G", "A", "B", "C", "D", "E"],
        "F#": ["F#", "G#", "A#", "C", "C#", "D#", "F"],
        "G": ["G", "A", "B", "C#", "D", "E", "F#"],
        "G#": ["G#", "A#", "C", "D", "D#", "F", "G"],
    },
    "mixolydian mode": {
        "A": ["A", "B", "C#", "D", "E", "F#", "G"],
        "A#": ["A#", "C", "D", "D#", "F", "G", "G#"],
        "B": ["B", "C#", "D#", "E", "F#", "G#", "A"],
        "C": ["C", "D", "E", "F", "G", "A", "A#"],
        "C#": ["C#", "D#", "E#", "F#", "G#", "A#", "B"],
        "D": ["D", "E", "F#", "G", "A", "B", "C"],
        "D#": ["D#", "F", "G", "G#", "A#", "C", "C#"],
        "E": ["E", "F#", "G#", "A", "B", "C#", "D"],
        "F": ["F", "G", "A", "A#", "C", "D", "D#"],
        "F#": ["F#", "G#", "A#", "B", "C#", "D#", "E"],
        "G": ["G", "A", "B", "C", "D", "E", "F"],
        "G#": ["G#", "A#", "C", "C#", "D#", "F", "F#"],
    },
    "locrian mode": {
        "A": ["A", "A#", "C", "D", "D#", "F", "G"],
        "A#": ["A#", "B", "C#", "D#", "E", "F#", "G#"],
        "B": ["B", "C", "D", "E", "F", "G", "A"],
        "C": ["C", "C#", "D#", "F", "F#", "G#", "A#"],
        "C#": ["C#", "D", "E", "F#", "G", "A", "B"],
        "D": ["D", "D#", "F", "G", "G#", "A#", "C"],
        "D#": ["D#", "E", "F#", "G#", "A", "B", "C#"],
        "E": ["E", "F", "G", "A", "A#", "C", "D"],
        "F": ["F", "F#", "G#", "A#", "B", "C#", "D#"],
        "F#": ["F#", "G", "A", "B", "C", "D", "E"],
        "G": ["G", "G#", "A#", "C", "C#", "D#", "F"],
        "G#": ["G#", "A", "B", "C#", "D", "E", "F#"],
    },
    "major pentatonic": {
        "A": ["A", "B", "C#", "E", "F#"],
        "A#": ["A#", "C", "D", "F", "G"],
        "B": ["B", "C#", "D#", "F#", "G#"],
        "C": ["C", "D", "E", "G", "A"],
        "C#": ["C#", "D#", "F", "G#", "A#"],
        "D": ["D", "E", "F#", "A", "B"],
        "D#": ["D#", "F", "G", "A#", "C"],
        "E": ["E", "F#", "G#", "B", "C#"],
        "F": ["F", "G", "A", "C", "D"],
        "F#": ["F#", "G#", "A#", "C#", "D#"],
        "G": ["G", "A", "B", "D", "E"],
        "G#": ["G#", "A#", "C", "D#", "F"],
    },
    "minor pentatonic": {
        "A": ["A", "C", "D", "E", "G"],
        "A#": ["A#", "C#", "D#", "F", "G#"],
        "B": ["B", "D", "E", "F#", "A"],
        "C": ["C", "D#", "F", "G", "A#"],
        "C#": ["C#", "E", "F#", "G#", "B"],
        "D": ["D", "F", "G", "A", "C"],
        "D#": ["D#", "F#", "G#", "A#", "C#"],
        "E": ["E", "G", "A", "B", "D"],
        "F": ["F", "G#", "A#", "C", "D#"],
        "F#": ["F#", "A", "B", "C#", "E"],
        "G": ["G", "A#", "C", "D", "F"],
        "G#": ["G#", "B", "C#", "D#", "F#"],
    },
    "major blues": {
        "A": ["A", "B", "C", "C#", "E", "F#"],
        "A#": ["A#", "C", "C#", "D", "F", "G"],
        "B": ["B", "C#", "D", "D#", "F#", "G#"],
        "C": ["C", "D", "D#", "E", "G", "A"],
        "C#": ["C#", "D#", "E", "F", "G#", "A#"],
        "D": ["D", "E", "F", "F#", "A", "B"],
        "D#": ["D#", "F", "F#", "G", "A#", "C"],
        "E": ["E", "F#", "G", "G#", "B", "C#"],
        "F": ["F", "G", "G#", "A", "C", "D"],
        "F#": ["F#", "G#", "A", "A#", "C#", "D#"],
        "G": ["G", "A", "A#", "B", "D", "E"],
        "G#": ["G#", "A#", "B", "C", "D#", "F"],
    },
    "minor blues": {
        "A": ["A", "C", "D", "D#", "E", "G"],
        "A#": ["A#", "C#", "D#", "E", "F", "G#"],
        "B": ["B", "D", "E", "F", "F#", "A"],
        "C": ["C", "D#", "F", "F#", "G", "A#"],
        "C#": ["C#", "E", "F#", "G", "G#", "B"],
        "D": ["D", "F", "G", "G#", "A", "C"],
        "D#": ["D#", "F#", "G#", "A", "A#", "C#"],
        "E": ["E", "G", "A", "A#", "B", "D"],
        "F": ["F", "G#", "A#", "B", "C", "D#"],
        "F#": ["F#", "A", "B", "C", "C#", "E"],
        "G": ["G", "A#", "C", "C#", "D", "F"],
        "G#": ["G#", "B", "C#", "D", "D#", "F#"],
    },
    "diminished w-h": {
        "A": ["A", "B", "C", "D", "D#", "E#", "F#", "G#"],
        "A#": ["A#", "C", "C#", "D#", "E", "F#", "G", "A"],
        "B": ["B", "C#", "D", "E", "F", "G", "G#", "A#"],
        "C": ["C", "D", "D#", "F", "F#", "G#", "A", "B"],
        "C#": ["C#", "D#", "E", "F#", "G#b", "A", "A#", "C"],
        "D": ["D", "E", "F", "G", "G#", "A#", "B", "C#"],
        "D#": ["D#", "F", "F#", "G#", "A#b", "B", "C", "D"],
        "E": ["E", "F#", "G", "A", "A#", "B#", "C#", "D#"],
        "F": ["F", "G", "G#", "A#", "B", "C#", "D", "E"],
        "F#": ["F#", "G#", "A", "B", "C", "D", "D#", "E#"],
        "G": ["G", "A", "A#", "C", "C#", "D#", "E", "F#"],
        "G#": ["G#", "A#", "B", "C#", "EA#", "E", "F", "G"],
    },
    "diminished h-w": {
        "A": ["A", "A#", "B#", "C#", "D#", "E", "F#", "G"],
        "A#": ["A#", "B", "C#", "D", "E", "F", "G", "G#"],
        "B": ["B", "C", "D", "D#", "E#", "F#", "G#", "A"],
        "C": ["C", "C#", "D#", "E", "F#", "G", "A", "A#"],
        "C#": ["C#", "EA#", "E", "F", "G", "G#", "A#", "B"],
        "D": ["D", "D#", "E#", "F#", "G#", "A", "B", "C"],
        "D#": ["D#", "E", "F#", "G", "A", "A#", "C", "C#"],
        "E": ["E", "F", "G", "G#", "A#", "B", "C#", "D"],
        "F": ["F", "F#", "G#", "A", "B", "C", "D", "D#"],
        "F#": ["F#", "G", "A", "A#", "B#", "C#", "D#", "E"],
        "G": ["G", "G#", "A#", "B", "C#", "D", "E", "F"],
        "G#": ["G#", "A#b", "B", "C", "D", "D#", "F", "F#"],
    },
}


def build_scale_octaves_line(root: TNote, scale_type: TScale) -> list[str]:
    """Build a scale given a root note and scale type."""
    scale_notes = SCALES_NOTES[scale_type][root]
    result: list[str] = []
    octave = 0
    previous_note: TNote | None = None
    while octave < 9:
        for note in scale_notes:
            if previous_note is not None:
                if NOTES.index(note) <= NOTES.index(previous_note):
                    octave += 1
                    if octave >= 9:
                        break
            previous_note = note
            result.append(f"{note}/{octave}")
    return result
