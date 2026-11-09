# -*- coding: utf-8 -*-
"""Cues for "Nine other people". Ten slots flipping in is ten taps, which would be
mush — four of them carry the beat and the rest are silent."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        *[('tap', W('screen') - 0.18 + i * 0.09, 0.34) for i in range(4)],
        ('tap', W('nine') - 0.1, 0.4),
        ('boom', W('typing') - 0.16, 0.6),
        ('tap', W('three') - 0.2, 0.4),
        ('boom', W('time') - 0.06, 0.5),
        ('riser', W('next') - 0.52, 0.42),
        ('boom', W('next') - 0.1, 0.6),
        ('ding', W('loads') - 0.04, 0.5),
        ('check', W('account') - 0.14, 0.45),
        ('check', W('vpn') - 0.14, 0.45),
        ('check', W('normal') - 0.14, 0.45),
        ('sparkle', W('live') - 0.1, 0.55),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
