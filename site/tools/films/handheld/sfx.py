# -*- coding: utf-8 -*-
"""Cues for "This is their screen". The rank-ups are the rhythm; the pause is the
only boom in the film, because it is the only thing the viewer does."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('here') - 0.14, 0.5),
        ('sparkle', W('believe') - 0.1, 0.55),
        ('tap', W('booster') - 0.12, 0.42),
        ('ding', W('screen') - 0.1, 0.6),
        ('ding', W('every') - 0.12, 0.5),
        ('ding', W('game') - 0.08, 0.5),
        ('sparkle', W('rank') - 0.08, 0.6),
        ('tap', W('bus') - 0.18, 0.42),
        ('boom', W('want') - 0.12, 0.6),            # the pause
        ('check', W('name') - 0.12, 0.45),
        ('pop', W('duo') - 0.06, 0.55),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
