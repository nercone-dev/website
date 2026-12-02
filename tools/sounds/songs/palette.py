from __future__ import annotations

from typing import Dict

from engine.drums import Clap, DrumKit, Kick, Metal, Snare, Tom
from engine.dsp import Envelope
from engine.effects import Delay, Reverb
from engine.instruments import Analog, Instrument
from engine.midi import Percussion

class Palette:
    # The voices, drums and spaces that every NecOS / nercone.dev sound is built from, so
    # that Zerc, the songs and the user-interface sounds are one family.
    #
    # The voices are synthetic and imitate no instrument, as current system sounds do
    # (Windows 11's are "digitally sculpted" with round waveforms; iOS uses soft drop-like
    # tones, echoes and electronic remixes). Earlier versions used an FM electric piano,
    # additive bells, a harp and an FM chime, which sounded dated (see .docs/sounds.md).
    #
    # Cores (tone, keys, whistle, shimmer, signal) are one voice in the centre with no
    # detune, so they sound the same in mono and do not beat between the speakers; width
    # comes from the ensembles (pluck, bloom, pad, atmosphere), panning, echoes and rooms.

    # Cores

    @staticmethod
    def tone(decay: float = 1.2, release: float = 0.4) -> Analog:
        # The round core: a triangle (nearly a sine, with soft odd harmonics) that slides up a
        # semitone into its pitch within the first few hundredths of a second, like a drop,
        # with a brief brighter edge from the filter, then a clean decay. Warnings use a short
        # release, so their pulses stay separate; Zerc a long decay, so its chord rings.
        return Analog(
            "triangle", voices=1,
            amplitude=Envelope(0.003, decay, 0.0, release),
            cutoff=1800.0, keytrack=0.7, contour=Envelope(0.001, 0.12, 0.0, 0.1), amount=1.6, velocity_amount=0.5,
            poles=2, bend=-1.0, bend_time=0.012, seed=71,
        )

    @staticmethod
    def keys(decay: float = 3.0, release: float = 0.8) -> Analog:
        # Soft synth keys: one saw through a low-pass that opens with the strike and closes to
        # a warm tone, so a chord has harmonics (and body on small speakers) without the
        # metallic attack of an FM electric piano. One voice, so it holds still in stereo.
        return Analog(
            "saw", voices=1,
            amplitude=Envelope(0.004, decay, 0.0, release),
            cutoff=520.0, keytrack=0.8, contour=Envelope(0.002, 0.6, 0.35, 0.4), amount=1.8, velocity_amount=0.6,
            poles=2, seed=77,
        )

    @staticmethod
    def whistle() -> Analog:
        # A whistle-like lead: a nearly pure tone that scoops up into each note and gains a
        # gentle vibrato as it is held.
        return Analog(
            "triangle", voices=1,
            amplitude=Envelope(0.03, 3.0, 0.7, 0.15, curve=1.3),
            cutoff=700.0, keytrack=1.0, poles=2,
            vibrato_rate=5.2, vibrato_depth=8.0, vibrato_delay=0.3,
            bend=-0.6, bend_time=0.04, seed=73,
        )

    @staticmethod
    def shimmer(decay: float = 0.9, release: float = 0.3) -> Analog:
        # A pure sine, usually an octave above the core: light on top without the metallic
        # partials of a bell. With a long decay it is the glassy ring of Zerc and the songs.
        return Analog("sine", voices=1, amplitude=Envelope(0.003, decay, 0.0, release), cutoff=20000.0, keytrack=0.0, seed=74)

    # Ensembles

    @staticmethod
    def pluck(decay: float = 0.7, release: float = 0.15) -> Analog:
        # A synth pluck: three slightly detuned saws through a filter that snaps shut, so each
        # note starts bright and falls into a soft tone (the plucks of current electronic pop).
        return Analog(
            "saw", voices=3, detune=7.0, width=0.6,
            amplitude=Envelope(0.002, decay, 0.0, release),
            cutoff=420.0, keytrack=0.8, contour=Envelope(0.001, 0.2, 0.0, 0.1), amount=2.0, velocity_amount=0.5,
            poles=2, drift=1.0, seed=72,
        )

    @staticmethod
    def lead() -> Analog:
        # A sustaining lead for the songs: three saws, a filter that opens on each note and
        # settles, and a slight resonance for presence.
        return Analog(
            "saw", voices=3, detune=6.0, width=0.5,
            amplitude=Envelope(0.003, 0.9, 0.45, 0.28),
            cutoff=1300.0, keytrack=0.7, contour=Envelope(0.002, 0.45, 0.2, 0.25), amount=2.0, velocity_amount=0.6,
            poles=2, resonance=0.25, drift=1.5, seed=21,
        )

    @staticmethod
    def bloom(release: float = 0.9) -> Analog:
        # A soft chord that swells in under the strike and dies away within about a second:
        # five detuned saw voices with drift, a gently opening filter. It gives a short sound
        # body, width and movement (the partials change as the filter opens).
        return Analog(
            "saw", voices=5, detune=12.0, width=0.9,
            amplitude=Envelope(0.05, 1.4, 0.0, release, curve=1.5),
            cutoff=1000.0, keytrack=0.2, contour=Envelope(0.08, 0.8, 0.2, 0.6), amount=0.8,
            velocity_amount=0.3, poles=2, drift=3.0, seed=61,
        )

    @staticmethod
    def pad() -> Analog:
        # A chord pad that swells in a quarter of a second, so chords can change every bar.
        return Analog(
            "saw", voices=5, detune=14.0, width=0.9,
            amplitude=Envelope(0.25, 2.0, 0.75, 0.9, curve=1.5),
            cutoff=900.0, keytrack=0.3,
            contour=Envelope(0.6, 2.5, 0.5, 0.9), amount=1.0, velocity_amount=0.4,
            poles=2, drift=2.0, seed=43,
        )

    @staticmethod
    def atmosphere() -> Analog:
        # Zerc's grey stroke: a wide seven-voice pad that blooms over a second and a half.
        return Analog(
            "saw", voices=7, detune=16.0, width=0.9,
            amplitude=Envelope(0.9, 2.5, 0.8, 1.8, curve=1.5),
            cutoff=1100.0, keytrack=0.3,
            contour=Envelope(1.6, 3.0, 0.5, 1.8), amount=1.4, velocity_amount=0.3,
            poles=2, drift=2.0, seed=2,
        )

    @staticmethod
    def air() -> Analog:
        # High, quiet, slowly breathing triangles above everything.
        return Analog(
            "triangle", voices=3, detune=6.0, width=1.0,
            amplitude=Envelope(1.0, 2.0, 0.8, 2.0, curve=1.5),
            cutoff=7000.0, keytrack=0.0, vibrato_rate=4.5, vibrato_depth=5.0, vibrato_delay=0.5, seed=5,
        )

    # Low end

    @staticmethod
    def sub(release: float = 0.6) -> Analog:
        # A round low note in the centre, an octave or two under the chord.
        return Analog("triangle", voices=1, amplitude=Envelope(0.02, 1.0, 0.0, release), cutoff=600.0, keytrack=0.0, seed=62)

    @staticmethod
    def bass() -> Analog:
        return Analog(
            "triangle", voices=1,
            amplitude=Envelope(0.01, 2.0, 0.6, 0.2),
            cutoff=420.0, keytrack=0.0, poles=2, sub=0.3, seed=44,
        )

    @staticmethod
    def synth_bass(seed: int) -> Analog:
        # The driving bass of the songs: a saw through a four-pole filter with a short
        # pluck of its own, and a sine an octave down for weight.
        return Analog(
            "saw", voices=1,
            amplitude=Envelope(0.004, 0.6, 0.55, 0.07),
            cutoff=240.0, keytrack=0.55, contour=Envelope(0.002, 0.22, 0.0, 0.09), amount=1.55,
            poles=4, sub=0.65, seed=seed,
        )

    # Warnings

    @staticmethod
    def signal() -> Analog:
        # The signal voice of warnings: a saw through a four-pole filter that follows the
        # pitch (at about four times the fundamental) with a resonance there, so harmonics 2-4
        # stand up next to the fundamental (IEC 60601-1-8 asks for the first four within 15 dB,
        # which makes a warning audible on small speakers, in noise and with hearing loss, and
        # easy to locate) while everything above them is rolled off and nothing is piercing.
        # A short, brighter edge and a small slide into the pitch, as in tone(). One voice:
        # with detuned unison voices the harmonics beat against each other and their balance
        # would change from moment to moment; the width comes from the halo instead.
        return Analog(
            "saw", voices=1,
            amplitude=Envelope(0.008, 0.8, 0.35, 0.1),
            cutoff=1050.0, keytrack=1.0, contour=Envelope(0.001, 0.08, 0.0, 0.05), amount=0.6, velocity_amount=0.3,
            poles=4, resonance=1.0, bend=-0.5, bend_time=0.01, seed=76,
        )

    @staticmethod
    def halo() -> Analog:
        # The upper layer of warnings: a short round tone an octave above the signal.
        return Analog(
            "triangle", voices=1,
            amplitude=Envelope(0.006, 0.6, 0.0, 0.08),
            cutoff=2600.0, keytrack=0.4, poles=2, seed=75,
        )

    @staticmethod
    def body() -> Analog:
        # The low layer of warnings: a short triangle an octave under each pulse, ending well
        # before the next one, so the pulses get weight without blurring.
        return Analog("triangle", voices=1, amplitude=Envelope(0.006, 0.25, 0.0, 0.04), cutoff=900.0, keytrack=0.0, seed=64)

    # Drums

    @staticmethod
    def kick() -> Kick:
        # A soft, round kick. Its sweep starts at 180 Hz and it has some click, so it still
        # registers on phone speakers, which drop its low end.
        return Kick(start=180.0, end=50.0, sweep=0.03, decay=0.32, click=0.3, drive=1.4)

    @staticmethod
    def clap() -> Clap:
        return Clap()

    @staticmethod
    def shaker() -> Metal:
        return Metal(decay=0.045, highpass=6500.0, noise=0.9, tone=1.1)

    @staticmethod
    def kit(kick: Kick, snare: Snare, low_tom: float, high_tom: float) -> DrumKit:
        # The full kit of the songs on the General MIDI keys; the kick, the snare and the
        # tuning of the toms are chosen per song.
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
    def room() -> Reverb:
        # The shared space of the user-interface sounds: not an audible room (few early
        # reflections) but a soft, dark tail behind the echo, as in current system sounds.
        # The 30 ms pre-delay keeps the onsets crisp; the low cut at 150 Hz leaves some warmth.
        return Reverb(decay=1.6, damping=0.25, predelay=0.03, buildup=0.03, early=0.08, lowcut=150.0, seed=11)

    @staticmethod
    def booth() -> Reverb:
        # A drier, shorter room for warnings: each pulse must stay separate from the next.
        return Reverb(decay=1.1, damping=0.35, predelay=0.025, buildup=0.02, early=0.35, lowcut=180.0, seed=12)

    @staticmethod
    def hall(decay: float, seed: int) -> Reverb:
        # The larger, still soft space of Zerc and the songs.
        return Reverb(decay=decay, damping=0.35, predelay=0.025, buildup=0.04, early=0.15, lowcut=170.0, seed=seed)

    @staticmethod
    def echo(time: float = 0.375, feedback: float = 0.3, repeats: int = 4) -> Delay:
        # A dotted-eighth ping-pong echo (0.375 s at 120 BPM).
        return Delay(time=time, feedback=feedback, repeats=repeats, lowcut=500.0, highcut=6000.0)
