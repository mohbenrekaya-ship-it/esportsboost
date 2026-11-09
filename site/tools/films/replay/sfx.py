# -*- coding: utf-8 -*-
"""Cues for "Scrub it back". The six scrubs are taps, deliberately dry — the point
is that the same boom lands at the end of every one of them."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('scrub') - 0.14, 0.45),
        ('tap', W('four') - 0.1, 0.42),
        ('tap', W('twenty') - 0.1, 0.42),
        ('boom', W('vote') - 0.08, 0.6),
        *[('tap', t, 0.34) for t in (W('watch') - 0.1, W('watch') + 0.25,
                                     W('hundred') + 0.1, W('times') - 0.02,
                                     W('times') + 0.34, W('ends') - 0.06)],
        ('boom', W('same') - 0.08, 0.7),
        ('riser', W('stop') - 0.52, 0.45),
        ('boom', W('stop') - 0.1, 0.6),
        ('sparkle', W('live') - 0.1, 0.55),
        ('pop', W('duo') - 0.08, 0.5),
        ('pop', W('duo') + 0.34, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
