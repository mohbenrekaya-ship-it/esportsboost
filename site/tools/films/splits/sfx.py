# -*- coding: utf-8 -*-
"""Cues for "Two runs". Your column ticks like a stopwatch; ours arrives on one
chord. The contrast is the whole argument."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('two') - 0.1, 0.45),
        ('tap', W('three') - 0.1, 0.42),
        ('tap', W('four') - 0.1, 0.42),
        ('boom', W('divisions') - 0.1, 0.55),
        ('riser', W('ours') - 0.5, 0.4),
        ('ding', W('ours') - 0.06, 0.65),
        ('sparkle', W('day') - 0.06, 0.6),
        *[('check', W(k) - 0.12, 0.42) for k in ('account', 'verified', 'vpn')],
        ('pop', W('duo') - 0.1, 0.5),
        ('pop', W('duo') + 0.4, 0.5),
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
