from typing import Callable, ClassVar, Dict, List, Tuple

import numpy as np
import pytest

from build import Builder
from engine.instruments import Analog
from engine.midi import Controller, MIDIFile, Percussion, Tempo, Track
from engine.mixer import Ducking, Master, Mixer, Strip
from engine.effects import Delay, Reverb
from engine.dsp import Envelope
from engine.score import Song
from songs.palette import Palette

class TestGeneralMIDI:
    # General MIDI Level 1: percussion key map (channel 10) and controller numbers.
    KEYS: ClassVar[List[Tuple[int, int]]] = [
        (Percussion.BASS_DRUM, 36), (Percussion.SNARE, 38), (Percussion.HAND_CLAP, 39),
        (Percussion.CLOSED_HI_HAT, 42), (Percussion.LOW_TOM, 45), (Percussion.OPEN_HI_HAT, 46),
        (Percussion.HI_MID_TOM, 48), (Percussion.CRASH_CYMBAL, 49), (Percussion.MARACAS, 70),
    ]

    @pytest.mark.parametrize("key,expected", KEYS)
    def test_percussion_keys(self, key: int, expected: int) -> None:
        assert key == expected

    def test_percussion_channel_is_channel_10(self) -> None:
        # Channels are numbered 1-16 in the specification and 0-15 in the status byte.
        assert Percussion.CHANNEL == 10 - 1

    def test_controllers(self) -> None:
        assert Controller.VOLUME == 7
        assert Controller.EXPRESSION == 11

    def test_every_drum_track_is_on_the_percussion_channel(self) -> None:
        # A track that plays a drum kit must be on channel 10, or a General MIDI player would
        # play its keys as pitched notes.
        for path, song in Builder.songs.items():
            midi = song().compose()
            for track in midi.tracks:
                if track.name in ("Drums", "Kick", "Shaker"):
                    assert track.channel == Percussion.CHANNEL, (path, track.name)

    def test_no_two_programs_share_a_channel(self) -> None:
        # A program change applies to the whole channel, so two tracks with different
        # programs on one channel would make a General MIDI player use the wrong sound.
        for path, song in Builder.songs.items():
            programs: Dict[int, int] = {}
            for track in song().compose().tracks:
                if track.program is None:
                    continue
                assert programs.setdefault(track.channel, track.program) == track.program, (path, track.name, track.channel)

class TestSong:
    class Waltz(Song):
        tempo: ClassVar[float] = 90.0

    def test_seconds_follow_the_tempo(self) -> None:
        assert Song.seconds(2.0) == pytest.approx(1.0)
        assert TestSong.Waltz.seconds(3.0) == pytest.approx(2.0)

    def test_bars_count_from_one_in_four_four(self) -> None:
        assert Song.bar(1) == 0.0
        assert Song.bar(2) == 4.0
        assert Song.bar(89) == 352.0

    def test_score_carries_tempo_and_key(self) -> None:
        midi = TestSong.Waltz().score().midi
        assert [tempo.bpm for tempo in midi.tempos] == [90.0]
        assert midi.key_signature == TestSong.Waltz.key

class TestBuilderSelection:
    def test_all_songs_when_none_are_named(self) -> None:
        assert Builder.expand([]) == sorted(Builder.songs)

    def test_order_is_kept_and_repeats_are_dropped(self) -> None:
        assert Builder.expand(["zerc", "user-interface/ringtone", "zerc"]) == ["zerc", "user-interface/ringtone"]

    def test_unknown_song_is_refused(self) -> None:
        with pytest.raises(KeyError):
            Builder.expand(["zerc", "no-such-song"])

class TestSolo:
    RATE: ClassVar[int] = 48000

    @staticmethod
    def score() -> MIDIFile:
        midi = MIDIFile(tempos=[Tempo(0, 120.0)])
        tone, pad, kick = Track("Tone"), Track("Pad"), Track("Kick", channel=Percussion.CHANNEL)
        tone.add(0, 480, 72, 100)
        tone.add(960, 960, 76, 90)
        pad.add(0, 3840, 60, 80)
        kick.add(0, 120, Percussion.BASS_DRUM, 100)
        kick.add(1920, 120, Percussion.BASS_DRUM, 100)
        midi.tracks += [tone, pad, kick]
        return midi

    @staticmethod
    def strips() -> Dict[str, Strip]:
        voice = Analog("triangle", amplitude=Envelope(0.005, 1.0, 0.0, 0.3), cutoff=3000.0)
        return {
            "Tone": Strip(voice, reverb=0.3, delay=0.2),
            "Pad": Strip(voice, gain=-6.0, pan=0.4, reverb=0.4, duck=0.5),
            "Kick": Strip(Palette.kick(), gain=-3.0),
        }

    def test_solo_tracks_add_up_to_the_mix(self) -> None:
        # Mixing, effect sends and ducking are linear in each track, so the solo buses must
        # sum to the full bus; a solo keeps the ducking of the whole song.
        master = Master(reverb=Reverb(decay=0.8), delay=Delay(time=0.375, feedback=0.4, repeats=3), ducking=Ducking("Kick", (Percussion.BASS_DRUM,)))
        midi = TestSolo.score()
        whole = Mixer(TestSolo.RATE).mix(midi, TestSolo.strips(), master)
        parts = sum(Mixer(TestSolo.RATE).mix(midi, TestSolo.strips(), master, solo=(track.name,)) for track in midi.tracks)
        assert np.allclose(whole, parts, atol=1e-5 * np.abs(whole).max())

class TestPalette:
    RATE: ClassVar[int] = 48000
    # The cores are one voice in the centre: identical on both sides, so they do not beat
    # between the speakers and sound the same in mono (.docs/sounds.md).
    CORES: ClassVar[List[Tuple[str, Callable[[], Analog]]]] = [
        ("tone", Palette.tone), ("keys", Palette.keys), ("whistle", Palette.whistle),
        ("shimmer", Palette.shimmer), ("signal", Palette.signal),
    ]

    @pytest.mark.parametrize("name,core", CORES)
    def test_cores_are_centred(self, name: str, core: Callable[[], Analog]) -> None:
        rendered = core().render(69, 0.8, 0.5, TestPalette.RATE)
        assert np.any(rendered[0]), name
        # cos and sin of 45 degrees (the centre of the pan law) differ in the last bit.
        assert np.allclose(rendered[0], rendered[1], rtol=1e-9, atol=0.0), name
