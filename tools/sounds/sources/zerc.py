from __future__ import annotations

from typing import ClassVar, Dict, Tuple

from engine.dsp import Envelope
from engine.instruments import Analog
from engine.midi import KeySignature, MIDIFile
from engine.mixer import Master, Strip
from engine.score import Score, Song
from palette import Palette

class Zerc(Song):
    name: ClassVar[str] = "zerc"
    title: ClassVar[str] = "Zerc"
    key: ClassVar[KeySignature] = KeySignature(-1, False)

    MOTIF: ClassVar[Tuple[Tuple[float, str, int], ...]] = (
        (0.0, "C3", 84),
        (0.5, "D3", 80),
        (0.75, "F3", 78),
        (0.75, "A3", 76),
        (1.0, "C4", 86),
        (1.5, "D4", 96),
    )
    END: ClassVar[float] = 4.0
    CHANNELS: ClassVar[Tuple[int, int, int, int, int]] = (0, 1, 5, 6, 7)

    @staticmethod
    def stroke(score: Score, start: float, prefix: str = "", channels: Tuple[int, int, int, int, int] = CHANNELS) -> None:
        keys = score.part(f"{prefix}Keys", channel=channels[0], program=4)
        tone = score.part(f"{prefix}Tone", channel=channels[1], program=80)
        pluck = score.part(f"{prefix}Pluck", channel=channels[2], program=84)
        glass = score.part(f"{prefix}Glass", channel=channels[3], program=98)
        bell = score.part(f"{prefix}Bell", channel=channels[4], program=14)
        for beat, pitch, velocity in Zerc.MOTIF:
            length = Zerc.END - beat
            keys.note(start + beat, pitch, length, velocity)
            tone.note(start + beat, pitch, length, velocity - 4)
            pluck.note(start + beat, pitch, 0.6, velocity - 6, transpose=12)
            glass.note(start + beat, pitch, length, velocity - 14, transpose=12)
            bell.note(start + beat, pitch, 1.5, velocity - 22, transpose=24)

    @staticmethod
    def stroke_strips(prefix: str = "") -> Dict[str, Strip]:
        return {
            f"{prefix}Keys": Strip(Palette.keys(decay=4.5, release=1.4), gain=-6.0, reverb=0.22, delay=0.05),
            f"{prefix}Tone": Strip(Palette.tone(decay=3.5, release=1.4), gain=-5.0, reverb=0.25),
            f"{prefix}Pluck": Strip(Palette.pluck(decay=1.0, release=0.6, cutoff=650.0), gain=-2.0, pan=-0.15, reverb=0.35, delay=0.12),
            f"{prefix}Glass": Strip(Palette.shimmer(decay=3.0, release=1.4), gain=-8.0, pan=0.15, reverb=0.45, delay=0.18),
            f"{prefix}Bell": Strip(Palette.tone(decay=1.4, release=0.8), gain=-9.0, pan=0.3, reverb=0.5, delay=0.3),
        }

    def compose(self) -> MIDIFile:
        score = self.score()
        Zerc.stroke(score, 0.0)
        score.part("Pad", channel=2, program=89).chord(0.0, ("F2", "C3", "F3", "A3"), 5.0, 72)
        bass = score.part("Bass", channel=3, program=38)
        bass.note(0.0, "F1", 4.5, 100)
        bass.note(0.0, "F2", 4.5, 64)
        score.part("Air", channel=4, program=88).chord(1.5, ("A5", "D6"), 3.5, 64)
        return score.midi

    @staticmethod
    def bass() -> Analog:
        return Analog(
            "triangle", voices=1,
            amplitude=Envelope(0.025, 3.5, 0.55, 1.4),
            cutoff=320.0, keytrack=0.0, poles=2,
        )

    def strips(self) -> Dict[str, Strip]:
        return {
            **Zerc.stroke_strips(),
            "Pad": Strip(Palette.atmosphere(), gain=-12.0, reverb=0.4, highpass=90.0),
            "Bass": Strip(Zerc.bass(), gain=-10.0, reverb=0.04, drive=1.2),
            "Air": Strip(Palette.air(), gain=-11.0, pan=-0.1, reverb=0.7),
        }

    def master(self) -> Master:
        return Master(
            reverb=Palette.hall(2.8, seed=11),
            delay=Palette.echo(feedback=0.35, repeats=5),
            loudness=-16.0,
            tail=3.0,
            fade=1.2,
        )
