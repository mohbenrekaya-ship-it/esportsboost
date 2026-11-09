# -*- coding: utf-8 -*-
"""Cues for "Same lobby, different player". Three identical taps for three identical
rows — the fourth row is the one that gets a different sound."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('you') - 0.12, 0.5),
        ('tap', W('same') - 0.12, 0.42),
        ('tap', W('same', 8.1) - 0.12, 0.42),
        ('tap', W('same', 9.2) - 0.12, 0.42),
        ('ding', W('difference') - 0.14, 0.55),
        ('boom', W('master') - 0.1, 0.55),
        ('riser', W('put') - 0.62, 0.45),
        ('boom', W('put') - 0.14, 0.6),
        ('ding', W('account') - 0.12, 0.55),
        ('sparkle', W('live', 21.0) - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
