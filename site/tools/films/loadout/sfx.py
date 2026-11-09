# -*- coding: utf-8 -*-
"""Cues for "Your build this season". The three empty slots tick quietly; the
zero is the boom, because the empty slots ARE the point."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        *[('tap', W('build') - 0.12 + i * 0.07, 0.3) for i in range(3)],
        ('tap', W('three') - 0.12, 0.42),
        ('tap', W('four') - 0.12, 0.42),
        ('boom', W('divisions') - 0.1, 0.6),
        ('tap', W('bought') - 0.14, 0.4),
        ('riser', W('built') - 0.52, 0.45),
        ('boom', W('built') - 0.1, 0.6),
        *[('check', W('built') + 0.1 + i * 0.075, 0.4) for i in range(6)],
        ('ding', W('day') - 0.08, 0.5),
        ('sparkle', W('live') - 0.1, 0.55),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
