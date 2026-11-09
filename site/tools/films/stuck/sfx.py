# -*- coding: utf-8 -*-
"""Cues for "The number that will not move". The eight months tick like a clock and
the badge answers none of them — the silence on the badge is the joke."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        *[('tap', W('moved') - 0.14 + i * 0.11, 0.26) for i in range(8)],
        ('boom', W('march') - 0.04, 0.5),
        *[('tap', W('four') - 0.22 + i * 0.11, 0.4) for i in range(4)],
        ('pop', W('coin') - 0.12, 0.5),
        ('boom', W('flip') - 0.06, 0.6),
        ('riser', W('number', 15.5) - 0.56, 0.45),
        ('boom', W('number', 15.5) - 0.1, 0.6),
        ('sparkle', W('moves') - 0.06, 0.7),
        ('ding', W('moves') + 0.06, 0.6),
        *[('check', W(k) - 0.14, 0.42) for k in ('account', 'vpn', 'normal')],
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
