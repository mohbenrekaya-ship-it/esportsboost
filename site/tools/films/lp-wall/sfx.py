# -*- coding: utf-8 -*-
"""Cues for "Eighty LP". Every win is a ding and every loss is a boom, so the
win-two-lose-two-win-one-lose-three run reads as a rhythm with the ear closed."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('eighty') - 0.2, 0.5),
        ('ding', W('win') - 0.06, 0.45),
        ('ding', W('two') - 0.04, 0.45),
        ('boom', W('lose') - 0.06, 0.5),
        ('boom', W('two', 8.9) - 0.04, 0.5),
        ('ding', W('win', 9.5) - 0.06, 0.45),
        ('boom', W('lose', 10.2) - 0.06, 0.5),
        ('boom', W('three') - 0.04, 0.55),
        ('boom', W('three') + 0.2, 0.7),
        *[('tap', W('all') - 0.14 + i * 0.09, 0.26) for i in range(4)],
        ('boom', W('empties') - 0.06, 0.8),         # the drop this film is built on
        ('riser', W('only') - 0.52, 0.45),
        ('boom', W('only') - 0.1, 0.6),
        ('riser', W('promotes') - 0.6, 0.5),
        ('sparkle', W('promotes') - 0.04, 0.75),
        ('ding', W('promotes') + 0.08, 0.65),
        ('tap', W('stops') - 0.1, 0.4),
        ('sparkle', W('live') + 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
