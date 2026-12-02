from __future__ import annotations

from typing import ClassVar, Dict, List, Tuple

from engine.drums import Kick, Snare
from engine.dsp import Envelope
from engine.instruments import Analog, Sweep
from engine.midi import Controller, MIDIFile, Percussion
from engine.mixer import Ducking, Master, Strip
from engine.score import Part, Song
from songs.groove import Groove, Hit
from songs.palette import Palette
from songs.zerc import Zerc

Melody = Tuple[Tuple[float, str, float], ...]

class Zercone(Song):
    # The Zerc motif grown into a piece. The three melody loops and the counter-line are the
    # ones from the original GarageBand project, note for note (C4 = middle C); harmony,
    # bass, drums, the arrangement and the ending were added here. It is voiced with the
    # shared Palette, like Zerc and the user-interface sounds: a saw ensemble lead, soft
    # keys, a pluck an octave above the lead, the haze counter-line, pad and synth bass.
    name: ClassVar[str] = "zercone"
    title: ClassVar[str] = "Zercone"

    # Eight bars each. INTRO answers the motif with long notes every two bars, VERSE with
    # longer ones still, and MAIN repeats the motif every bar.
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
    # The "Emerald Haze" counter-line, one note per chord.
    HAZE: ClassVar[Melody] = ((0, "A3", 4), (4, "D4", 3.5), (7.5, "C4", 4), (11.5, "G3", 4.5), (16, "A3", 4), (20, "D4", 3.5), (23.5, "C4", 4), (27.5, "D4", 4.5))

    # One chord per bar under MAIN: IV ii I V / IV ii vi V in C major, the V as G7sus4 so the
    # loop floats back to F instead of closing. Each chord: bass root and upper voicing.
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
    # Bars where each section starts, and the bars with light and full drums.
    SECTIONS: ClassVar[Tuple[int, ...]] = (17, 25, 33, 41, 49, 57, 65, 73, 81)
    LIGHT: ClassVar[Tuple[Tuple[int, int], ...]] = ((17, 24), (65, 72))
    FULL: ClassVar[Tuple[Tuple[int, int], ...]] = ((33, 64), (73, 80))
    # The key the riser is played on.
    SWEEP: ClassVar[int] = 60

    @staticmethod
    def within(bar: int, ranges: Tuple[Tuple[int, int], ...]) -> bool:
        return any(first <= bar <= last for first, last in ranges)

    @staticmethod
    def melody(part: Part, bar: int, melody: Melody, velocity: int, transpose: int = 0) -> None:
        # The original notes all have velocity 98; shape them a little: the first note of each
        # bar leans in, off-beat eighths fall back, long notes sing.
        start = Zercone.bar(bar)
        for offset, pitch, length in melody:
            accent = 6 if offset % 4 == 0 else (-8 if offset % 1 else 0)
            accent += 4 if length >= 2 else 0
            part.note(start + offset, pitch, length, max(1, min(127, velocity + accent)), transpose)

    @staticmethod
    def progression(bar: int, slow: bool) -> Tuple[str, Tuple[str, ...]]:
        # The intro runs the same progression at half speed (two bars per chord), F Dm C Gsus.
        if slow:
            return Zercone.CHORDS[((bar - 1) % 8) // 2]
        return Zercone.CHORDS[(bar - 1) % 8]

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

        # Lead: intro, verse, then the main loop; the verse returns as the outro.
        Zercone.melody(lead, 1, Zercone.INTRO, 86)
        Zercone.melody(lead, 9, Zercone.VERSE, 90)
        for bar in range(17, 81, 8):
            Zercone.melody(lead, bar, Zercone.MAIN, 94 if bar < 73 else 100)
        Zercone.melody(lead, 81, Zercone.VERSE, 84)

        # Keys: double the main loop against the verse (as in the original), then turn into
        # syncopated chord comping in the second half.
        for bar in (9, 17):
            Zercone.melody(keys, bar, Zercone.MAIN, 74)
        for bar in list(range(41, 65)) + list(range(73, 81)):
            _, voicing = Zercone.progression(bar, False)
            start = Zercone.bar(bar)
            for offset, length, velocity in ((0.0, 1.4, 80), (1.5, 0.9, 66), (3.0, 0.45, 70), (3.5, 0.45, 62)):
                keys.chord(start + offset, voicing, length, velocity, strum=0.012)

        # Sparkle: the main loop an octave up, plucked, over the lead where the harp of the
        # first version played (that harp was too quiet to hear).
        for bar in (49, 57, 73):
            Zercone.melody(sparkle, bar, Zercone.MAIN, 74, transpose=12)

        # Haze counter-line from bar 57 to the end.
        for bar in range(57, 89, 8):
            Zercone.melody(haze, bar, Zercone.HAZE, 78)

        # Pad and bass.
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

        # Risers into the full sections.
        for bar in (31, 71):
            effects.note(Zercone.bar(bar), Zercone.SWEEP, 8.0, 100)

        # Ending: the Zerc startup chord, as the last thing the song says.
        end = Zercone.bar(Zercone.BARS + 1)
        # Channels 0-6 and 9 (drums) are taken by the song.
        Zerc.stroke(score, end, "Ending ", channels=(7, 8, 10, 11))
        pad.chord(end, ("F2", "C3", "F3", "A3"), 5.0, 72)
        bass.note(end, "F1", 4.5, 96)
        return score.midi

    def drums(self, part: Part) -> None:
        for bar in range(1, Zercone.BARS + 1):
            light = Zercone.within(bar, Zercone.LIGHT)
            full = Zercone.within(bar, Zercone.FULL)
            if not light and not full:
                continue
            hits: List[Hit] = []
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
            "Drums": Strip(drums, gain=-3.0, reverb=0.08),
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
