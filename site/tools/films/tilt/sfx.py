# -*- coding: utf-8 -*-
"""Cues for "Tilt". Every chat line is a boom, so the meter climbing is audible
before you read a word of it."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('feeling') - 0.18, 0.45),
        ('boom', W('flames') - 0.14, 0.45),
        ('boom', W('jungler') - 0.1, 0.5),
        ('boom', W('stops') - 0.1, 0.55),
        ('boom', W('tilted') - 0.08, 0.5),
        ('boom', W('tilted', 13.0) - 0.08, 0.8),      # the meter maxes
        ('riser', W('never') - 0.5, 0.5),
        ('boom', W('never') - 0.1, 0.85),
        ('riser', W('rank') - 0.52, 0.45),
        ('boom', W('rank') - 0.1, 0.6),
        ('ding', W('evenings') - 0.16, 0.55),
        ('pop', W('duos') - 0.14, 0.5),
        ('pop', W('duos') + 0.3, 0.5),
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
