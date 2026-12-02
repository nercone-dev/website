# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.5.5"]
# ///
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from typing import ClassVar, Dict, List, Optional, Tuple

import numpy as np

from build import Builder
from engine.dsp import Buffer
from engine.effects import Loudness
from engine.midi import MIDIFile
from engine.mixer import Mixer
from engine.score import Song

@dataclass(frozen=True)
class Report:
    # Measurements of one rendered song, as used to balance the mixes (.docs/sounds.md).
    seconds: float
    loudness: float
    momentary: float
    peak: float
    correlation: float
    # Share of the energy in each band, by its (low, high) edges in Hz.
    bands: Dict[Tuple[float, float], float]
    # Share of the K-weighted energy (as loudness weighs it) that each track contributes on
    # its own, with its sends.
    tracks: Dict[str, float]

class Analyzer:
    BANDS: ClassVar[Tuple[Tuple[float, float], ...]] = ((0.0, 400.0), (400.0, 2500.0), (2500.0, 5000.0), (5000.0, 24000.0))

    def __init__(self, song: Song) -> None:
        self.song: Song = song

    @staticmethod
    def energy(samples: Buffer) -> float:
        return float(np.sum(np.square(samples, dtype=np.float64)))

    @staticmethod
    def band_shares(audio: Buffer, rate: int) -> Dict[Tuple[float, float], float]:
        spectrum = np.sum(np.abs(np.fft.rfft(audio, axis=-1)) ** 2, axis=0)
        frequencies = np.fft.rfftfreq(audio.shape[-1], 1.0 / rate)
        total = float(spectrum.sum())
        return {(low, high): float(spectrum[(frequencies >= low) & (frequencies < high)].sum()) / total for low, high in Analyzer.BANDS}

    @staticmethod
    def momentary(audio: Buffer, rate: int) -> float:
        # Maximum momentary loudness: the loudest 400 ms block (BS.1770 / EBU R 128).
        powers = Loudness.blocks(audio, rate)
        return -0.691 + 10.0 * math.log10(max(float(powers.max()), 1e-20))

    def solo(self, midi: MIDIFile, name: str) -> Buffer:
        # The track on its own, with its sends, before mastering.
        return Mixer(self.song.rate).mix(midi, self.song.strips(), self.song.master(), solo=(name,))

    def measure(self) -> Report:
        midi = self.song.compose()
        rate = self.song.rate
        audio = Mixer(rate).render(midi, self.song.strips(), self.song.master())
        energies = {track.name: float(Loudness.blocks(self.solo(midi, track.name), rate).sum()) for track in midi.tracks}
        total = sum(energies.values())
        left, right = audio[0], audio[1]
        correlation = float(np.sum(left * right) / math.sqrt(max(Analyzer.energy(left) * Analyzer.energy(right), 1e-30)))
        peak = float(np.abs(audio).max())
        return Report(
            seconds=audio.shape[-1] / rate,
            loudness=Loudness.integrated(audio, rate),
            momentary=Analyzer.momentary(audio, rate),
            peak=20.0 * math.log10(peak) if peak > 0 else -math.inf,
            correlation=correlation,
            bands=Analyzer.band_shares(audio, rate),
            tracks={name: energy / total for name, energy in energies.items()},
        )

    @staticmethod
    def show(name: str, report: Report) -> List[str]:
        lines = [
            f"{name}: {report.seconds:.2f} s, {report.loudness:.1f} LUFS integrated, {report.momentary:.1f} LUFS momentary max, peak {report.peak:.1f} dBFS, L/R correlation {report.correlation:.2f}",
            "  bands: " + ", ".join(f"{low:.0f}-{high:.0f} Hz {share:.0%}" for (low, high), share in report.bands.items()),
            "  tracks: " + ", ".join(f"{track} {share:.0%}" for track, share in sorted(report.tracks.items(), key=lambda item: -item[1])),
        ]
        return lines

    @classmethod
    def main(cls, arguments: Optional[List[str]] = None) -> None:
        parser = argparse.ArgumentParser(description="Measure the NecOS / nercone.dev sounds without writing any file.")
        parser.add_argument("songs", nargs="*", metavar="song", help="songs to measure, or directories of them (default: all)")
        options = parser.parse_args(arguments)
        try:
            selected = Builder.expand(options.songs)
        except KeyError as error:
            parser.error(f"unknown song: {error.args[0]}")
        for name in selected:
            print("\n".join(cls.show(name, cls(Builder.songs[name]()).measure())))

if __name__ == "__main__":
    Analyzer.main()
