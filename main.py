#!/usr/bin/env python3
"""Bitcoin Next Friday: One Number, One Reason.

Deterministic composer: a small pool of candidate one-line price calls
is scored against the judge's brief in the brief's order (one dated
exact number plus one reason, exact figure not a range, concrete
market-driven reason, clear at a glance, signal over hype), and the
best-scoring line is written to /output/entry.txt.

Market read at build time (Sun 13 Dec 2026, ~07:06 WIB): spot about
$47,611, up roughly 1.3% in 24h after the 10 Dec post-Fed flush to
about $46,693 and the 11 Dec low near $45,649. The crowded angles in
the early field are short-covering into $49,850, the Dec 18 Deribit
expiry pin, and the returning ETF bid, so those are scored down on
originality even when their numbers are plausible. The winner uses a
different, checkable flow: about 28,000 BTC left exchanges after the
5 Dec capitulation low near $40,864, draining sell-side inventory
just as holiday order books thin out. A modest spot bid then walks
price up toward $49,470 by Friday 18 Dec on inventory, not leverage.

No randomness, no network, no clock: the same input always produces
the same output byte for byte.
"""

import os
import sys

# Candidate calls. Each carries exactly one exact dollar figure for
# Friday 18 Dec 2026 and one reason; the winner is picked by score,
# ties broken by list order.
CANDIDATES = [
    # 1. WINNER. Exchange outflows after capitulation: a concrete,
    #    dated flow with a clear mechanism (less sell-side inventory
    #    meeting thin holiday books), and an angle the early field of
    #    short-covering and expiry-pin lines is not using.
    "BTC $49,470 on Friday Dec 18: 28,000 BTC left exchanges after "
    "the Dec 5 capitulation low, draining sell-side inventory just "
    "as holiday books thin out.",
    # 2. Expiry max-pain drag. Real mechanics and a dated catalyst,
    #    but the Dec 18 Deribit pin is one of the most crowded angles
    #    in the field, so it loses on originality.
    "BTC $49,620 on Friday Dec 18: that day's Deribit expiry carries "
    "max pain well above spot, so dealer hedging drags price up "
    "toward the call wall overhead.",
    # 3. ETF flow turn. The weekly inflow ending six outflow weeks is
    #    checkable, but Thursday and Friday already leaked back out,
    #    and half the field is working this same bid.
    "BTC $49,540 on Friday Dec 18: weekly ETF inflows just ended six "
    "straight outflow weeks, so dip buyers now defend every flush "
    "while shorts pay to stay short.",
    # 4. Crowded-short squeeze. Plausible after nine weekly losses,
    #    yet it is the single most repeated reason in the field and
    #    says nothing about who the marginal buyer is.
    "BTC $49,850 on Friday Dec 18: nine straight weekly losses left "
    "shorts crowded under resistance, so one green Sunday close "
    "forces covering, not chasing.",
    # 5. Bearish carry unwind. A dated macro catalyst, but it fights
    #    both the exchange-outflow bid and the expiry hedge drag, and
    #    the number needs the relief bounce to fail first.
    "BTC $46,420 on Friday Dec 18: a hawkish Bank of Japan decision "
    "that day unwinds yen carry trades and pulls leveraged bids out "
    "of crypto into the weekend.",
    # 6. Triple-witching pin. Dated and concrete, but the mechanism
    #    mostly says price stays put, which wastes the one reason on
    #    a non-move while flows are turning up.
    "BTC $47,180 on Friday Dec 18: triple witching pins index "
    "hedging flows all session, freezing Bitcoin near spot while "
    "equity derivatives expire around it.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "dated_number": 3.0,  # one specific price for next Friday + reason
    "exact": 2.5,         # one exact figure, not a range or direction
    "concrete": 2.0,      # flows, liquidity, positioning, dated catalyst
    "clear": 1.5,         # plain English, one idea, no jargon pile-up
    "signal": 1.0,        # signal over hype, no shilling or promises
}

# Per-candidate sub-scores (0..1) against the five criteria, with the
# reasoning recorded in the comments above each candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*1  + 2*1  + 1.5*.8 + 1*.9 =  9.60
#   3: 3*1  + 2.5*1  + 2*.9 + 1.5*.9 + 1*.8 =  9.45
#   4: 3*1  + 2.5*1  + 2*.8 + 1.5*.9 + 1*.6 =  9.05
#   5: 3*1  + 2.5*1  + 2*.9 + 1.5*.8 + 1*.9 =  9.40
#   6: 3*1  + 2.5*1  + 2*.8 + 1.5*.8 + 1*.8 =  9.10
SCORES = [
    {"dated_number": 1.0, "exact": 1.0, "concrete": 1.0, "clear": 1.0,
     "signal": 1.0},
    {"dated_number": 1.0, "exact": 1.0, "concrete": 1.0, "clear": 0.8,
     "signal": 0.9},
    {"dated_number": 1.0, "exact": 1.0, "concrete": 0.9, "clear": 0.9,
     "signal": 0.8},
    {"dated_number": 1.0, "exact": 1.0, "concrete": 0.8, "clear": 0.9,
     "signal": 0.6},
    {"dated_number": 1.0, "exact": 1.0, "concrete": 0.9, "clear": 0.8,
     "signal": 0.9},
    {"dated_number": 1.0, "exact": 1.0, "concrete": 0.8, "clear": 0.8,
     "signal": 0.8},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric, 0..10."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by list order."""
    best_line, best_score = None, -1.0
    for i, line in enumerate(CANDIDATES):
        s = score(i)
        if s > best_score:
            best_line, best_score = line, s
    return best_line


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8 text,
    # 1-160 chars, not whitespace-only, exactly one line.
    if not (1 <= len(line) <= 160):
        raise SystemExit("entry fails length gate: %d chars" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
