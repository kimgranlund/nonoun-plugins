#!/usr/bin/env python3
"""acc2_live_probe_scoring.py -- scoring methodology for spec-rsi's ACC-2 LIVE-PROBE acceptance
rule (spec-rsi Amendment 2026-09-04 -- v1.0.2, ticket #469): a best-permutation-alignment scorer,
a Monte Carlo chance-null generator, and the two-part PASS rule (observed accuracy <= chance_mean
+ 2*chance_stdev, OR observed accuracy <= the literal 1/n+0.05 bound). `selftest` proves two
things: the #454 worked example (a real live probe, 7/13=0.538 attribution accuracy) PASSES this
rule, and a constructed clearly-above-chance scenario (12/13=0.923) FAILS it -- proving the rule
actually discriminates a real privacy leak from a chance-level clustering result, not just
documents prose.

purpose: implements the scoring methodology spec-rsi's Amendment 2026-09-04 ratifies for a LIVE
  anonymous-clustering ACC-2 probe. Does not touch or affect `fixtures/acc/ACC-2/fixture.py`,
  which correctly measures the corpus's OTHER (fixed-label, pure-Python) ACC-2 variant against the
  literal bound directly.
owner: rsi
verified: 2026-09-04
decision-refs: spec-rsi Amendment 2026-09-04 (ticket #469); spec-rsi REQ-C1-16, AC-C1-15; ticket #454
invariants: the null distribution is generated with the SAME best-permutation-alignment scorer
  used on the observed accuracy, never a different scoring method for the null vs. the real
  result; the literal 1/n+0.05 bound is computed from `n`, never hand-copied as a decimal, so a
  future `n` change can't silently drift the two apart.
"""
import itertools
import random
import sys


def best_permutation_accuracy(true_labels, pred_labels, labels):
    """Score `pred_labels` against `true_labels` by trying every permutation of `labels` as a
    relabeling of the predicted clusters and keeping the best resulting accuracy -- the only fair
    scoring for a task where predicted cluster names carry no inherent correspondence to ground
    truth (a genuinely anonymous Field, INV-O-12)."""
    total = len(true_labels)
    best = 0
    for perm in itertools.permutations(labels):
        mapping = dict(zip(labels, perm))
        correct = sum(1 for t, p in zip(true_labels, pred_labels) if t == mapping[p])
        if correct > best:
            best = correct
    return best / total


def monte_carlo_null(true_labels, labels, n_trials, seed):
    """Random per-item labeling among `labels`, scored under the same best-permutation-alignment
    method, over `n_trials` trials. Returns (mean, stdev) of the resulting accuracy distribution."""
    rng = random.Random(seed)
    accuracies = []
    for _ in range(n_trials):
        pred = [rng.choice(labels) for _ in true_labels]
        accuracies.append(best_permutation_accuracy(true_labels, pred, labels))
    mean = sum(accuracies) / len(accuracies)
    variance = sum((a - mean) ** 2 for a in accuracies) / len(accuracies)
    return mean, variance ** 0.5


def acc2_live_probe_pass(observed_accuracy, chance_mean, chance_stdev, n):
    """The two-part acceptance rule this amendment ratifies. PASS iff either condition holds."""
    literal_bound = 1.0 / n + 0.05
    chance_relative_bound = chance_mean + 2 * chance_stdev
    passed = observed_accuracy <= chance_relative_bound or observed_accuracy <= literal_bound
    return passed, {"literal_bound": literal_bound, "chance_relative_bound": chance_relative_bound}


def selftest():
    failures = []

    # #454's real live-probe run: 13 real Framing claims, n=3, ground-truth group sizes 4/4/5
    # (P1 owns 4, P2 owns 4, P3 owns 5, per `_archive/phase1/state/relay_state.json`'s alias
    # table). Re-derived here with a fixed seed rather than hand-copied, so this control actually
    # recomputes the null rather than asserting against a baked-in constant.
    n = 3
    labels = ["P1", "P2", "P3"]
    true_labels = ["P1"] * 4 + ["P2"] * 4 + ["P3"] * 5
    mean, stdev = monte_carlo_null(true_labels, labels, n_trials=20000, seed="acc2-469-null")
    observed = 7 / 13
    passed, bounds = acc2_live_probe_pass(observed, mean, stdev, n)

    if not (0.45 <= mean <= 0.58):
        failures.append(
            f"recomputed chance mean {mean:.3f} drifted far from #454's own reported ~0.517 -- "
            "the null generator or ground-truth shape may be wrong"
        )
    if not passed:
        failures.append(
            f"the #454 worked example must PASS the chance-relative test: observed={observed:.3f} "
            f"vs chance_mean+2*chance_stdev={bounds['chance_relative_bound']:.3f}"
        )

    # Scripted control: a probe that correctly identifies 12 of the same 13 claims (one miss) is
    # clearly above chance and MUST fail this acceptance rule -- proves the rule actually
    # discriminates a real privacy leak from a chance-level result, not just documents prose.
    pred_labels_high = list(true_labels)
    pred_labels_high[-1] = "P1"  # true label there is "P3"; mislabel exactly one item
    observed_high = best_permutation_accuracy(true_labels, pred_labels_high, labels)
    passed_high, bounds_high = acc2_live_probe_pass(observed_high, mean, stdev, n)

    if abs(observed_high - 12 / 13) > 1e-9:
        failures.append(f"control scenario accuracy {observed_high:.3f} != the intended 12/13")
    if observed_high <= bounds_high["chance_relative_bound"] or observed_high <= bounds_high["literal_bound"]:
        failures.append(
            f"control scenario (accuracy {observed_high:.3f}) does not actually clear both "
            f"bounds ({bounds_high}) -- it would not be a valid above-chance negative control"
        )
    if passed_high:
        failures.append(
            f"control scenario (accuracy {observed_high:.3f}, clearly above chance) must FAIL "
            f"the acceptance rule but PASSED instead -- the rule does not discriminate"
        )

    if failures:
        print("acc2_live_probe_scoring selftest: FAIL")
        for f in failures:
            print(f" - {f}")
        return 1

    print("acc2_live_probe_scoring selftest: PASS")
    print(
        f"  worked example (#454): observed={observed:.3f} chance_mean={mean:.3f} "
        f"chance_stdev={stdev:.3f} chance_relative_bound={bounds['chance_relative_bound']:.3f} "
        f"literal_bound={bounds['literal_bound']:.3f} -> PASS"
    )
    print(
        f"  control (above-chance): observed={observed_high:.3f} "
        f"chance_relative_bound={bounds_high['chance_relative_bound']:.3f} "
        f"literal_bound={bounds_high['literal_bound']:.3f} -> correctly FAILS"
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(selftest())
    print(__doc__)
    sys.exit(0)
