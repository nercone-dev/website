from __future__ import annotations

import math
from dataclasses import dataclass
from typing import ClassVar, List, Tuple

import numpy as np

from engine.dsp import Buffer, Envelope, Signal
from engine.midi import Pitch

class Instrument:
    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        raise NotImplementedError()

@dataclass(frozen=True)
class Analog(Instrument):
    STEP: ClassVar[int] = 32

    waveform: str = "saw"
    voices: int = 1
    detune: float = 0.0
    width: float = 0.0
    amplitude: Envelope = Envelope(0.01, 0.5, 0.8, 0.3)
    cutoff: float = 2000.0
    keytrack: float = 0.5
    contour: Envelope = Envelope(0.01, 0.5, 0.0, 0.3)
    amount: float = 0.0
    velocity_amount: float = 1.0
    poles: int = 2
    resonance: float = 0.0
    vibrato_rate: float = 5.0
    vibrato_depth: float = 0.0
    vibrato_delay: float = 0.3
    sub: float = 0.0
    drift: float = 0.0
    seed: int = 0
    bend: float = 0.0
    bend_time: float = 0.02

    def weights(self, count: int) -> Buffer:
        harmonics = np.arange(1, count + 1, dtype=np.float64)
        if self.waveform == "saw":
            return 1.0 / harmonics
        if self.waveform == "square":
            return np.where(harmonics % 2 == 1, 1.0 / harmonics, 0.0)
        if self.waveform == "triangle":
            signs = np.where((harmonics - 1) // 2 % 2 == 0, 1.0, -1.0)
            return np.where(harmonics % 2 == 1, signs / harmonics ** 2, 0.0)
        if self.waveform == "sine":
            return np.where(harmonics == 1, 1.0, 0.0)
        raise ValueError(f"Unknown waveform: {self.waveform!r}")

    def positions(self) -> List[float]:
        if self.voices == 1:
            return [0.0]
        return [voice / (self.voices - 1) * 2.0 - 1.0 for voice in range(self.voices)]

    def phases(self, pitch: int, time: Buffer, rate: int) -> Buffer:
        frequency = Pitch.frequency(pitch)
        count = time.shape[-1]
        generator = np.random.default_rng(Signal.seed(pitch, self.seed, 3))
        vibrato_ramp = np.clip((time - self.vibrato_delay) / 0.4, 0.0, 1.0) if self.vibrato_depth > 0 else None
        phases = np.empty((self.voices, count))
        for voice, position in enumerate(self.positions()):
            cents = position * self.detune + generator.uniform(-1, 1) * self.drift
            instantaneous = np.full(count, frequency * 2.0 ** (cents / 1200.0))
            if vibrato_ramp is not None:
                vibrato_phase = generator.uniform(0, 2 * math.pi)
                instantaneous *= 2.0 ** (self.vibrato_depth / 1200.0 * vibrato_ramp * np.sin(2 * math.pi * self.vibrato_rate * time + vibrato_phase))
            if self.bend != 0.0:
                instantaneous *= 2.0 ** (self.bend * np.exp(-time / max(self.bend_time, 1e-6)) / 12.0)
            phases[voice] = 2 * math.pi * np.cumsum(instantaneous) / rate + generator.uniform(0, 2 * math.pi)
        return phases

    def cutoffs(self, frequency: float, velocity: float, duration: float, rate: int, count: int) -> Tuple[Buffer, Buffer]:
        control_time = Signal.seconds(count, rate)[::Analog.STEP]
        contour = Signal.fit(self.contour.render(duration, rate)[::Analog.STEP], control_time.shape[-1])
        tracked = self.cutoff * (frequency / Signal.MIDDLE_C) ** self.keytrack
        opening = self.amount * (1.0 - self.velocity_amount + self.velocity_amount * velocity)
        return control_time, np.minimum(tracked * 2.0 ** (opening * contour), rate * 0.45)

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        frequency = Pitch.frequency(pitch)
        level = self.amplitude.render(duration, rate) * velocity
        count = level.shape[-1]
        time = Signal.seconds(count, rate)
        control_time, cutoff = self.cutoffs(frequency, velocity, duration, rate, count)

        highest = frequency * 2.0 ** (max(self.bend, 0.0) / 12.0)
        harmonic_limit = max(int(min(rate * 0.45, float(cutoff.max()) * 6.0) // highest), 1)
        weights = self.weights(harmonic_limit)

        phases = self.phases(pitch, time, rate)
        cosine2 = 2.0 * np.cos(phases)
        previous = np.zeros((self.voices, count))
        current = np.sin(phases)
        voices = np.zeros((self.voices, count))
        for harmonic in range(1, harmonic_limit + 1):
            weight = weights[harmonic - 1]
            if weight != 0.0:
                ratio = harmonic * frequency / cutoff
                gain = 1.0 / np.sqrt(1.0 + ratio ** (2 * self.poles))
                if self.resonance > 0:
                    gain = gain * (1.0 + self.resonance * np.exp(-(np.log2(ratio) ** 2) / 0.02))
                voices += (weight * np.interp(time, control_time, gain)) * current
            previous, current = current, cosine2 * current - previous
        if self.sub > 0:
            voices += self.sub * np.sin(phases / 2.0)
        output = np.zeros((2, count))
        for voice, position in enumerate(self.positions()):
            output += Signal.pan(voices[voice], position * self.width) / math.sqrt(self.voices)
        return output * level

@dataclass(frozen=True)
class Sweep(Instrument):
    low: float = 300.0
    high: float = 9000.0
    rising: bool = True
    width: float = 1.2

    def render(self, pitch: int, velocity: float, duration: float, rate: int) -> Buffer:
        count = int(duration * rate)
        noise = Signal.noise(count + 2048, Signal.seed(pitch, 23, duration), channels=2)
        frame, hop = 2048, 512
        window = np.hanning(frame)
        output = np.zeros((2, count + frame))
        frequencies = np.fft.rfftfreq(frame, 1.0 / rate)
        for start in range(0, count, hop):
            progress = start / max(count - 1, 1)
            position = progress if self.rising else 1.0 - progress
            centre = self.low * (self.high / self.low) ** position
            response = np.exp(-(np.log2(np.maximum(frequencies, 1.0) / centre) ** 2) / (2 * self.width ** 2))
            block = np.fft.irfft(np.fft.rfft(noise[:, start:start + frame] * window, axis=-1) * response, n=frame, axis=-1)
            output[:, start:start + frame] += block * window
        output = output[:, :count]
        progress = np.linspace(0.0, 1.0, count)
        level = progress ** 2 if self.rising else (1.0 - progress) ** 1.5
        fade = min(int(0.01 * rate), count)
        level[count - fade:] *= np.linspace(1.0, 0.0, fade)
        return output * level * velocity * 0.5
