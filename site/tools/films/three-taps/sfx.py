# -*- coding: utf-8 -*-
"""Cues for "Three taps". Three taps, three different sounds, in order: tap, tap,
ding — the third one has to feel like it did something."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('takes') - 0.14, 0.45),
        ('tap', W('now') - 0.12, 0.55),
        ('tap', W('be') - 0.12, 0.55),
        ('ding', W('pay') - 0.12, 0.7),
        ('sparkle', W('verified') - 0.12, 0.6),
        ('check', W('verified') + 0.2, 0.45),
        ('sparkle', W('live') - 0.1, 0.5),
        ('check', W('account') - 0.14, 0.45),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
