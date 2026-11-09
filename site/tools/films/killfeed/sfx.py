# -*- coding: utf-8 -*-
"""Cues for "The feed nobody posts".

⚠ NO WHOOSH ON A TRANSITION — the Enevie brief's rule 3, and the reason the old
PIL engine's films were rejected. Cues land on what APPEARS: a tap for a feed
row, a boom for a death, a ding for a promotion, a sparkle for the screen share.
The two hard cuts get a riser, which is a rise INTO the cut, not a swipe."""


def cues(W, L, lines, total):
    return [
        ('riser', 0.0, 0.3),
        ('tap', W('feed') - 0.05, 0.45),
        *[('tap', W('feed') + 0.07 + i * 0.12, 0.3) for i in range(3)],
        ('boom', W('killed') - 0.06, 0.55),
        ('tap', W('killed') + 0.02, 0.4),
        ('boom', W('twice') - 0.08, 0.75),          # the second one is the hard one
        ('tap', W('four') - 0.2, 0.4),
        ('boom', W('started') - 0.06, 0.5),         # the rank refusing to move
        ('riser', W('change') - 0.5, 0.42),         # into the cut
        ('boom', W('change') - 0.08, 0.6),
        ('ding', W('booster') - 0.16, 0.5),
        ('ding', W('climb') - 0.14, 0.55),
        ('ding', W('climb') + 0.3, 0.45),
        ('check', W('duos') - 0.14, 0.45),
        ('check', W('duos') + 0.02, 0.45),
        ('pop', W('call') - 0.12, 0.6),
        ('sparkle', W('live') - 0.12, 0.55),
        ('pop', L[7] + 0.3, 0.55),                  # the lockup lands
        ('ding', L[8] - 0.3, 0.5),                  # and the button, on the spoken CTA
    ]
