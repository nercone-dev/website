from __future__ import annotations

from typing import ClassVar, Dict, Tuple

from engine.midi import KeySignature, MIDIFile
from engine.mixer import Master, Strip
from engine.score import Song
from palette import Palette

# A note of an earcon: (start in seconds, pitch, length in seconds, velocity, track).
Strike = Tuple[float, str, float, int, str]

class Earcon(Song):
    # A short UI sound. Every earcon is in F major, the key of Zerc, so that any two of them sound well together and with it.
    # The tempo is 60, so one beat is one second and the notes are written in seconds.
    directory: ClassVar[str] = "ui"
    tempo: ClassVar[float] = 60.0
    key: ClassVar[KeySignature] = KeySignature(-1, False)

    NOTES: ClassVar[Tuple[Strike, ...]] = ()
    # The integrated loudness (LUFS) of the sound. Sounds heard often are quieter than sounds that need attention.
    LOUDNESS: ClassVar[float] = -24.0
    TAIL: ClassVar[float] = 0.3
    FADE: ClassVar[float] = 0.08
    SEED: ClassVar[int] = 1

    def compose(self) -> MIDIFile:
        score = self.score()
        parts = {name: score.part(name, channel=index) for index, name in enumerate(self.strips())}
        for start, pitch, length, velocity, track in self.NOTES:
            parts[track].note(start, pitch, length, velocity)
        # A track without notes is left out, so that the MIDI file has only what is heard.
        score.midi.tracks = [track for track in score.midi.tracks if track.notes]
        return score.midi

    def master(self) -> Master:
        return Master(reverb=Palette.room(self.SEED), loudness=self.LOUDNESS, tail=self.TAIL, fade=self.FADE)

# Primary sounds: heard on almost every action, so they are short, quiet and have no melody.

class Tap(Earcon):
    name: ClassVar[str] = "tap"
    title: ClassVar[str] = "Tap"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "A5", 0.03, 96, "Wood"),)
    LOUDNESS: ClassVar[float] = -30.0
    TAIL: ClassVar[float] = 0.12
    FADE: ClassVar[float] = 0.04
    SEED: ClassVar[int] = 101

    def strips(self) -> Dict[str, Strip]:
        return {"Wood": Strip(Palette.wood(), reverb=0.04, highpass=250.0)}

class Tick(Earcon):
    name: ClassVar[str] = "tick"
    title: ClassVar[str] = "Tick"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "F6", 0.015, 80, "Wood"),)
    LOUDNESS: ClassVar[float] = -34.0
    TAIL: ClassVar[float] = 0.06
    FADE: ClassVar[float] = 0.02
    SEED: ClassVar[int] = 102

    def strips(self) -> Dict[str, Strip]:
        return {"Wood": Strip(Palette.wood(decay=0.03), highpass=400.0)}

class Toggle(Earcon):
    # A click with one glass note: higher for on, lower for off.
    LOUDNESS: ClassVar[float] = -28.0
    TAIL: ClassVar[float] = 0.2
    FADE: ClassVar[float] = 0.06

    def strips(self) -> Dict[str, Strip]:
        return {
            "Wood": Strip(Palette.wood(decay=0.05), gain=-4.0, highpass=250.0),
            "Glass": Strip(Palette.glass(decay=0.2), reverb=0.08),
        }

class ToggleOn(Toggle):
    name: ClassVar[str] = "toggle-on"
    title: ClassVar[str] = "Toggle On"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "C6", 0.02, 72, "Wood"), (0.012, "F6", 0.1, 92, "Glass"))
    SEED: ClassVar[int] = 103

class ToggleOff(Toggle):
    name: ClassVar[str] = "toggle-off"
    title: ClassVar[str] = "Toggle Off"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "C6", 0.02, 72, "Wood"), (0.012, "C6", 0.1, 84, "Glass"))
    SEED: ClassVar[int] = 104

# Secondary sounds: changes of place and of what is shown. Upward for opening, downward for closing.

class Surface(Earcon):
    LOUDNESS: ClassVar[float] = -26.0
    TAIL: ClassVar[float] = 0.35
    FADE: ClassVar[float] = 0.1

    def strips(self) -> Dict[str, Strip]:
        return {"Glass": Strip(Palette.glass(decay=0.32), reverb=0.14, highpass=200.0)}

class Open(Surface):
    name: ClassVar[str] = "open"
    title: ClassVar[str] = "Open"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "A5", 0.1, 78, "Glass"), (0.055, "D6", 0.2, 92, "Glass"))
    SEED: ClassVar[int] = 105

class Close(Surface):
    name: ClassVar[str] = "close"
    title: ClassVar[str] = "Close"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "D6", 0.1, 84, "Glass"), (0.055, "A5", 0.2, 80, "Glass"))
    SEED: ClassVar[int] = 106

class Navigate(Earcon):
    # A glass note that glides up into F5, under a soft click: the sound of moving on.
    name: ClassVar[str] = "navigate"
    title: ClassVar[str] = "Navigate"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "F5", 0.02, 64, "Wood"), (0.0, "F5", 0.2, 88, "Glass"), (0.0, "C6", 0.2, 56, "Glass"))
    LOUDNESS: ClassVar[float] = -27.0
    TAIL: ClassVar[float] = 0.35
    FADE: ClassVar[float] = 0.1
    SEED: ClassVar[int] = 107

    def strips(self) -> Dict[str, Strip]:
        return {
            "Wood": Strip(Palette.wood(decay=0.05), gain=-6.0, highpass=250.0),
            "Glass": Strip(Palette.glass(decay=0.3, bend=-2.0, bend_time=0.025), reverb=0.12, highpass=200.0),
        }

# Notifications: tonal and brighter, so that they are noticed, and each recognisable by its shape alone.

class Notification(Earcon):
    LOUDNESS: ClassVar[float] = -22.0
    TAIL: ClassVar[float] = 0.6
    FADE: ClassVar[float] = 0.2

    def strips(self) -> Dict[str, Strip]:
        return {
            "Bell": Strip(Palette.bell(decay=0.7), reverb=0.16, highpass=200.0),
            "Glass": Strip(Palette.glass(decay=0.5), gain=-3.0, reverb=0.2, highpass=200.0),
        }

class Notify(Notification):
    # One bright dyad, a fifth: neutral, neither rising nor falling.
    name: ClassVar[str] = "notify"
    title: ClassVar[str] = "Notify"
    NOTES: ClassVar[Tuple[Strike, ...]] = ((0.0, "F6", 0.3, 88, "Bell"), (0.018, "C7", 0.3, 70, "Glass"))
    SEED: ClassVar[int] = 108

class Success(Notification):
    # A quick rising arpeggio that comes to rest on the keynote.
    name: ClassVar[str] = "success"
    title: ClassVar[str] = "Success"
    NOTES: ClassVar[Tuple[Strike, ...]] = (
        (0.0, "A5", 0.1, 76, "Bell"),
        (0.07, "C6", 0.1, 82, "Bell"),
        (0.14, "F6", 0.35, 96, "Bell"),
        (0.14, "C7", 0.35, 58, "Glass"),
    )
    SEED: ClassVar[int] = 109

class Warning(Notification):
    # The same note twice: repetition asks for attention without saying something went wrong.
    name: ClassVar[str] = "warning"
    title: ClassVar[str] = "Warning"
    NOTES: ClassVar[Tuple[Strike, ...]] = (
        (0.0, "D6", 0.1, 92, "Bell"),
        (0.13, "D6", 0.3, 92, "Bell"),
        (0.13, "A6", 0.3, 54, "Glass"),
    )
    LOUDNESS: ClassVar[float] = -21.0
    SEED: ClassVar[int] = 110

class Error(Notification):
    # A falling minor third, in a lower and darker register than the other notifications.
    name: ClassVar[str] = "error"
    title: ClassVar[str] = "Error"
    NOTES: ClassVar[Tuple[Strike, ...]] = (
        (0.0, "Bb5", 0.1, 92, "Bell"),
        (0.0, "Bb4", 0.1, 70, "Glass"),
        (0.12, "G5", 0.35, 92, "Bell"),
        (0.12, "G4", 0.35, 74, "Glass"),
    )
    LOUDNESS: ClassVar[float] = -21.0
    SEED: ClassVar[int] = 111

    def strips(self) -> Dict[str, Strip]:
        return {
            "Bell": Strip(Palette.bell(decay=0.6), reverb=0.14, highpass=200.0, lowpass=6000.0),
            "Glass": Strip(Palette.glass(decay=0.5), gain=-2.0, reverb=0.16, highpass=150.0),
        }
