from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, ClassVar, Tuple

import numpy as np
from numpy.typing import NDArray

from engine.midi import Pitch

# Audio samples, shaped (n,) for mono or (2, n) for stereo; float64 while synthesising,
# float32 once stored in mix buffers.
Buffer = NDArray[np.floating]

class Signal:
    # -60 dB expressed as a natural-log decay constant: exp(-DECAY60) == 0.001.
    DECAY60: ClassVar[float] = math.log(1000.0)
    # Pitch at which decay times and filter cutoffs are specified; other notes scale from here.
    MIDDLE_C: ClassVar[float] = Pitch.frequency(60)

    @staticmethod
    def seconds(count: int, rate: int) -> Buffer:
        return np.arange(count, dtype=np.float64) / rate

    @staticmethod
    def balance(position: float) -> Tuple[float, float]:
        # Constant-power pan law, position in [-1, 1], normalised so the centre is unity per side.
        angle = (min(max(position, -1.0), 1.0) + 1.0) * math.pi / 4.0
        return math.cos(angle) * math.sqrt(2.0), math.sin(angle) * math.sqrt(2.0)

    @staticmethod
    def pan(mono: Buffer, position: float) -> Buffer:
        left, right = Signal.balance(position)
        return np.stack((mono * left, mono * right))

    @staticmethod
    def fit(samples: Buffer, count: int) -> Buffer:
        if samples.shape[-1] >= count:
            return samples[..., :count]
        padding = [(0, 0)] * (samples.ndim - 1) + [(0, count - samples.shape[-1])]
        return np.pad(samples, padding)

    @staticmethod
    def lowpass(frequencies: Buffer, cutoff: float, poles: int = 2) -> Buffer:
        return 1.0 / np.sqrt(1.0 + (frequencies / cutoff) ** (2 * poles))

    @staticmethod
    def highpass(frequencies: Buffer, cutoff: float, poles: int = 2) -> Buffer:
        with np.errstate(divide="ignore"):
            ratio = np.where(frequencies > 0, cutoff / np.maximum(frequencies, 1e-9), np.inf)
        return 1.0 / np.sqrt(1.0 + ratio ** (2 * poles))

    @staticmethod
    def shelf(frequencies: Buffer, corner: float, gain_db: float, high: bool = True) -> Buffer:
        # Smooth first-order shelving magnitude, used for gentle tone shaping.
        ratio = (frequencies / corner) ** 2
        weight = ratio / (1.0 + ratio) if high else 1.0 / (1.0 + ratio)
        return 10.0 ** (gain_db * weight / 20.0)

    @staticmethod
    def filter(samples: Buffer, rate: int, response: Callable[[Buffer], Buffer], padding: int = 4096, taps: int = 1 << 16, circular: bool = False) -> Buffer:
        # Zero-phase filtering with the given magnitude response. Short signals are filtered
        # in one FFT (padding keeps the circular convolution from wrapping the tail onto the
        # head). Long ones would need a song-length FFT, so they are convolved block by block
        # with a windowed, centred FIR sampled from the same response (bounded memory).
        # circular=True treats the samples as one period of a repeating signal (a seamless
        # loop): one FFT of exactly that length, so the filter wraps the end onto the start.
        count = samples.shape[-1]
        if circular:
            spectrum = np.fft.rfft(samples, axis=-1)
            spectrum *= response(np.fft.rfftfreq(count, 1.0 / rate))
            return np.fft.irfft(spectrum, n=count, axis=-1)
        if count <= taps * 16:
            size = 1 << (count + padding - 1).bit_length()
            spectrum = np.fft.rfft(samples, n=size, axis=-1)
            spectrum *= response(np.fft.rfftfreq(size, 1.0 / rate))
            return np.fft.irfft(spectrum, n=size, axis=-1)[..., :count]
        kernel = np.fft.irfft(response(np.fft.rfftfreq(taps, 1.0 / rate)), n=taps)
        kernel = np.roll(kernel, taps // 2) * np.hanning(taps)
        shaped = np.atleast_2d(samples)
        filtered = Signal.convolve(shaped, np.broadcast_to(kernel, (shaped.shape[0], taps)))
        filtered = filtered[:, taps // 2:taps // 2 + count]
        return filtered.reshape(samples.shape)

    @staticmethod
    def convolve(samples: Buffer, impulse: Buffer, block: int = 1 << 16) -> Buffer:
        # Overlap-add convolution of (channels, n) with (channels, m), block by block so the
        # memory use stays bounded for long songs.
        channels, count = samples.shape
        length = impulse.shape[-1]
        size = 1 << (block + length - 1).bit_length()
        block = size - length + 1
        kernel = np.fft.rfft(impulse, n=size, axis=-1)
        output = np.zeros((channels, count + length - 1), dtype=np.float32)
        for start in range(0, count, block):
            chunk = samples[:, start:start + block]
            if not np.any(chunk):
                continue
            result = np.fft.irfft(np.fft.rfft(chunk, n=size, axis=-1) * kernel, n=size, axis=-1)
            end = min(start + size, output.shape[-1])
            output[:, start:end] += result[:, :end - start]
        return output

    @staticmethod
    def fold(samples: Buffer, period: int) -> Buffer:
        # One period of a loop as it sounds once it has repeated for a while: everything that
        # rings past the end (reverb, echoes, held notes) is added back onto the start.
        if period <= 0:
            raise ValueError(f"The period must be positive: {period}")
        folded = np.array(samples[..., :period], copy=True)
        for start in range(period, samples.shape[-1], period):
            segment = samples[..., start:start + period]
            folded[..., :segment.shape[-1]] += segment
        return folded

    @staticmethod
    def saturate(samples: Buffer, drive: float) -> Buffer:
        if drive <= 0:
            return samples
        return np.tanh(samples * drive) / math.tanh(drive)

    @staticmethod
    def noise(count: int, seed: int, channels: int = 1) -> Buffer:
        generator = np.random.default_rng(seed)
        samples = generator.standard_normal((channels, count))
        return samples[0] if channels == 1 else samples

    @staticmethod
    def seed(*values: float) -> int:
        # Deterministic seed from note parameters, so every build is bit-identical.
        return int(sum((index + 1) * 1_000_003 * round(value * 1000) for index, value in enumerate(values)) % (2 ** 32))

@dataclass(frozen=True)
class Envelope:
    attack: float = 0.005
    decay: float = 0.5
    sustain: float = 1.0
    release: float = 0.3
    # Attack shape: 1.0 is a linear ramp, larger values start slower (exponent of a raised cosine).
    curve: float = 1.0

    def render(self, held: float, rate: int) -> Buffer:
        held_count = max(int(round(held * rate)), 1)
        release_count = max(int(round(self.release * rate)), 1)
        time = Signal.seconds(held_count, rate)
        attack = np.ones(held_count)
        if self.attack > 0:
            phase = np.clip(time / self.attack, 0.0, 1.0)
            attack = (0.5 - 0.5 * np.cos(math.pi * phase)) ** self.curve
        after = np.maximum(time - self.attack, 0.0)
        body = self.sustain + (1.0 - self.sustain) * np.exp(-after * Signal.DECAY60 / max(self.decay, 1e-6))
        level = attack * body
        tail = level[-1] * np.exp(-Signal.seconds(release_count, rate) * Signal.DECAY60 / max(self.release, 1e-6))
        return np.concatenate((level, tail))
