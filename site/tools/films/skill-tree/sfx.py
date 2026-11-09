# -*- coding: utf-8 -*-
"""Cues for "The last node". Four checks as the branches draw, then nothing on the
node that will not open — the absence is the beat."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', W('maxed') - 0.14, 0.45),
        *[('check', W(k) - 0.14, 0.45) for k in ('mechanics', 'macro', 'reviewing', 'patch')],
        ('boom', W('unlock') - 0.08, 0.55),
        ('riser', W('one', 17.5) - 0.56, 0.45),
        ('boom', W('one', 17.5) - 0.1, 0.6),
        ('sparkle', W('unlocked') - 0.04, 0.75),
        ('ding', W('unlocked') + 0.08, 0.65),
        ('pop', W('takes') - 0.1, 0.5),
        ('pop', W('takes') + 0.18, 0.5),
        ('sparkle', W('live') + 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
