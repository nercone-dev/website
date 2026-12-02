from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar, Dict, Tuple

import numpy as np

from engine.dsp import Buffer, Signal
from engine.instruments import Instrument

@dataclass(frozen=True)
class Kick(Instrument):
    start: float = 160.0
    end: float = 48.0
    sweep: float = 0.035
    decay: float = 0.45
    click: float = 0.35
    drive: float = 1.5

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        count = int(self.decay * 1.2 * rate)
        time = Signal.seconds(count, rate)
        frequency = self.end + (self.start - self.end) * np.exp(-time / self.sweep)
        body = np.sin(2 * math.pi * np.cumsum(frequency) / rate)
        body *= np.exp(-time * Signal.DECAY60 / self.decay) * np.clip(time / 0.0015, 0, 1)
        click = Signal.noise(count, Signal.seed(pitch, 11)) * np.exp(-time / 0.0025)
        click = Signal.filter(click, rate, lambda f: Signal.highpass(f, 1500.0, 1) * Signal.lowpass(f, 7000.0, 2))
        mono = Signal.saturate(body + self.click * click, self.drive) * velocity
        return Signal.pan(mono, 0.0) / math.sqrt(2.0)

@dataclass(frozen=True)
class Snare(Instrument):
    tone: float = 185.0
    tone_decay: float = 0.12
    noise_decay: float = 0.22
    snap: float = 0.8

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        count = int(max(self.tone_decay, self.noise_decay) * 1.2 * rate)
        time = Signal.seconds(count, rate)
        bend = 1.0 + 0.25 * np.exp(-time / 0.01)
        body = (np.sin(2 * math.pi * np.cumsum(self.tone * bend) / rate) + 0.5 * np.sin(2 * math.pi * np.cumsum(self.tone * 1.78 * bend) / rate))
        body *= np.exp(-time * Signal.DECAY60 / self.tone_decay)
        noise = Signal.noise(count, Signal.seed(pitch, 13), channels=2)
        noise = Signal.filter(noise, rate, lambda f: Signal.highpass(f, 1200.0, 2) * Signal.lowpass(f, 10000.0, 1))
        noise *= np.exp(-time * Signal.DECAY60 / self.noise_decay)
        stereo = Signal.pan(body * 0.6, 0.0) / math.sqrt(2.0) + self.snap * noise * (0.7 + 0.3 * velocity)
        return stereo * velocity * np.clip(time / 0.0008, 0, 1)

class Clap(Instrument):
    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        # Long enough for the last burst's 70 ms tail to fall below -60 dB.
        count = int(0.6 * rate)
        time = Signal.seconds(count, rate)
        envelope = np.zeros(count)
        for burst in (0.0, 0.009, 0.019, 0.031):
            shifted = np.maximum(time - burst, 0.0)
            envelope = np.maximum(envelope, np.where(time >= burst, np.exp(-shifted / (0.008 if burst < 0.03 else 0.07)), 0.0))
        noise = Signal.noise(count, Signal.seed(pitch, 17), channels=2)
        noise = Signal.filter(noise, rate, lambda f: Signal.highpass(f, 900.0, 2) * Signal.lowpass(f, 5500.0, 2))
        return noise * envelope * velocity

@dataclass(frozen=True)
class Metal(Instrument):
    # Hi-hats and cymbals: a cluster of inharmonic square waves (as in classic analogue drum
    # machines) mixed with noise, high-passed, with a decay chosen per instance.
    FREQUENCIES: ClassVar[Tuple[float, ...]] = (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)

    decay: float = 0.06
    highpass: float = 7000.0
    noise: float = 0.6
    tone: float = 1.0

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        count = int(self.decay * 1.1 * rate)
        time = Signal.seconds(count, rate)
        metal = np.zeros(count)
        for frequency in Metal.FREQUENCIES:
            # Band-limited square wave: odd harmonics below 0.45 x the sample rate only.
            base = frequency * self.tone
            for harmonic in range(1, int(rate * 0.45 / base) + 1, 2):
                metal += 4.0 / (math.pi * harmonic) * np.sin(harmonic * (2 * math.pi * base * time + frequency))
        stereo = np.stack((metal, np.roll(metal, 7))) * 0.15 + self.noise * Signal.noise(count, Signal.seed(pitch, 19, self.decay), channels=2)
        stereo = Signal.filter(stereo, rate, lambda f: Signal.highpass(f, self.highpass, 3) * Signal.lowpass(f, 16000.0, 1))
        envelope = np.exp(-time * Signal.DECAY60 / self.decay) * np.clip(time / 0.0005, 0, 1)
        return stereo * envelope * velocity

@dataclass(frozen=True)
class Tom(Instrument):
    frequency: float = 110.0
    decay: float = 0.4

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        count = int(self.decay * 1.1 * rate)
        time = Signal.seconds(count, rate)
        frequency = self.frequency * (1.0 + 0.5 * np.exp(-time / 0.02))
        body = np.sin(2 * math.pi * np.cumsum(frequency) / rate) * np.exp(-time * Signal.DECAY60 / self.decay)
        return Signal.pan(body * velocity, 0.0) / math.sqrt(2.0)

@dataclass(frozen=True)
class DrumKit(Instrument):
    # Maps General MIDI percussion keys to drum voices.
    pieces: Dict[int, Instrument]

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        if pitch not in self.pieces:
            raise KeyError(f"No drum voice on key {pitch}")
        return self.pieces[pitch].render(pitch, velocity, duration, rate)
