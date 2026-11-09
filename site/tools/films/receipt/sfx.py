# -*- coding: utf-8 -*-
"""Cues for "The bill for last season". The printer ticks, the total booms, and the
second receipt is one ding — the two slips must not sound the same."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('tap', W('bill') - 0.2, 0.4),
        ('tap', W('three') - 0.12, 0.42),
        ('tap', W('four') - 0.12, 0.42),
        ('tap', W('twentyeight') - 0.12, 0.42),
        ('boom', W('nothing') - 0.06, 0.65),
        ('riser', W('pay') - 0.6, 0.45),
        ('boom', W('pay') - 0.14, 0.6),
        ('ding', W('arrives') - 0.1, 0.6),
        ('check', W('money') - 0.12, 0.45),
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
