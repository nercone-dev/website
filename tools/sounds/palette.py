from __future__ import annotations

from typing import Dict

from engine.drums import Clap, DrumKit, Kick, Metal, Snare, Tom
from engine.dsp import Envelope
from engine.effects import Delay, Reverb
from engine.instruments import Analog, Instrument, Mallet
from engine.midi import Percussion

class Palette:
    @staticmethod
    def tone(decay: float = 1.2, release: float = 0.4) -> Analog:
        return Analog(
            "triangle", voices=1,
            amplitude=Envelope(0.003, decay, 0.0, release),
            cutoff=1800.0, keytrack=0.7, contour=Envelope(0.001, 0.12, 0.0, 0.1), amount=1.6, velocity_amount=0.5,
            poles=2, bend=-1.0, bend_time=0.012, seed=71,
        )

    @staticmethod
    def keys(decay: float = 3.0, release: float = 0.8) -> Analog:
        return Analog(
            "saw", voices=1,
            amplitude=Envelope(0.004, decay, 0.0, release),
            cutoff=520.0, keytrack=0.8, contour=Envelope(0.002, 0.6, 0.35, 0.4), amount=1.8, velocity_amount=0.6,
            poles=2, seed=77,
        )

    @staticmethod
    def shimmer(decay: float = 0.9, release: float = 0.3) -> Analog:
        return Analog("sine", voices=1, amplitude=Envelope(0.003, decay, 0.0, release), cutoff=20000.0, keytrack=0.0, seed=74)

    # Mallets: soft, rounded strikes for the UI sounds

    @staticmethod
    def wood(decay: float = 0.07) -> Mallet:
        # A muted wooden tock; the short downward bend gives it body without a pitch you can hum.
        return Mallet(
            modes=((1.0, 1.0, 1.0), (3.93, 0.28, 0.3)),
            decay=decay, attack=0.0008, release=0.02, brightness=0.8,
            noise=0.22, noise_decay=0.0015, noise_band=(1200.0, 7000.0),
            bend=2.0, bend_time=0.004, seed=41,
        )

    @staticmethod
    def glass(decay: float = 0.3, bend: float = 0.0, bend_time: float = 0.01) -> Mallet:
        # A tuned bar: the overtones are two octaves and a little over three octaves up, so it stays consonant.
        return Mallet(
            modes=((1.0, 1.0, 1.0), (4.0, 0.2, 0.32), (10.0, 0.05, 0.12)),
            decay=decay, attack=0.003, release=0.06, brightness=0.6,
            noise=0.03, noise_decay=0.002, noise_band=(2000.0, 9000.0),
            bend=bend, bend_time=bend_time, seed=43,
        )

    @staticmethod
    def bell(decay: float = 0.8) -> Mallet:
        # Brighter than glass, with harmonic overtones, for sounds that must be noticed.
        return Mallet(
            modes=((1.0, 1.0, 1.0), (2.0, 0.28, 0.55), (3.0, 0.1, 0.35), (4.0, 0.08, 0.25), (6.0, 0.03, 0.15)),
            decay=decay, attack=0.004, release=0.1, brightness=0.5,
            noise=0.02, noise_decay=0.002, noise_band=(2000.0, 9000.0), seed=47,
        )

    # Ensembles

    @staticmethod
    def pluck(decay: float = 0.7, release: float = 0.15, cutoff: float = 420.0) -> Analog:
        return Analog(
            "saw", voices=3, detune=7.0, width=0.6,
            amplitude=Envelope(0.002, decay, 0.0, release),
            cutoff=cutoff, keytrack=0.8, contour=Envelope(0.001, 0.2, 0.0, 0.1), amount=2.0, velocity_amount=0.5,
            poles=2, drift=1.0, seed=72,
        )

    @staticmethod
    def lead() -> Analog:
        return Analog(
            "saw", voices=3, detune=6.0, width=0.5,
            amplitude=Envelope(0.003, 0.9, 0.45, 0.28),
            cutoff=1300.0, keytrack=0.7, contour=Envelope(0.002, 0.45, 0.2, 0.25), amount=2.0, velocity_amount=0.6,
            poles=2, resonance=0.25, drift=1.5, seed=21,
        )

    @staticmethod
    def atmosphere() -> Analog:
        return Analog(
            "saw", voices=7, detune=16.0, width=0.9,
            amplitude=Envelope(0.9, 2.5, 0.8, 1.8, curve=1.5),
            cutoff=1100.0, keytrack=0.3,
            contour=Envelope(1.6, 3.0, 0.5, 1.8), amount=1.4, velocity_amount=0.3,
            poles=2, drift=2.0, seed=2,
        )

    @staticmethod
    def air() -> Analog:
        return Analog(
            "triangle", voices=3, detune=6.0, width=1.0,
            amplitude=Envelope(1.0, 2.0, 0.8, 2.0, curve=1.5),
            cutoff=7000.0, keytrack=0.0, vibrato_rate=4.5, vibrato_depth=5.0, vibrato_delay=0.5, seed=5,
        )

    @staticmethod
    def synth_bass(seed: int) -> Analog:
        return Analog(
            "saw", voices=1,
            amplitude=Envelope(0.004, 0.6, 0.55, 0.07),
            cutoff=240.0, keytrack=0.55, contour=Envelope(0.002, 0.22, 0.0, 0.09), amount=1.55,
            poles=4, sub=0.65, seed=seed,
        )

    # Drums

    @staticmethod
    def clap() -> Clap:
        return Clap()

    @staticmethod
    def kit(kick: Kick, snare: Snare, low_tom: float, high_tom: float) -> DrumKit:
        pieces: Dict[int, Instrument] = {
            Percussion.BASS_DRUM: kick,
            Percussion.SNARE: snare,
            Percussion.HAND_CLAP: Palette.clap(),
            Percussion.CLOSED_HI_HAT: Metal(decay=0.05, highpass=7800.0, noise=0.6),
            Percussion.OPEN_HI_HAT: Metal(decay=0.3, highpass=7200.0, noise=0.6),
            Percussion.CRASH_CYMBAL: Metal(decay=2.3, highpass=4500.0, noise=0.9, tone=1.3),
            Percussion.LOW_TOM: Tom(frequency=low_tom, decay=0.45),
            Percussion.HI_MID_TOM: Tom(frequency=high_tom, decay=0.38),
        }
        return DrumKit(pieces)

    # Spaces

    @staticmethod
    def hall(decay: float, seed: int) -> Reverb:
        return Reverb(decay=decay, damping=0.35, predelay=0.025, buildup=0.04, early=0.15, lowcut=170.0, seed=seed)

    @staticmethod
    def room(seed: int) -> Reverb:
        # A small, bright room: enough air to round off the strike, short enough to leave no tail in the way.
        return Reverb(decay=0.45, damping=0.4, predelay=0.006, buildup=0.008, early=0.2, lowcut=400.0, highcut=9000.0, seed=seed)

    @staticmethod
    def echo(time: float = 0.375, feedback: float = 0.3, repeats: int = 4) -> Delay:
        return Delay(time=time, feedback=feedback, repeats=repeats, lowcut=500.0, highcut=6000.0)
