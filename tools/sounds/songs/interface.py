from __future__ import annotations

from typing import ClassVar

from engine.midi import KeySignature
from engine.score import Song

class Interface(Song):
    # Base of the NecOS user-interface sounds (public/static/assets/sounds/user-interface).
    #
    # They are one family with Zerc, the startup sound: the same tempo (120 BPM, so a beat is
    # 0.5 s), the same key (F major), Zerc's motif in the ringtone and the voices of the
    # shared Palette. Pleasant sounds use the notes of Zerc's F6/9 chord (F G A C D).
    # Warnings use only G, D and A: still from that chord, but stacked in fourths, a
    # suspended sound that is neither happy nor sad.
    #
    # Every sound is built in layers, never as one bare tone: a core that carries the notes,
    # something brighter on top, a bloom or pad under it and a sub. Each layer is audible
    # (none takes much more than half of the energy).
    directory: ClassVar[str] = "user-interface"
    tempo: ClassVar[float] = 120.0
    key: ClassVar[KeySignature] = KeySignature(-1, False)
