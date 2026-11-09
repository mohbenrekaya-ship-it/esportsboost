# -*- coding: utf-8 -*-
"""Cues for "Searching, found, dodged". Found is a ding and dodged is a boom, twice,
and the second pass is the same two sounds closer together — that IS the loop."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('tap', W('searching') - 0.1, 0.4),
        ('ding', W('found') - 0.08, 0.5),
        ('boom', W('dodged') - 0.06, 0.6),
        ('tap', W('searching', 6.6) - 0.08, 0.4),
        ('ding', W('found', 7.5) - 0.08, 0.5),
        ('boom', W('dodged', 8.3) - 0.06, 0.65),
        ('tap', W('six') - 0.14, 0.45),
        ('pop', W('starts') - 0.14, 0.45),
        ('boom', W('over') - 0.1, 0.75),
        ('riser', W('somebody') - 0.56, 0.45),
        ('boom', W('somebody') - 0.1, 0.6),
        ('ding', W('queue') - 0.14, 0.5),
        *[('check', W(k) - 0.14, 0.42) for k in ('account', 'region', 'normal')],
        ('ding', W('notification') - 0.14, 0.65),
        ('sparkle', W('live') - 0.1, 0.5),
        ('pop', L[7] + 0.3, 0.55),
        ('ding', L[8] - 0.3, 0.5),
    ]
