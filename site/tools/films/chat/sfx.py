# -*- coding: utf-8 -*-
"""Cues for "Mute all". Six taps that speed up, a boom on the vote, and then one
hard hit on the button — after which the film is deliberately quieter."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('tap', W('minute') - 0.14, 0.42),
        ('tap', W('two') + 0.12, 0.42),
        ('tap', W('minute', 8.2) - 0.14, 0.45),
        ('tap', W('afk') + 0.2, 0.45),
        ('tap', W('minute', 10.8) - 0.14, 0.5),
        ('tap', W('twenty') + 0.2, 0.5),
        ('boom', W('surrender') - 0.04, 0.7),
        ('tap', W('four', 13.2) + 0.6, 0.42),
        ('tap', W('three') - 0.06, 0.42),
        ('boom', W('same') - 0.1, 0.5),
        ('boom', W('mute') - 0.1, 0.9),             # the button
        ('riser', W('whole') - 0.4, 0.4),
        ('pop', W('verified') - 0.12, 0.5),
        ('pop', W('verified') + 0.1, 0.5),
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
