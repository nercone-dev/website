from __future__ import annotations

from typing import ClassVar, Dict, List, Tuple

from engine.drums import Kick, Snare
from engine.dsp import Envelope
from engine.instruments import Analog, Sweep
from engine.midi import Controller, MIDIFile, Percussion
from engine.mixer import Ducking, Master, Strip
from engine.score import Part, Song
from groove import Groove, Hit
from palette import Palette
from sources.zerc import Zerc

Melody = Tuple[Tuple[float, str, float], ...]

class Zercone(Song):
    name: ClassVar[str] = "zercone"
    title: ClassVar[str] = "Zercone"

    INTRO: ClassVar[Melody] = (
        (0, "C3", 0.5), (0.5, "D3", 0.5), (0.75, "F3", 0.5), (0.75, "A3", 0.5), (1, "C4", 0.5), (1.5, "D4", 0.5), (2, "F4", 0.5), (2.5, "E4", 0.5), (3, "C4", 0.5), (3.5, "A3", 2), (5.5, "C4", 2.5),
        (8, "C3", 0.5), (8.5, "D3", 0.5), (8.75, "F3", 0.5), (8.75, "A3", 0.5), (9, "C4", 0.5), (9.5, "D4", 0.5), (10, "E4", 0.5), (10.5, "F4", 0.5), (11, "G4", 0.5), (11.5, "D4", 2), (13.5, "C4", 2.5),
        (16, "C3", 0.5), (16.5, "D3", 0.5), (16.75, "F3", 0.5), (16.75, "A3", 0.5), (17, "C4", 0.5), (17.5, "D4", 0.5), (18, "F4", 0.5), (18.5, "E4", 0.5), (19, "C4", 0.5), (19.5, "G4", 2.5), (22, "F4", 1), (23, "E4", 1),
        (24, "C3", 0.5), (24.5, "D3", 0.5), (24.75, "F3", 0.5), (24.75, "A3", 0.5), (25, "C4", 0.5), (25.5, "D4", 0.5), (26, "F4", 0.5), (26.5, "E4", 0.5), (27, "C4", 0.5), (27.5, "A3", 0.5), (28, "C4", 1.5), (29.5, "D4", 2.5),
    )
    VERSE: ClassVar[Melody] = (
        (0, "C3", 0.5), (0.5, "D3", 0.5), (0.75, "F3", 0.5), (0.75, "A3", 0.5), (1, "C4", 0.5), (1.5, "D4", 0.5), (2, "F4", 0.5), (2.5, "E4", 0.5), (3, "C4", 0.5), (3.5, "A3", 4.5),
        (8, "C3", 0.5), (8.5, "D3", 0.5), (8.75, "F3", 0.5), (8.75, "A3", 0.5), (9, "C4", 0.5), (9.5, "D4", 0.5), (10, "E4", 0.5), (10.5, "F4", 0.5), (11, "G4", 0.5), (11.5, "D4", 4.5),
        (16, "C3", 0.5), (16.5, "D3", 0.5), (16.75, "F3", 0.5), (16.75, "A3", 0.5), (17, "C4", 0.5), (17.5, "D4", 0.5), (18, "F4", 0.5), (18.5, "E4", 0.5), (19, "C4", 0.5), (19.5, "G4", 4.5),
        (24, "C3", 0.5), (24.5, "D3", 0.5), (24.75, "F3", 0.5), (24.75, "A3", 0.5), (25, "C4", 0.5), (25.5, "D4", 0.5), (26, "F4", 0.5), (26.5, "E4", 0.5), (27, "C4", 0.5), (27.5, "A3", 0.5), (28, "C4", 4),
    )
    MAIN: ClassVar[Melody] = (
        (0, "C3", 0.5), (0.5, "D3", 0.5), (0.75, "F3", 0.5), (0.75, "A3", 0.5), (1, "C4", 0.5), (1.5, "D4", 0.5), (2, "F4", 0.5), (2.5, "E4", 0.5), (3, "C4", 0.5), (3.5, "A3", 0.5),
        (4, "C3", 0.5), (4.5, "D3", 0.5), (4.75, "F3", 0.5), (4.75, "A3", 0.5), (5, "C4", 0.5), (5.5, "D4", 0.5), (6, "E4", 0.5), (6.5, "F4", 0.5), (7, "G4", 0.5), (7.5, "D4", 0.5),
        (8, "C3", 0.5), (8.5, "D3", 0.5), (8.75, "F3", 0.5), (8.75, "A3", 0.5), (9, "C4", 0.5), (9.5, "D4", 0.5), (10, "F4", 0.5), (10.5, "E4", 0.5), (11, "C4", 0.5), (11.5, "G4", 0.5),
        (12, "F4", 0.5), (12.5, "E4", 0.5), (13, "D4", 0.5), (13.5, "C4", 0.5), (14, "A3", 0.5), (14.5, "C4", 0.5), (15, "G3", 1),
        (16, "C3", 0.5), (16.5, "D3", 0.5), (16.75, "F3", 0.5), (16.75, "A3", 0.5), (17, "C4", 0.5), (17.5, "D4", 0.5), (18, "F4", 0.5), (18.5, "E4", 0.5), (19, "C4", 0.5), (19.5, "A3", 0.5),
        (20, "C3", 0.5), (20.5, "D3", 0.5), (20.75, "F3", 0.5), (20.75, "A3", 0.5), (21, "C4", 0.5), (21.5, "D4", 0.5), (22, "E4", 0.5), (22.5, "F4", 0.5), (23, "G4", 0.5), (23.5, "D4", 0.5),
        (24, "C3", 0.5), (24.5, "D3", 0.5), (24.75, "F3", 0.5), (24.75, "A3", 0.5), (25, "C4", 0.5), (25.5, "D4", 0.5), (26, "F4", 0.5), (26.5, "E4", 0.5), (27, "C4", 0.5), (27.5, "G4", 0.5),
        (28, "F4", 0.5), (28.5, "E4", 0.5), (29, "D4", 0.5), (29.5, "C4", 0.5), (30, "A3", 0.5), (30.5, "C4", 0.5), (31, "D4", 1),
    )

    HAZE: ClassVar[Melody] = ((0, "A3", 4), (4, "D4", 3.5), (7.5, "C4", 4), (11.5, "G3", 4.5), (16, "A3", 4), (20, "D4", 3.5), (23.5, "C4", 4), (27.5, "D4", 4.5))

    CHORDS: ClassVar[Tuple[Tuple[str, Tuple[str, ...]], ...]] = (
        ("F2", ("F3", "A3", "C4", "E4")),
        ("D2", ("F3", "A3", "C4", "D4")),
        ("C2", ("E3", "G3", "C4", "D4")),
        ("G1", ("F3", "G3", "C4", "D4")),
        ("F2", ("F3", "A3", "C4", "E4")),
        ("D2", ("F3", "A3", "C4", "D4")),
        ("A1", ("E3", "G3", "A3", "C4")),
        ("G1", ("F3", "G3", "C4", "D4")),
    )

    BARS: ClassVar[int] = 88
    SECTIONS: ClassVar[Tuple[int, ...]] = (17, 25, 33, 41, 49, 57, 65, 73, 81)
    LIGHT: ClassVar[Tuple[Tuple[int, int], ...]] = ((17, 24), (65, 72))
    FULL: ClassVar[Tuple[Tuple[int, int], ...]] = ((33, 64), (73, 80))
    SWEEP: ClassVar[int] = 60
    BUILD: ClassVar[Tuple[int, int]] = (29, 32)

    ARPEGGIO: ClassVar[Tuple[Tuple[int, int], ...]] = ((1, 0), (2, 0), (3, 0), (0, 12), (1, 12), (0, 12), (3, 0), (2, 0))
    ARPEGGIOS: ClassVar[Tuple[Tuple[int, int, float, int, int], ...]] = (
        (5, 16, 0.5, 58, 2), (17, 24, 0.5, 66, 0), (25, 28, 0.25, 64, 0), (29, 32, 0.25, 70, 2),
        (33, 64, 0.25, 72, 0), (65, 72, 0.5, 68, 0), (73, 80, 0.25, 78, 0), (81, 88, 0.5, 60, -3),
    )
    PEDAL: ClassVar[Tuple[str, ...]] = ("C5", "C6")
    AIRS: ClassVar[Tuple[Tuple[int, int], ...]] = ((1, 16), (33, 64), (73, 88))

    @staticmethod
    def within(bar: int, ranges: Tuple[Tuple[int, int], ...]) -> bool:
        return any(first <= bar <= last for first, last in ranges)

    @staticmethod
    def melody(part: Part, bar: int, melody: Melody, velocity: int, transpose: int = 0) -> None:
        start = Zercone.bar(bar)
        for offset, pitch, length in melody:
            accent = 6 if offset % 4 == 0 else (-8 if offset % 1 else 0)
            accent += 4 if length >= 2 else 0
            part.note(start + offset, pitch, length, max(1, min(127, velocity + accent)), transpose)

    @staticmethod
    def progression(bar: int, slow: bool) -> Tuple[str, Tuple[str, ...]]:
        if slow:
            return Zercone.CHORDS[((bar - 1) % 8) // 2]
        return Zercone.CHORDS[(bar - 1) % 8]

    @staticmethod
    def arpeggio(part: Part, bar: int, step: float, velocity: int) -> None:
        _, voicing = Zercone.progression(bar, bar <= 8)
        start = Zercone.bar(bar)
        for index in range(int(4 / step)):
            note, octave = Zercone.ARPEGGIO[index % len(Zercone.ARPEGGIO)]
            offset = index * step
            accent = 10 if offset % 1 == 0 else (0 if offset % 0.5 == 0 else -8)
            part.note(start + offset, voicing[note], step * 0.9, max(1, min(127, velocity + accent)), transpose=12 + octave)

    def compose(self) -> MIDIFile:
        score = self.score()
        lead = score.part("Lead", channel=0, program=81)
        keys = score.part("Keys", channel=1, program=4)
        sparkle = score.part("Sparkle", channel=2, program=84)
        haze = score.part("Haze", channel=3, program=91)
        pad = score.part("Pad", channel=4, program=89)
        bass = score.part("Bass", channel=5, program=38)
        drums = score.part("Drums", channel=Percussion.CHANNEL)
        effects = score.part("Effects", channel=6, program=122)
        arp = score.part("Arp", channel=12, program=81)
        air = score.part("Air", channel=13, program=88)

        Zercone.melody(lead, 1, Zercone.INTRO, 86)
        Zercone.melody(lead, 9, Zercone.VERSE, 90)
        for bar in range(17, 81, 8):
            Zercone.melody(lead, bar, Zercone.MAIN, 94 if bar < 73 else 100)
        Zercone.melody(lead, 81, Zercone.VERSE, 84)

        for bar in (9, 17):
            Zercone.melody(keys, bar, Zercone.MAIN, 74)
        for bar in range(33, 81):
            _, voicing = Zercone.progression(bar, False)
            start = Zercone.bar(bar)
            softer = 0 if Zercone.within(bar, ((41, 64), (73, 80))) else 12
            for offset, length, velocity in ((0.0, 1.4, 80), (1.5, 0.9, 66), (3.0, 0.45, 70), (3.5, 0.45, 62)):
                keys.chord(start + offset, voicing, length, velocity - softer, strum=0.012)

        for first, last, step, velocity, slope in Zercone.ARPEGGIOS:
            for bar in range(first, last + 1):
                Zercone.arpeggio(arp, bar, step, velocity + slope * (bar - first))

        for first, last in Zercone.AIRS:
            air.chord(Zercone.bar(first), Zercone.PEDAL, Zercone.bar(last + 1) - Zercone.bar(first), 64)

        for bar in (49, 57, 73):
            Zercone.melody(sparkle, bar, Zercone.MAIN, 74, transpose=12)

        for bar in range(57, 89, 8):
            Zercone.melody(haze, bar, Zercone.HAZE, 78)

        for bar in range(1, Zercone.BARS + 1):
            slow = bar <= 8
            if slow and bar % 2 == 0:
                continue
            root, voicing = Zercone.progression(bar, slow)
            start = Zercone.bar(bar)
            length = 8.0 if slow else 4.0
            pad.chord(start, voicing, length, 70 if bar < 73 else 76)
            if bar < 9:
                continue
            if Zercone.within(bar, Zercone.LIGHT + Zercone.FULL):
                for offset, size, velocity, octave in ((0.0, 1.5, 104, 0), (1.5, 0.5, 84, 0), (2.0, 1.0, 96, 0), (3.0, 0.5, 80, 12), (3.5, 0.5, 86, 0)):
                    bass.note(start + offset, root, size - 0.05, velocity, transpose=octave)
            else:
                bass.note(start, root, 3.95, 92 if bar < 81 else 80)
        pad.ramp(Controller.EXPRESSION, 0.0, 16.0, 40, 110, step=0.25)
        pad.ramp(Controller.EXPRESSION, Zercone.bar(81), Zercone.bar(89), 110, 70, step=0.25)

        self.drums(drums)

        for bar in (31, 71):
            effects.note(Zercone.bar(bar), Zercone.SWEEP, 8.0, 100)

        end = Zercone.bar(Zercone.BARS + 1)

        Zerc.stroke(score, end, "Ending ", channels=(7, 8, 10, 11, 14))
        pad.chord(end, ("F2", "C3", "F3", "A3"), 5.0, 72)
        bass.note(end, "F1", 4.5, 96)
        return score.midi

    def drums(self, part: Part) -> None:
        for bar in range(1, Zercone.BARS + 1):
            light = Zercone.within(bar, Zercone.LIGHT)
            full = Zercone.within(bar, Zercone.FULL)
            first, last = Zercone.BUILD
            if first <= bar <= last:
                rise = 8 * (bar - first)
                hits: List[Hit] = [(sixteenth * 0.25, Groove.HAT, 40 + rise + (12 if sixteenth % 4 == 0 else 0)) for sixteenth in range(16)]
                if bar == last - 1:
                    hits += [(beat * 0.5, Groove.SNARE, 50 + beat * 3) for beat in range(8)]
                elif bar == last:
                    hits += [(sixteenth * 0.25, Groove.SNARE, 70 + sixteenth * 3) for sixteenth in range(16)]
                Groove.write(part, Zercone.bar(bar), hits)
                continue
            if not light and not full:
                continue
            hits = []
            if bar in Zercone.SECTIONS:
                hits.append((0.0, Groove.CRASH, 96))
            if light:
                hits += [(0.0, Groove.KICK, 100), (2.5, Groove.KICK, 80), (1.0, Groove.CLAP, 70), (3.0, Groove.CLAP, 74)]
                hits += Groove.eighths(Groove.HAT, 66, 52)
            else:
                hits += [(0.0, Groove.KICK, 108), (1.5, Groove.KICK, 86), (2.0, Groove.KICK, 100), (1.0, Groove.SNARE, 104), (3.0, Groove.SNARE, 108), (1.0, Groove.CLAP, 64), (3.0, Groove.CLAP, 68)]
                for sixteenth in range(16):
                    if sixteenth == 14 and bar % 2 == 0:
                        hits.append((3.5, Groove.OPEN_HAT, 70))
                    elif sixteenth % 2 == 0 or sixteenth in (7, 15):
                        hits.append((sixteenth * 0.25, Groove.HAT, 76 if sixteenth % 4 == 0 else (60 if sixteenth % 2 == 0 else 44)))
            if bar + 1 in Zercone.SECTIONS:
                hits = Groove.before(hits, 2.0)
                if full:
                    hits += Groove.FILL
                else:
                    hits += [(2.0, Groove.KICK, 84), (3.0, Groove.CLAP, 80), (3.5, Groove.CLAP, 88), (3.75, Groove.CLAP, 96)]
            Groove.write(part, Zercone.bar(bar), hits)

    def strips(self) -> Dict[str, Strip]:
        haze = Analog(
            "saw", voices=5, detune=10.0, width=0.8,
            amplitude=Envelope(0.35, 1.5, 0.85, 0.9, curve=1.3),
            cutoff=1400.0, keytrack=0.5, contour=Envelope(0.6, 2.0, 0.6, 0.9), amount=0.8, velocity_amount=0.4,
            poles=2, vibrato_rate=5.2, vibrato_depth=6.0, vibrato_delay=0.6, drift=2.0, seed=23,
        )
        drums = Palette.kit(
            Kick(start=150.0, end=47.0, sweep=0.032, decay=0.42, click=0.3, drive=1.6),
            Snare(tone=190.0, tone_decay=0.12, noise_decay=0.2, snap=0.75),
            low_tom=105.0, high_tom=150.0,
        )
        return {
            "Lead": Strip(Palette.lead(), gain=-6.0, reverb=0.18, delay=0.16),
            "Keys": Strip(Palette.keys(decay=1.8, release=0.35), gain=-6.0, pan=-0.25, reverb=0.2, duck=0.15),
            "Sparkle": Strip(Palette.pluck(decay=0.5), gain=-3.0, pan=0.3, reverb=0.3, delay=0.2),
            "Haze": Strip(haze, gain=-9.0, pan=-0.15, reverb=0.4, duck=0.2),
            "Pad": Strip(Palette.atmosphere(), gain=-13.0, reverb=0.35, duck=0.35, highpass=120.0),
            "Bass": Strip(Palette.synth_bass(seed=24), gain=-8.0, reverb=0.02, duck=0.25, drive=1.3),
            "Drums": Strip(drums, gain=-0.5, reverb=0.08),
            "Arp": Strip(Palette.pluck(decay=0.35, release=0.12, cutoff=1400.0), gain=-5.0, pan=-0.3, reverb=0.25, delay=0.22, duck=0.4),
            "Air": Strip(Palette.air(), gain=-17.0, pan=0.1, reverb=0.6, duck=0.2),
            "Effects": Strip(Sweep(low=250.0, high=9000.0), gain=-12.0, reverb=0.5),
            **Zerc.stroke_strips("Ending "),
        }

    def master(self) -> Master:
        return Master(
            reverb=Palette.hall(2.4, seed=12),
            delay=Palette.echo(feedback=0.38, repeats=6),
            ducking=Ducking("Drums", (Groove.KICK,), attack=0.005, release=0.25),
            loudness=-16.0,
            tail=3.5,
            fade=1.5,
        )
