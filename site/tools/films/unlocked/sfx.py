# -*- coding: utf-8 -*-
"""Cues for "What you unlocked". Three achievement dings for things that were not
achievements, then a real one. The joke only lands if the first three sound right."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('ding', W('four') - 0.12, 0.5),
        ('ding', W('three') - 0.12, 0.5),
        ('boom', W('zero') - 0.12, 0.55),
        ('tap', W('nothing') - 0.14, 0.42),
        ('riser', W('rank') - 0.56, 0.45),
        ('boom', W('rank') - 0.1, 0.6),
        ('sparkle', W('buy') - 0.04, 0.75),
        ('ding', W('buy') + 0.08, 0.65),
        ('check', W('verified') - 0.12, 0.42),
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
