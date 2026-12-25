from __future__ import annotations

from typing import ClassVar, Dict, List, Tuple

from engine.drums import Kick, Snare
from engine.dsp import Envelope
from engine.effects import Limiter
from engine.instruments import Analog, Sweep
from engine.midi import Controller, KeySignature, MIDIFile, Percussion
from engine.mixer import Ducking, Master, Strip
from engine.score import Part, Song
from groove import Groove, Hit
from palette import Palette

Phrase = Tuple[Tuple[float, str, float], ...]
Bars = Tuple[int, int]
Voicing = Tuple[str, Tuple[str, ...]]

class Millennium(Song):
    # The melody and the form are a transcription of a hummed recording; .docs/sounds.md tells how it was read.
    name: ClassVar[str] = "millennium"
    title: ClassVar[str] = "Millennium"
    tempo: ClassVar[float] = 96.0
    key: ClassVar[KeySignature] = KeySignature(-5, True)

    # (bar, ((beat in the bar, pitch as hummed, length in beats), ...))
    MELODY: ClassVar[Tuple[Tuple[int, Phrase], ...]] = (
        (1, ((2.5, "Eb3", 0.5), (3, "Bb2", 0.5), (3.5, "F3", 2.25),)),
        (2, ((2, "Eb3", 1), (3, "Db3", 0.5), (3.5, "Ab2", 2),)),
        (3, ((2, "Bb2", 1), (3, "Db3", 1),)),
        (4, ((0, "Eb3", 2), (2.5, "Db3", 0.5), (3, "F3", 0.5), (3.5, "Db3", 0.5),)),
        (5, ((0, "Ab3", 2), (3, "Ab2", 0.5), (3.5, "Db3", 0.5),)),
        (6, ((0, "Eb3", 2), (2.25, "Db3", 0.25), (2.5, "Eb3", 0.25), (2.75, "F3", 0.5), (3.25, "Ab3", 0.5), (3.75, "Eb3", 0.25),)),
        (7, ((0, "F3", 0.5), (0.5, "Db3", 0.25), (0.75, "Eb3", 1.25), (2.75, "Db3", 0.25), (3, "F3", 0.75), (3.75, "Db3", 0.25),)),
        (8, ((0, "Ab2", 2), (3, "Db3", 1),)),
        (9, ((0, "Eb3", 4),)),
        (10, ((2.5, "Ab3", 0.25), (2.75, "F3", 0.5), (3.25, "Eb3", 0.25), (3.5, "Bb2", 0.25), (3.75, "Db3", 0.5),)),
        (11, ((0.25, "Ab2", 0.25), (0.5, "Ab3", 0.25), (0.75, "F3", 0.5), (1.25, "Eb3", 0.25), (1.5, "Db3", 0.75), (2.5, "Db3", 0.5), (3, "Eb3", 0.25), (3.25, "F3", 0.5), (3.75, "Db3", 0.25),)),
        (12, ((0, "Ab2", 1), (1.5, "Ab2", 1.5), (3, "Bb2", 0.5), (3.5, "Db3", 0.5),)),
        (13, ((0, "Eb3", 2), (2.25, "Bb2", 0.25), (2.5, "Eb3", 0.25), (2.75, "F3", 0.5), (3.25, "Db3", 0.25), (3.5, "Bb2", 0.5),)),
        (14, ((0, "Ab2", 1.75), (2, "Bb2", 1), (3, "Db3", 1),)),
        (15, ((0, "Eb3", 1.5), (2, "Eb3", 0.25), (2.25, "Db3", 0.25), (2.5, "Ab3", 0.25), (2.75, "F3", 0.5), (3.25, "Eb3", 1.25),)),
        (16, ((0.5, "F3", 1), (1.75, "Db3", 0.5), (2.25, "F3", 0.5), (2.75, "Db3", 0.25), (3, "Bb2", 0.25), (3.25, "Ab2", 2.75),)),
        (17, ((2.25, "Ab2", 0.25), (2.5, "Db3", 0.25), (2.75, "Eb3", 0.25), (3, "F3", 0.5), (3.5, "Ab3", 0.5),)),
        (18, ((0, "Eb3", 0.5), (0.5, "F3", 1), (2, "Bb2", 1), (3, "F3", 1),)),
        (19, ((0, "Ab3", 3),)),
        (20, ((0, "F3", 2), (2, "Eb3", 1), (3, "F3", 1),)),
        (21, ((0, "Ab3", 2.5),)),
        (22, ((1, "Bb3", 1), (2, "Ab3", 1), (3, "F3", 1),)),
        (23, ((0, "Eb3", 2.5), (3, "F3", 1),)),
        (24, ((0, "Ab3", 2.5), (3, "F3", 0.5), (3.5, "Ab3", 0.5),)),
        (25, ((0, "Db3", 2), (2, "Eb3", 1.5),)),
        (26, ((0, "Ab3", 1.5), (2.5, "Bb2", 0.5), (3, "Db3", 0.5), (3.5, "Eb3", 0.5),)),
        (27, ((0, "Eb3", 0.25), (0.25, "Bb2", 0.25), (0.5, "Ab3", 0.25), (0.75, "F3", 0.5), (1.25, "Eb3", 0.75), (2, "Eb3", 0.5), (2.5, "Db3", 0.5), (3, "Eb3", 0.25), (3.25, "F3", 0.25), (3.5, "Eb3", 0.25), (3.75, "Bb2", 0.25),)),
        (28, ((0, "Ab2", 1.5), (2, "Bb2", 1), (3, "Db3", 1),)),
        (29, ((0, "Eb3", 3.5),)),
        (30, ((0, "F3", 2), (2, "Ab3", 1), (3, "Bb3", 1),)),
        (31, ((0, "Ab3", 3), (3, "Bb3", 1),)),
        (32, ((0, "Db4", 1), (1, "Bb3", 0.25), (1.25, "Db4", 0.5), (1.75, "Ab3", 1), (3, "F3", 0.5), (3.5, "Ab3", 0.5),)),
        (33, ((0, "Eb3", 1.5), (1.5, "F3", 2.5),)),
        (34, ((1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (35, ((0, "Eb3", 2), (2, "F3", 1.5),)),
        (36, ((0, "Eb3", 1), (1, "Db3", 2.5), (3.5, "Ab2", 1),)),
        (37, ((0.5, "F2", 1.5), (2, "Ab2", 1), (3, "Bb2", 0.5), (3.5, "F3", 0.5),)),
        (38, ((0, "Ab3", 1), (2, "F3", 1), (3, "Eb3", 0.5), (3.5, "F3", 0.25), (3.75, "Db3", 0.25),)),
        (39, ((0, "Ab2", 2), (2.5, "F2", 0.5), (3, "Ab2", 0.5), (3.5, "Bb2", 0.5),)),
        (40, ((0, "Db3", 1), (1, "Eb3", 0.5), (1.5, "F3", 0.5), (2, "Eb3", 0.5), (2.5, "Db3", 0.5), (3, "F2", 1),)),
        (41, ((0, "Ab2", 1), (1, "Bb2", 2),)),
        (42, ((0, "Db3", 1), (1, "Eb3", 1), (2, "F3", 1.5),)),
        (43, ((0, "F3", 0.25), (0.25, "Db3", 0.25), (0.5, "Ab3", 0.25), (0.75, "F3", 0.25), (1, "Eb3", 1.5), (2.5, "Db3", 0.5), (3, "Eb3", 0.25), (3.25, "F3", 0.25), (3.5, "Db3", 0.5),)),
        (44, ((0, "Ab2", 1), (1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (45, ((0, "F3", 2), (2.5, "Db3", 0.5), (3, "Eb3", 0.5), (3.5, "F3", 0.25), (3.75, "Db3", 0.25),)),
        (46, ((0, "Ab2", 1.5), (2, "Db3", 0.5), (2.5, "Bb2", 0.5), (3, "Eb3", 1),)),
        (47, ((0, "F3", 3.5),)),
        (48, ((0, "Ab3", 1), (1, "Bb3", 1), (2, "Ab3", 1), (3, "Eb3", 1),)),
        (49, ((0, "F3", 3),)),
        (50, ((0, "Ab3", 2.5), (3, "Bb2", 1),)),
        (51, ((0, "Db3", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Eb3", 1),)),
        (52, ((0, "Ab2", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Bb3", 1),)),
        (53, ((0, "Ab2", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Db3", 1),)),
        (54, ((0, "Eb3", 1), (1, "Db3", 1), (2, "Eb3", 0.5), (2.5, "F3", 1),)),
        (55, ((0, "Ab2", 1), (1, "Ab3", 1), (2, "Eb3", 0.5), (2.5, "F3", 0.5), (3, "Eb3", 1),)),
        (56, ((0, "Ab2", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Bb3", 1),)),
        (57, ((0, "Ab2", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Eb3", 1),)),
        (58, ((0, "F3", 1.5), (2, "Ab3", 1.5),)),
        (59, ((0, "F3", 0.25), (0.25, "Db3", 0.25), (0.5, "Ab3", 0.25), (0.75, "F3", 0.5), (1.25, "Eb3", 1), (2.5, "Db3", 0.5), (3, "Eb3", 0.25), (3.25, "F3", 0.25), (3.5, "Eb3", 0.25), (3.75, "Db3", 0.25),)),
        (60, ((0, "Ab2", 2), (3, "Db3", 1),)),
        (61, ((0, "Eb3", 2.5), (3, "Eb3", 0.25), (3.25, "F3", 0.25), (3.5, "Eb3", 0.25), (3.75, "Bb2", 0.25),)),
        (62, ((0, "Ab3", 1), (1, "Bb3", 1), (2, "Ab3", 1), (3, "F3", 1),)),
        (63, ((0, "Eb3", 2), (2, "F3", 1.5),)),
        (64, ((0, "Eb3", 1), (1, "F3", 1), (2, "Ab3", 1), (3, "Bb3", 1),)),
        (65, ((0, "Ab3", 3.5), (3.5, "Bb3", 0.75),)),
        (66, ((1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (67, ((0, "F3", 3.5),)),
        (68, ((0, "Eb3", 1), (1, "Db3", 1), (2, "Eb3", 1), (3, "F3", 1),)),
        (69, ((0, "Ab2", 2.5), (2.5, "Bb2", 1.5),)),
        (70, ((0, "Db3", 1), (1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (71, ((0, "Eb3", 2), (2, "F3", 1.5),)),
        (72, ((0, "Ab3", 1), (1, "Bb3", 1), (2, "Ab3", 1), (3, "Eb3", 1),)),
        (73, ((0, "F3", 3.5),)),
        (74, ((0, "Ab3", 1), (1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (75, ((0, "Ab3", 0.5), (0.5, "Bb3", 3),)),
        (76, ((0, "F3", 0.5), (0.5, "Ab3", 3),)),
        (77, ((0, "F3", 3),)),
        (78, ((0, "Eb3", 1), (1, "Db3", 1), (2, "Eb3", 0.5), (2.5, "F3", 0.5), (3, "Eb3", 0.5), (3.5, "Db3", 0.5),)),
        (79, ((0, "Ab2", 2), (3.5, "Db3", 0.5),)),
        (80, ((0, "Bb2", 4),)),
        (81, ((0, "Db3", 4),)),
        (82, ((0, "Eb3", 3),)),
        (83, ((0, "F3", 1), (1, "Ab3", 1), (2, "Bb3", 2),)),
        (84, ((0, "Ab3", 1), (1, "F3", 1), (2, "Eb3", 1.5),)),
        (85, ((0, "Eb3", 1), (1, "F3", 1), (2, "Ab2", 2),)),
        (86, ((0, "Ab2", 1), (1, "Bb2", 1), (2, "F3", 1.5),)),
        (87, ((0, "Eb3", 0.5), (0.5, "F3", 0.5), (1, "Eb3", 0.5), (1.5, "Db3", 0.5), (2, "Eb3", 0.5), (2.5, "F3", 0.5), (3, "Ab3", 1),)),
        (88, ((0, "Eb3", 0.5), (0.5, "F3", 0.5), (1, "Eb3", 0.5), (1.5, "Db3", 0.5), (2, "Eb3", 0.5), (2.5, "Bb2", 0.5), (3, "Ab2", 1),)),
        (89, ((0, "Bb2", 3.5),)),
        (90, ((0, "Db3", 1), (1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (91, ((0, "Bb3", 1), (1, "Ab3", 1), (2, "F3", 1.5), (3.5, "Eb3", 0.5),)),
        (92, ((0, "F3", 0.5), (0.5, "Ab3", 0.5), (1, "F3", 0.5), (1.5, "Eb3", 0.5), (2, "Ab2", 2),)),
        (93, ((0, "Bb2", 1), (1, "Db3", 1), (2, "Eb3", 1), (3, "F3", 1),)),
        (94, ((0, "Ab3", 1), (1, "F3", 1), (2, "Eb3", 1), (3, "F3", 0.75), (3.75, "Ab3", 0.25),)),
        (95, ((0, "Eb3", 2.5), (3, "F3", 1),)),
        (96, ((0, "Bb2", 0.5), (0.5, "Db3", 2), (3, "F3", 1),)),
        (97, ((0, "Ab3", 3.5),)),
        (98, ((0, "Bb3", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Eb3", 1),)),
        (99, ((0, "F3", 4),)),
        (100, ((0, "Eb3", 1.5), (2, "Ab3", 0.25), (2.25, "F3", 0.75), (3, "Ab3", 1),)),
        (101, ((0, "Db3", 3.75),)),
        (102, ((1, "Db3", 2), (3, "Eb3", 0.5), (3.5, "F3", 0.5),)),
        (103, ((0, "Bb2", 3.5),)),
        (104, ((1, "Ab2", 1), (2, "Bb2", 1), (3, "Db3", 1),)),
        (105, ((0, "Eb3", 3.75),)),
        (106, ((0, "Ab3", 2), (2, "F3", 0.5), (2.5, "Ab3", 0.5), (3, "Bb3", 1),)),
        (107, ((0, "Bb2", 0.5), (0.5, "Db3", 3),)),
        (108, ((0, "F3", 3), (3, "F3", 0.5), (3.5, "Ab3", 0.5),)),
        (109, ((0, "Ab3", 3.5),)),
        (110, ((0, "F3", 1), (1, "Eb3", 1), (2, "F3", 1), (3, "Ab3", 1),)),
        (111, ((0, "F3", 1), (1, "Eb3", 1), (2, "F3", 1), (3, "Ab3", 1),)),
        (112, ((0, "F3", 1), (1, "Eb3", 1), (2, "F3", 1), (3, "Bb3", 1),)),
        (113, ((0, "Ab3", 1), (1, "Db3", 1), (2, "Bb2", 1), (3, "Db3", 1),)),
        (114, ((0, "F3", 1), (1, "Ab3", 1), (2, "F3", 1), (3, "Eb3", 1),)),
        (115, ((0, "F3", 4),)),
        (116, ((0, "Ab3", 3.5),)),
        (117, ((0, "Bb3", 4.5),)),
        (119, ((0, "Ab2", 1), (1, "Db3", 1), (2, "Ab3", 1), (3, "Bb3", 0.5), (3.5, "Ab3", 0.5),)),
        (120, ((0, "F3", 4),)),
        (121, ((1, "F3", 1), (2, "Eb3", 1), (3, "Bb2", 0.5), (3.5, "Db3", 0.5),)),
        (122, ((0, "Eb3", 0.5), (0.5, "F3", 0.5), (1, "Ab2", 2.5),)),
        (123, ((0, "Db3", 3), (3, "Ab3", 1),)),
        (124, ((0, "Eb3", 2.5),)),
        (125, ((0, "F3", 1), (1, "Ab3", 1), (2, "Bb2", 1), (3, "Db3", 1),)),
        (126, ((0, "Ab2", 3.5),)),
        (127, ((1, "Db3", 1), (2, "Eb3", 1), (3, "Ab3", 1),)),
        (128, ((0, "Bb3", 3.5),)),
        (129, ((2, "Bb2", 1), (3, "Bb3", 1),)),
        (130, ((0, "Ab3", 1), (1, "F3", 2.5),)),
        (131, ((1, "Bb2", 1), (2, "Db3", 1), (3, "Ab3", 1),)),
        (132, ((0, "Bb3", 4),)),
        (133, ((2, "Db3", 1), (3, "Bb3", 1),)),
        (134, ((0, "Ab3", 3.5),)),
        (135, ((1, "Db3", 2), (3, "Bb3", 1),)),
        (136, ((0, "Db4", 1), (1, "Db3", 2.5),)),
        (137, ((0, "Db3", 1), (1, "Eb3", 1), (2, "F3", 1), (3, "Ab3", 1),)),
        (138, ((0, "F3", 2),)),
        (139, ((0, "Ab3", 1), (1, "F3", 1), (2, "Ab3", 1), (3, "Bb3", 1),)),
        (140, ((0, "Bb2", 2),)),
        (141, ((0, "Ab2", 1), (1, "Bb2", 1), (2, "Eb3", 1), (3, "Ab3", 1),)),
        (142, ((0, "F3", 1), (1, "Eb3", 1.5), (3, "Ab3", 1),)),
        (143, ((0, "F3", 1), (1, "Eb3", 1), (2, "F3", 1), (3, "Bb3", 1),)),
        (144, ((0, "Ab2", 1), (1, "Db3", 1.5), (3, "Ab3", 1),)),
        (145, ((0, "Bb3", 1), (1, "Ab3", 1), (2, "F3", 0.5), (2.5, "Ab3", 0.5), (3, "F3", 1),)),
        (146, ((0, "Eb3", 1), (1, "F3", 1), (2, "Ab3", 1.5),)),
        (147, ((0, "Eb3", 0.5), (0.5, "Db3", 0.5), (1, "Eb3", 0.5), (1.5, "F3", 0.5), (2, "Ab3", 1), (3, "Bb3", 1),)),
        (148, ((0, "Ab3", 0.5), (0.5, "F3", 0.5), (1, "Eb3", 0.5), (1.5, "F3", 0.5), (2, "Db3", 1), (3, "Db3", 1),)),
        (149, ((0, "Ab2", 0.5), (0.5, "Db3", 0.5), (1, "Eb3", 0.5), (1.5, "F3", 0.5), (2, "Ab3", 1), (3, "F3", 1),)),
        (150, ((0, "Eb3", 1.5), (1.5, "F3", 0.5), (2, "Db3", 1), (3.5, "F2", 0.5),)),
        (151, ((0, "Db3", 0.5), (0.5, "Eb3", 0.5), (1, "F3", 0.5), (1.5, "Ab3", 0.5), (2, "F3", 1), (3, "Eb3", 1),)),
        (152, ((0, "Ab2", 1), (1, "Eb3", 1), (2, "F3", 1), (3, "Ab3", 1),)),
        (153, ((0, "Bb3", 0.5), (0.5, "Ab3", 0.5), (1, "F3", 0.5), (1.5, "Eb3", 0.5), (2, "F3", 1), (3, "Eb3", 0.5), (3.5, "Db3", 0.5),)),
        (154, ((0, "Ab2", 0.5), (0.5, "Eb3", 0.5), (1, "F3", 0.5), (1.5, "Ab3", 0.5), (2, "F3", 1), (3, "Eb3", 0.5), (3.5, "Db3", 0.5),)),
        (155, ((0, "Ab2", 0.5), (0.5, "Db3", 0.5), (1, "F3", 0.5), (1.5, "Ab3", 0.5), (2, "F3", 1), (3, "Eb3", 0.5), (3.5, "Db3", 0.5),)),
        (156, ((0, "Eb3", 0.5), (0.5, "F3", 0.25), (0.75, "Db3", 0.25), (1, "Ab2", 1), (2, "Db3", 0.5), (2.5, "F3", 0.5), (3, "Bb2", 1),)),
        (157, ((0, "Ab2", 0.5), (0.5, "Db3", 0.5), (1, "Eb3", 0.5), (1.5, "Ab3", 0.5), (2, "F3", 1), (3, "Eb3", 1),)),
        (158, ((0, "Db3", 3.5),)),
        (159, ((0, "Db3", 0.5), (0.5, "Eb3", 0.5), (1, "Db3", 1), (2, "Eb3", 1), (3, "Ab3", 1),)),
        (160, ((0, "Bb3", 1.5), (1.5, "Ab3", 0.5), (2, "F3", 1.5),)),
        (161, ((0, "Eb3", 0.5), (0.5, "Ab3", 0.5), (1, "F3", 0.5), (1.5, "Eb3", 0.5), (2, "F3", 0.5), (2.5, "Eb3", 0.5), (3, "Db3", 1),)),
        (162, ((0, "Ab2", 0.5), (0.5, "Db3", 0.5), (1, "Eb3", 0.5), (1.5, "Ab3", 0.5), (2, "F3", 0.5), (2.5, "Eb3", 0.5), (3, "F3", 1),)),
        (163, ((0, "Ab2", 0.5), (0.5, "Db3", 0.5), (1, "Eb3", 0.5), (1.5, "Ab3", 0.5), (2, "F3", 1), (3, "Eb3", 1),)),
        (164, ((0, "Ab2", 2.5), (2.5, "Bb2", 2),)),
        (165, ((1, "F3", 1), (2, "Eb3", 1), (3, "Db3", 1),)),
        (166, ((0, "Bb2", 3),)),
        (167, ((0, "Db3", 3), (3, "Ab2", 1),)),
        (168, ((0, "Bb2", 4),)),
        (169, ((2, "Bb2", 4),)),
    )

    CHORDS: ClassVar[Dict[str, Voicing]] = {
        "Gbmaj9": ("Gb1", ("Bb3", "Db4", "F4", "Ab4")),
        "Bbm7": ("Bb1", ("Ab3", "Db4", "F4", "Ab4")),
        "Ab9": ("Ab1", ("Ab3", "C4", "Eb4", "Bb4")),
        "Ab9sus4": ("Ab1", ("Ab3", "Db4", "Eb4", "Bb4")),
        "Db": ("Db2", ("Ab3", "Db4", "Eb4", "Ab4")),
        "Db/F": ("F1", ("Ab3", "Db4", "Eb4", "Ab4")),
        "Ebm9": ("Eb2", ("Bb3", "Db4", "F4", "Gb4")),
    }
    MAIN: ClassVar[Tuple[str, ...]] = ("Gbmaj9", "Bbm7", "Ab9", "Db/F")
    RISING: ClassVar[Tuple[str, ...]] = ("Db", "Db/F", "Gbmaj9", "Ab9")
    OPEN: ClassVar[Tuple[str, ...]] = ("Db", "Ab9", "Bbm7", "Gbmaj9")
    STILL: ClassVar[Tuple[str, ...]] = ("Bbm7", "Bbm7", "Gbmaj9", "Ab9")
    CLIMB: ClassVar[Tuple[str, ...]] = ("Gbmaj9", "Ab9", "Bbm7", "Db/F")
    ENDING: ClassVar[Tuple[str, ...]] = ("Db/F", "Ab9", "Ebm9", "Gbmaj9", "Ab9sus4", "Bbm7", "Bbm7", "Bbm7")

    # Two bars of introduction, then 21 sections of eight bars: bars 3-10, 11-18, ...
    INTRO: ClassVar[int] = 2
    SECTION: ClassVar[int] = 8
    PROGRESSIONS: ClassVar[Tuple[Tuple[str, ...], ...]] = (
        MAIN, MAIN, RISING, MAIN, OPEN, RISING, MAIN, MAIN, OPEN, STILL, OPEN,
        MAIN, MAIN, MAIN, RISING, CLIMB, MAIN, MAIN, RISING, MAIN, ENDING,
    )
    BARS: ClassVar[int] = INTRO + SECTION * len(PROGRESSIONS)

    LIGHT: ClassVar[Tuple[Bars, ...]] = ((11, 26), (27, 34), (43, 50), (67, 74), (91, 98), (107, 110), (163, 164))
    FULL: ClassVar[Tuple[Bars, ...]] = ((51, 66), (99, 106), (139, 162))
    CLIMAX: ClassVar[Bars] = (139, 162)
    CRASHES: ClassVar[Tuple[int, ...]] = (11, 27, 51, 59, 99, 139, 147, 155, 163)
    FILLS: ClassVar[Tuple[int, ...]] = (26, 50, 58, 66, 98, 106, 146, 154, 162)
    BUILD: ClassVar[Bars] = (133, 138)
    SWEEP: ClassVar[int] = 60

    # The foot taps of the recording: a thud on every eighth. (first bar, last bar, first velocity, last velocity)
    TAPS: ClassVar[Tuple[Tuple[int, int, int, int], ...]] = (
        (5, 10, 34, 62), (35, 42, 66, 58), (75, 82, 40, 34), (83, 90, 40, 62), (111, 122, 50, 46), (123, 132, 44, 36), (133, 138, 58, 112), (165, 168, 60, 34),
    )

    # (first bar, last bar, velocity): which voices carry the melody
    LEADS: ClassVar[Tuple[Tuple[int, int, int], ...]] = (
        (11, 50, 90), (51, 66, 104), (67, 74, 92), (83, 90, 74), (91, 98, 88), (99, 106, 104), (107, 114, 88), (115, 122, 72), (131, 138, 80), (139, 162, 104), (163, 164, 92),
    )
    KEYS: ClassVar[Tuple[Tuple[int, int, int], ...]] = ((1, 34, 80), (75, 98, 78), (111, 138, 78), (163, 170, 76))
    HUMS: ClassVar[Tuple[Tuple[int, int, int], ...]] = ((1, 10, 72), (35, 42, 74), (75, 90, 80), (115, 138, 78), (139, 162, 74), (163, 170, 78))
    SPARKLES: ClassVar[Tuple[Tuple[int, int, int], ...]] = ((59, 66, 72), (99, 106, 68), (139, 162, 78))

    ARPEGGIO: ClassVar[Tuple[Tuple[int, int], ...]] = ((0, 0), (1, 0), (2, 0), (3, 0), (1, 12), (3, 0), (2, 0), (1, 0))
    # (first bar, last bar, step in beats, velocity)
    ARPEGGIOS: ClassVar[Tuple[Tuple[int, int, float, int], ...]] = (
        (19, 34, 0.5, 60), (43, 50, 0.5, 66), (51, 66, 0.25, 68), (67, 74, 0.5, 60), (83, 90, 0.5, 52), (91, 98, 0.5, 62), (99, 110, 0.25, 64),
        (115, 122, 0.5, 52), (133, 138, 0.25, 58), (139, 162, 0.25, 72), (163, 166, 0.5, 58),
    )
    COMPS: ClassVar[Tuple[Bars, ...]] = ((51, 66), (99, 110), (139, 162))
    AIRS: ClassVar[Tuple[Bars, ...]] = ((1, 10), (51, 66), (75, 90), (115, 170))
    PEDAL: ClassVar[Tuple[str, ...]] = ("Ab5", "Db6")

    @staticmethod
    def within(bar: int, ranges: Tuple[Bars, ...]) -> bool:
        return any(first <= bar <= last for first, last in ranges)

    @staticmethod
    def chord(bar: int) -> Voicing:
        if bar <= Millennium.INTRO:
            return Millennium.CHORDS["Bbm7"]
        section, offset = divmod(bar - Millennium.INTRO - 1, Millennium.SECTION)
        progression = Millennium.PROGRESSIONS[section]
        symbol = progression[offset % len(progression)]
        if symbol == "Ab9" and Millennium.sings(bar, "Db"):
            symbol = "Ab9sus4"
        return Millennium.CHORDS[symbol]

    @staticmethod
    def sings(bar: int, name: str) -> bool:
        return any(pitch[:-1] == name for number, phrase in Millennium.MELODY if number == bar for _, pitch, _ in phrase)

    @staticmethod
    def melody(part: Part, ranges: Tuple[Tuple[int, int, int], ...], transpose: int) -> None:
        for first, last, velocity in ranges:
            for bar, phrase in Millennium.MELODY:
                if not first <= bar <= last:
                    continue
                for beat, pitch, length in phrase:
                    accent = 6 if beat == 0 else (0 if beat % 1 == 0 else -6)
                    accent += 4 if length >= 2 else 0
                    part.note(Millennium.bar(bar) + beat, pitch, length, velocity + accent, transpose)

    @staticmethod
    def arpeggio(part: Part, bar: int, step: float, velocity: int) -> None:
        _, voicing = Millennium.chord(bar)
        for index in range(int(Millennium.BEATS_PER_BAR / step)):
            note, octave = Millennium.ARPEGGIO[index % len(Millennium.ARPEGGIO)]
            offset = index * step
            accent = 8 if offset % 1 == 0 else (0 if offset % 0.5 == 0 else -8)
            part.note(Millennium.bar(bar) + offset, voicing[note], step * 0.9, velocity + accent, transpose=12 + octave)

    def compose(self) -> MIDIFile:
        score = self.score()
        lead = score.part("Lead", channel=0, program=81)
        keys = score.part("Keys", channel=1, program=4)
        hum = score.part("Hum", channel=2, program=53)
        sparkle = score.part("Sparkle", channel=3, program=84)
        comp = score.part("Comp", channel=4, program=5)
        arp = score.part("Arp", channel=5, program=81)
        pad = score.part("Pad", channel=6, program=89)
        air = score.part("Air", channel=7, program=88)
        bass = score.part("Bass", channel=8, program=38)
        taps = score.part("Taps", channel=10, program=116)
        effects = score.part("Effects", channel=11, program=122)
        drums = score.part("Drums", channel=Percussion.CHANNEL)

        Millennium.melody(lead, Millennium.LEADS, 12)
        Millennium.melody(keys, Millennium.KEYS, 12)
        Millennium.melody(hum, Millennium.HUMS, 0)
        Millennium.melody(sparkle, Millennium.SPARKLES, 24)

        for bar in range(1, Millennium.BARS - 2):
            self.accompany(bar, pad, bass, comp)
        final = Millennium.bar(Millennium.BARS - 2)
        root, voicing = Millennium.chord(Millennium.BARS - 2)
        pad.chord(final, voicing, 10.0, 70)
        bass.note(final, root, 9.0, 88)
        pad.ramp(Controller.EXPRESSION, 0.0, Millennium.bar(5), 50, 112, step=0.25)

        for first, last, step, velocity in Millennium.ARPEGGIOS:
            for bar in range(first, last + 1):
                Millennium.arpeggio(arp, bar, step, velocity)
        for first, last in Millennium.AIRS:
            air.chord(Millennium.bar(first), Millennium.PEDAL, Millennium.bar(last + 1) - Millennium.bar(first), 60)

        self.taps(taps)
        self.drums(drums)
        for bar in (49, 97, 137):
            effects.note(Millennium.bar(bar), Millennium.SWEEP, 8.0, 100 if bar == 137 else 80)
        return score.midi

    def accompany(self, bar: int, pad: Part, bass: Part, comp: Part) -> None:
        root, voicing = Millennium.chord(bar)
        start = Millennium.bar(bar)
        light = Millennium.within(bar, Millennium.LIGHT)
        full = Millennium.within(bar, Millennium.FULL)
        pad.chord(start, voicing, 4.0, 74 if full else 68)
        if full:
            for offset, length, velocity, octave in ((0.0, 0.75, 106, 0), (0.75, 0.5, 86, 0), (1.5, 0.5, 92, 12), (2.0, 0.75, 100, 0), (2.75, 0.5, 86, 0), (3.5, 0.5, 90, 12)):
                bass.note(start + offset, root, length - 0.05, velocity, transpose=octave)
        elif light:
            for offset, length, velocity in ((0.0, 1.5, 98), (1.5, 1.0, 82), (2.5, 1.5, 90)):
                bass.note(start + offset, root, length - 0.05, velocity)
        elif bar > Millennium.INTRO:
            bass.note(start, root, 3.95, 82)
        if Millennium.within(bar, Millennium.COMPS):
            for offset, length, velocity in ((0.0, 0.7, 72), (0.75, 0.6, 62), (1.5, 1.2, 68), (3.0, 0.7, 64)):
                comp.chord(start + offset, voicing, length, velocity, strum=0.01)

    def taps(self, part: Part) -> None:
        for first, last, start, end in Millennium.TAPS:
            count = (last + 1 - first) * 8
            for index in range(count):
                velocity = round(start + (end - start) * index / (count - 1))
                part.note(Millennium.bar(first) + index * 0.5, "Ab1", 0.25, velocity if index % 2 == 0 else round(velocity * 0.8))

    def drums(self, part: Part) -> None:
        first, last = Millennium.BUILD
        for bar in range(1, Millennium.BARS + 1):
            hits: List[Hit] = []
            if first <= bar <= last:
                rise = 8 * (bar - first)
                hits += [(sixteenth * 0.25, Groove.HAT, 30 + rise + (12 if sixteenth % 4 == 0 else 0)) for sixteenth in range(16)]
                if bar == last - 1:
                    hits += [(eighth * 0.5, Groove.SNARE, 46 + eighth * 3) for eighth in range(8)]
                elif bar == last:
                    hits += [(sixteenth * 0.25, Groove.SNARE, 64 + sixteenth * 3) for sixteenth in range(16)]
            elif Millennium.within(bar, Millennium.FULL):
                hits += [(0.0, Groove.KICK, 108), (0.75, Groove.KICK, 84), (2.0, Groove.KICK, 100), (2.75, Groove.KICK, 88), (1.0, Groove.SNARE, 104), (3.0, Groove.SNARE, 108), (1.0, Groove.CLAP, 62), (3.0, Groove.CLAP, 66)]
                if Millennium.within(bar, (Millennium.CLIMAX,)):
                    hits += [(eighth + 0.5, Groove.OPEN_HAT, 58) for eighth in range(4)]
                hits += [(sixteenth * 0.25, Groove.HAT, 74 if sixteenth % 4 == 0 else (58 if sixteenth % 2 == 0 else 42)) for sixteenth in range(16)]
            elif Millennium.within(bar, Millennium.LIGHT):
                hits += [(0.0, Groove.KICK, 98), (1.5, Groove.KICK, 72), (2.5, Groove.KICK, 82), (1.0, Groove.CLAP, 66), (3.0, Groove.CLAP, 70)]
                hits += Groove.eighths(Groove.HAT, 62, 48)
            if bar in Millennium.CRASHES:
                hits.append((0.0, Groove.CRASH, 92))
            if bar in Millennium.FILLS:
                hits = Groove.before(hits, 2.0) + list(Groove.FILL)
            Groove.write(part, Millennium.bar(bar), hits)

    @staticmethod
    def hum() -> Analog:
        return Analog(
            "triangle", voices=3, detune=5.0, width=0.5,
            amplitude=Envelope(0.07, 1.5, 0.8, 0.35, curve=1.2),
            cutoff=900.0, keytrack=0.6, contour=Envelope(0.12, 1.2, 0.5, 0.3), amount=0.8, velocity_amount=0.4,
            poles=2, vibrato_rate=5.0, vibrato_depth=8.0, vibrato_delay=0.5, drift=1.5, seed=31,
        )

    def strips(self) -> Dict[str, Strip]:
        drums = Palette.kit(
            Kick(start=145.0, end=46.0, sweep=0.034, decay=0.45, click=0.3, drive=1.6),
            Snare(tone=180.0, tone_decay=0.14, noise_decay=0.24, snap=0.75),
            low_tom=98.0, high_tom=140.0,
        )
        return {
            "Lead": Strip(Palette.lead(), gain=-8.0, reverb=0.2, delay=0.16),
            "Keys": Strip(Palette.keys(decay=3.0, release=0.6), gain=-9.0, pan=0.1, reverb=0.28, delay=0.12),
            "Hum": Strip(Millennium.hum(), gain=-9.0, pan=-0.1, reverb=0.3),
            "Sparkle": Strip(Palette.pluck(decay=0.6), gain=-6.0, pan=0.3, reverb=0.35, delay=0.2),
            "Comp": Strip(Palette.keys(decay=1.6, release=0.3), gain=-11.0, pan=-0.25, reverb=0.2, duck=0.2),
            "Arp": Strip(Palette.pluck(decay=0.4, release=0.12, cutoff=1100.0), gain=-6.5, pan=-0.3, reverb=0.3, delay=0.22, duck=0.35),
            "Pad": Strip(Palette.atmosphere(), gain=-13.5, reverb=0.35, duck=0.3, highpass=120.0),
            "Air": Strip(Palette.air(), gain=-19.0, pan=0.1, reverb=0.6, duck=0.2),
            "Bass": Strip(Palette.synth_bass(seed=34), gain=-7.5, reverb=0.02, duck=0.25, drive=1.3),
            "Taps": Strip(Kick(start=105.0, end=58.0, sweep=0.02, decay=0.2, click=0.22, drive=1.2), gain=4.0, reverb=0.15),
            "Effects": Strip(Sweep(low=250.0, high=9000.0), gain=-11.0, reverb=0.5),
            "Drums": Strip(drums, gain=1.0, reverb=0.08),
        }

    def master(self) -> Master:
        return Master(
            reverb=Palette.hall(2.6, seed=13),
            delay=Palette.echo(time=self.seconds(0.75), feedback=0.36, repeats=5),
            ducking=Ducking("Drums", (Groove.KICK,), attack=0.005, release=0.25),
            loudness=-16.0,
            limiter=Limiter(ceiling=-2.0),
            tail=4.0,
            fade=2.0,
        )
