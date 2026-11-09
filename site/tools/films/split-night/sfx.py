# -*- coding: utf-8 -*-
"""Cues for "Two versions of tonight". The left side is booms, the right side is a
single ding — the two sides must not sound alike."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('tap', W('two') - 0.14, 0.4),
        ('pop', W('left') - 0.12, 0.45),
        *[('boom', W('four') - 0.1 + i * 0.13, 0.4) for i in range(4)],
        ('pop', W('right') - 0.12, 0.45),
        ('ding', W('asleep') - 0.1, 0.5),
        ('sparkle', W('anyway') - 0.12, 0.5),
        *[('check', W(k) - 0.12, 0.42) for k in ('verified', 'account', 'vpn')],
        ('sparkle', W('live', 22.0) - 0.26, 0.5),
        ('riser', W('properly') - 0.5, 0.45),
        ('ding', W('properly') - 0.06, 0.7),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
