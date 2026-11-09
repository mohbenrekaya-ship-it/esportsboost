# -*- coding: utf-8 -*-
"""Cues for "Look where your team is". The six question pings are deliberately
ugly and stacked — that is what the line is about."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('pop', L[1] - 0.1, 0.45),
        *[('tap', W('three') - 0.08 + i * 0.14, 0.4) for i in range(3)],
        ('pop', W('lane') - 0.06, 0.45),
        ('ding', W('objective') - 0.12, 0.5),
        *[('tap', W('answering') - 0.18 + i * 0.075, 0.42) for i in range(6)],
        ('boom', W('lose') - 0.1, 0.75),
        ('riser', W('stop') - 0.52, 0.45),
        ('boom', W('stop') - 0.1, 0.6),
        ('pop', W('duos') - 0.12, 0.5),
        ('pop', W('solo') - 0.1, 0.5),
        ('sparkle', W('live', 21.5) - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
