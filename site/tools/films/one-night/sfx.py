# -*- coding: utf-8 -*-
"""Cues for "One night". Three hour taps, four game booms, and then the second pass
runs almost silent — the quiet IS the pitch."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('watch') - 0.14, 0.45),
        ('tap', W('eleven') - 0.1, 0.45),
        ('tap', W('midnight') - 0.1, 0.45),
        ('tap', W('one') - 0.1, 0.45),
        *[('boom', W('four') - 0.1 + i * 0.12, 0.42) for i in range(4)],
        ('riser', W('now') - 0.56, 0.45),
        ('boom', W('now') - 0.1, 0.6),
        ('check', W('verified') - 0.12, 0.42),
        ('sparkle', W('live', 21.6) - 0.3, 0.5),
        ('riser', W('morning') - 0.5, 0.45),
        ('ding', W('morning') - 0.06, 0.7),
        ('sparkle', W('moved') - 0.06, 0.6),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
