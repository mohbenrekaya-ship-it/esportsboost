# -*- coding: utf-8 -*-
"""Cues for "What comes out of the box". The crate opens twice and the two opens
must not sound alike: the first is a flat boom and a dead pop, the second is a
boom + sparkle + ding. The disappointment has to be audible."""


def cues(W, L, lines, total):
    big = W('rank', 13.0)
    return [
        ('riser', 0.0, 0.3),
        ('boom', W('box') - 0.14, 0.6),             # the crate lands
        ('boom', W('opened') - 0.1, 0.5),           # last year's open
        ('pop', W('same') - 0.14, 0.4),             # ... and what was in it
        ('tap', W('somebody') - 0.2, 0.4),          # the lid goes back on
        ('riser', big - 0.52, 0.45),
        ('boom', big - 0.12, 0.75),                 # the real open
        ('sparkle', big - 0.02, 0.7),
        ('ding', big + 0.06, 0.6),
        ('pop', W('day') - 0.1, 0.5),
        *[('check', W(k) - 0.12, 0.4) for k in ('verified', 'account', 'region', 'hours')],
        ('sparkle', W('live') - 0.1, 0.55),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
