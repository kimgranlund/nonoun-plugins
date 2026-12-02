#!/usr/bin/env python3
"""run_dir.py selftest, shared run-directory resolution for RSI's hook scripts.

purpose: every RSI hook that touches run-scoped plugin data (validate.py's `hook` subcommand,
  hooks/checkpoint.py, hooks/spawn_log.py) needs the same answer to "which run is this": read
  RSI_RUN_ID from the environment if a conductor has set it, else fall back to the most recently
  modified `${CLAUDE_PLUGIN_DATA}/runs/<run-id>/` directory, else there is no run to log against
  and every caller no-ops rather than guessing or raising. One implementation, three callers,
  this repo's own "one script, two callers" discipline (idr-0001, D2) extended to a shared helper
  module rather than three copies of the same fallback. RSI_RUN_ID is a convention this ticket
  introduces for forward compatibility; no conductor sets it yet (`council-convene` ships in
  #323), so every caller's default path today is the newest-run-dir fallback.
  `resolve_run_dir_strict()` (ticket #567) is a second, narrower resolver for a different class
  of caller: `deny_lateral.py` and `deny_framer_fetch.py` use the resolved run directory to
  decide whether THIS call's caller is a live council participant, a security-relevant decision
  where "newest run directory by mtime" is the wrong signal -- a session sharing
  CLAUDE_PLUGIN_DATA with a past, finished-but-unarchived council run (phase2/spawns is never
  archived by design) would otherwise silently inherit that stale run and be denied for
  something it has nothing to do with (#529 residual, #567). The logging callers
  (spawn_log.py, checkpoint.py, validate.py's `hook` subcommand) keep the mtime-fallback
  `resolve_run_dir()` unconditionally: a log entry attributed to the wrong run is a data-quality
  nit there, not a security-relevant mistake.
owner: rsi
verified: 2026-09-04
decision-refs: ratified-design-rsi C2, C9, C12; spec-rsi REQ-C1-14; corpus S9 (FR-PER-1, FR-PER-3);
  #529 residual note 3, #567
invariants: never raises; resolve_run_dir() returns None whenever CLAUDE_PLUGIN_DATA is unset,
  the runs/ directory does not exist, or it exists but is empty, so every caller has a documented
  no-op path rather than a guess or a crash; RSI_RUN_ID, when set, is trusted without checking the
  directory actually exists (a caller that needs the directory to exist creates it itself, via
  mkdir(parents=True, exist_ok=True), never treats a missing directory as "no run");
  resolve_run_dir_strict() returns a run directory ONLY when RSI_RUN_ID is explicitly set in the
  environment, None otherwise -- no mtime fallback, ever, so a caller using it can never inherit
  a stale run it was never told about.
"""
import os
import sys
from pathlib import Path


def plugin_data_dir():
    """${CLAUDE_PLUGIN_DATA} as a Path, or None if the env var is unset/empty."""
    raw = os.environ.get("CLAUDE_PLUGIN_DATA", "")
    return Path(raw) if raw else None


def resolve_run_id():
    """RSI_RUN_ID from the environment if set, else the newest runs/<id> directory's own name by
    mtime, else None. Never raises."""
    env_id = os.environ.get("RSI_RUN_ID", "").strip()
    if env_id:
        return env_id
    data_dir = plugin_data_dir()
    if data_dir is None:
        return None
    runs_dir = data_dir / "runs"
    try:
        candidates = [p for p in runs_dir.iterdir() if p.is_dir()]
    except Exception:
        return None
    if not candidates:
        return None
    newest = max(candidates, key=lambda p: p.stat().st_mtime)
    return newest.name


def resolve_run_dir():
    """The Path to the resolved run's directory (`${CLAUDE_PLUGIN_DATA}/runs/<run-id>/`), or None
    if no run can be resolved. Does not create the directory; a caller that writes into it is
    responsible for its own mkdir."""
    data_dir = plugin_data_dir()
    if data_dir is None:
        return None
    run_id = resolve_run_id()
    if run_id is None:
        return None
    return data_dir / "runs" / run_id


def resolve_run_dir_strict():
    """The Path to the resolved run's directory, but ONLY when RSI_RUN_ID is explicitly set in
    the environment -- None in every other case, including every case where resolve_run_dir()
    would otherwise fall back to the newest runs/<id> directory by mtime. For a caller deciding
    whether THIS call's caller is a live council participant (deny_lateral.py,
    deny_framer_fetch.py), the mtime fallback is the wrong signal: a session that never had
    RSI_RUN_ID set has no business being attributed to somebody else's past run just because
    that run's directory happens to be the newest one sitting under CLAUDE_PLUGIN_DATA. Never
    raises."""
    env_id = os.environ.get("RSI_RUN_ID", "").strip()
    if not env_id:
        return None
    data_dir = plugin_data_dir()
    if data_dir is None:
        return None
    return data_dir / "runs" / env_id


def selftest():
    import tempfile
    import time

    failures = []
    old_env = dict(os.environ)
    try:
        with tempfile.TemporaryDirectory() as td:
            os.environ.pop("RSI_RUN_ID", None)
            os.environ["CLAUDE_PLUGIN_DATA"] = td

            # Negative control: no runs/ directory at all -> None.
            if resolve_run_dir() is not None:
                failures.append("negative control: no runs dir did not resolve to None")

            runs = Path(td) / "runs"
            runs.mkdir()
            (runs / "run-a").mkdir()
            time.sleep(0.01)
            (runs / "run-b").mkdir()

            got = resolve_run_dir()
            if got is None or got.name != "run-b":
                failures.append(f"newest-mtime fallback picked {got!r}, expected run-b")

            # Negative control: resolve_run_dir_strict() must NOT take the mtime fallback even
            # though resolve_run_dir() just did, above, on the identical fixture -- RSI_RUN_ID is
            # explicitly unset here (popped, not just absent by accident).
            os.environ.pop("RSI_RUN_ID", None)
            got_strict_no_env = resolve_run_dir_strict()
            if got_strict_no_env is not None:
                failures.append(
                    f"negative control: resolve_run_dir_strict() took the mtime fallback, "
                    f"got {got_strict_no_env!r}, expected None"
                )

            os.environ["RSI_RUN_ID"] = "run-a"
            got2 = resolve_run_dir()
            if got2 is None or got2.name != "run-a":
                failures.append(f"RSI_RUN_ID override picked {got2!r}, expected run-a")

            # Positive control: resolve_run_dir_strict() with RSI_RUN_ID explicitly set resolves
            # to that exact run, same fixture.
            got_strict = resolve_run_dir_strict()
            if got_strict is None or got_strict.name != "run-a":
                failures.append(f"resolve_run_dir_strict() with RSI_RUN_ID set picked {got_strict!r}, expected run-a")

            os.environ.pop("CLAUDE_PLUGIN_DATA", None)
            os.environ.pop("RSI_RUN_ID", None)
            # Negative control: no CLAUDE_PLUGIN_DATA at all -> None.
            if resolve_run_dir() is not None:
                failures.append("negative control: no CLAUDE_PLUGIN_DATA did not resolve to None")
            if resolve_run_dir_strict() is not None:
                failures.append("negative control: resolve_run_dir_strict() with no CLAUDE_PLUGIN_DATA did not resolve to None")
    finally:
        os.environ.clear()
        os.environ.update(old_env)

    if failures:
        print("run_dir selftest: FAIL")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("run_dir selftest: PASS")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "selftest":
        return selftest()
    print("usage: run_dir.py selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
