"""Cross-provider price comparison.

Sarvam publishes in rupees; every comparator publishes in dollars. The
December 2026 USD/INR rate could not be pinned down from a dated source
(converters disagreed across a 84.6-96.5 band), so nothing here converts
at an assumed rate. Instead we compute the *implied* rate at which
Sarvam's rupee price equals a comparator's dollar price. If those implied
rates cluster tightly, the conclusion that Sarvam matches a reference
price survives whatever the true spot rate was.
"""

import statistics


def implied_fx(inr_price, usd_price):
    """Rupees per dollar at which an INR price equals a USD price."""
    if usd_price is None or usd_price == 0 or inr_price is None:
        return None
    return inr_price / usd_price


def reference_price(quotes, field):
    """The modal list price across providers for one field.

    A reference price exists only when providers agree. Requires a strict
    majority quoting the same number: an even split is not agreement, so a
    divided market is never reported as having one price.
    """
    vals = [q[field] for q in quotes if q.get(field) is not None]
    if not vals:
        return None
    counts = {}
    for v in vals:
        counts[v] = counts.get(v, 0) + 1
    best, n = max(counts.items(), key=lambda kv: (kv[1], -kv[0]))
    return best if n * 2 > len(vals) else None


def dispersion(values):
    """Spread of a set of implied rates, as max/min. 1.0 means identical."""
    vals = [v for v in values if v is not None]
    if len(vals) < 2:
        return None
    lo, hi = min(vals), max(vals)
    return hi / lo if lo else None


def ratio_to(sarvam_inr, comparator_usd, fx):
    """Sarvam's price as a multiple of a comparator's, at a given fx rate."""
    if comparator_usd is None or comparator_usd == 0 or fx is None:
        return None
    return (sarvam_inr / fx) / comparator_usd


def median_implied_fx(pairs):
    """Median implied rate over (inr, usd) pairs; the best fx estimate we
    can make from Sarvam's own price sheet rather than from a converter."""
    rates = [implied_fx(i, u) for i, u in pairs]
    rates = [r for r in rates if r is not None]
    return statistics.median(rates) if rates else None
