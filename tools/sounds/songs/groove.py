from __future__ import annotations

from typing import ClassVar, Iterable, List, Tuple

from engine.midi import Percussion
from engine.score import Part

# A drum hit: (beat within the bar, General MIDI percussion key, velocity).
Hit = Tuple[float, int, int]

class Groove:
    # Drum patterns shared by the songs.
    KICK: ClassVar[int] = Percussion.BASS_DRUM
    SNARE: ClassVar[int] = Percussion.SNARE
    CLAP: ClassVar[int] = Percussion.HAND_CLAP
    HAT: ClassVar[int] = Percussion.CLOSED_HI_HAT
    OPEN_HAT: ClassVar[int] = Percussion.OPEN_HI_HAT
    CRASH: ClassVar[int] = Percussion.CRASH_CYMBAL
    LOW_TOM: ClassVar[int] = Percussion.LOW_TOM
    HIGH_TOM: ClassVar[int] = Percussion.HI_MID_TOM

    # The last two beats of a bar before a new section: snare, toms down, snare up.
    FILL: ClassVar[Tuple[Hit, ...]] = (
        (2.0, SNARE, 72), (2.25, SNARE, 78), (2.5, HIGH_TOM, 88), (2.75, HIGH_TOM, 86),
        (3.0, LOW_TOM, 94), (3.25, LOW_TOM, 92), (3.5, SNARE, 104), (3.75, SNARE, 112),
    )
    LENGTH: ClassVar[float] = 0.25

    @staticmethod
    def eighths(key: int, on: int, off: int) -> List[Hit]:
        # A key on every eighth note, `on` on the beats and `off` between them.
        return [(eighth * 0.5, key, off if eighth % 2 else on) for eighth in range(8)]

    @staticmethod
    def before(hits: Iterable[Hit], beat: float) -> List[Hit]:
        # The hits before a beat of the bar, to make room for a fill.
        return [hit for hit in hits if hit[0] < beat]

    @staticmethod
    def write(part: Part, start: float, hits: Iterable[Hit]) -> None:
        for offset, key, velocity in hits:
            part.note(start + offset, key, Groove.LENGTH, velocity)
