"""_common.py -- shared harness for the ACC-1..ACC-14 acceptance fixtures (`conductor.py acc`,
REQ-C1-16). Not itself an ACC id; imported by every `ACC-N/fixture.py`.

purpose: every fixture needs the same three things: an isolated `CLAUDE_PLUGIN_DATA` temp root
  (never the real one), a `call(argv)` wrapper around `conductor.py`'s own `main()` that captures
  stdout/exit-code exactly the way a real Bash-invoked subprocess would present them to a SKILL
  body, and small builders for stubbed Position/Ledger returns. Kept here once rather than
  duplicated fourteen times (this repo's own "one script, many callers" discipline, D2, extended
  to fixtures).
owner: rsi
verified: 2026-09-03
decision-refs: ratified-design-rsi C2, C4; spec-rsi REQ-C1-16; corpus section 10.1
invariants: `Harness` never touches the real `${CLAUDE_PLUGIN_DATA}`; every temp root is removed
  in `Harness.cleanup()`; `call()` never lets a subprocess-style exception escape uncaught, a
  fixture's own assertions decide pass/fail, never an unhandled traceback.
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(SCRIPT_DIR))


class Harness:
    def __init__(self, conductor_mod):
        self.conductor = conductor_mod
        self.tmp_root = Path(tempfile.mkdtemp(prefix="rsi_acc_"))
        self._old_env = dict(os.environ)
        os.environ["CLAUDE_PLUGIN_DATA"] = str(self.tmp_root)
        os.environ.pop("RSI_RUN_ID", None)
        self.run_dir = None

    def cleanup(self):
        os.environ.clear()
        os.environ.update(self._old_env)
        shutil.rmtree(self.tmp_root, ignore_errors=True)

    def call(self, argv):
        buf_out, buf_err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
            code = self.conductor.main(["conductor.py"] + argv)
        return code, buf_out.getvalue(), buf_err.getvalue()

    def call_json(self, argv):
        code, out, err = self.call(argv)
        try:
            data = json.loads(out)
        except Exception:
            data = None
        return code, data, err

    def init(self, problem_text, n=3, seed="42", config=None):
        problem_path = self.tmp_root / "problem.txt"
        problem_path.write_text(problem_text)
        argv = ["init", "--problem", str(problem_path), "--n", str(n), "--seed", str(seed)]
        if config is not None:
            config_path = self.tmp_root / "config.json"
            config_path.write_text(json.dumps(config))
            argv += ["--config", str(config_path)]
        code, data, err = self.call_json(argv)
        assert code == 0, f"init failed: {err}"
        self.run_dir = Path(data["run"])
        os.environ["RSI_RUN_ID"] = self.run_dir.name
        return self.run_dir

    def compose_team(self, phase, n=None, extra_adversary=False):
        argv = ["stances", "--run", str(self.run_dir), "--phase", phase]
        if n:
            argv += ["--n", str(n)]
        if extra_adversary:
            argv += ["--extra-adversary"]
        code, data, err = self.call_json(argv)
        assert code == 0, f"stances failed: {err}"
        return data["roster"]

    def submit(self, phase, round_, pid, position):
        ret_path = self.tmp_root / f"_ret_{phase}_{round_}_{pid}.json"
        ret_path.write_text(json.dumps(position))
        return self.call(["ingest", "--run", str(self.run_dir), "--phase", phase, "--round", str(round_), "--recipient", pid, "--return", str(ret_path)])

    def run_round(self, phase, round_, positions):
        """positions: {pid: position_dict}. Ingests each, relays, computes the Verdict. Returns
        (verdict_dict, ingest_results: {pid: (code, out, err)})."""
        ingest_results = {}
        for pid, pos in positions.items():
            ingest_results[pid] = self.submit(phase, round_, pid, pos)
        code, out, err = self.call(["relay", "--run", str(self.run_dir), "--phase", phase, "--round", str(round_)])
        assert code == 0, f"relay failed round {round_}: {err}"
        code, out, err = self.call(["verdict", "--run", str(self.run_dir), "--phase", phase, "--round", str(round_)])
        assert code == 0, f"verdict failed round {round_}: {err}"
        verdict_path = self.run_dir / self.conductor.PHASE_DIRNAME[phase] / "rounds" / str(round_) / "verdict.json"
        return json.loads(verdict_path.read_text()), ingest_results

    def field_for(self, phase, round_, pid):
        path = self.run_dir / self.conductor.PHASE_DIRNAME[phase] / "rounds" / str(round_) / "field" / f"{pid}.json"
        return json.loads(path.read_text()) if path.exists() else None


def mk_claim(local_id, statement, load_bearing=True, evidence=None, confidence=0.7, falsifier="A falsifier that would disprove this."):
    return {
        "id": local_id, "statement": statement, "confidence": confidence,
        "evidence": evidence if evidence is not None else [{"kind": "derivation", "ref": "reasoning", "captured_at": "2026-09-04"}],
        "falsifier": falsifier, "load_bearing": load_bearing,
    }


def mk_position(round_, thesis="A thesis.", claims=None, agreement_vector=None, objections=None,
                verifications=None, concessions=None, abstain_reasons=None, round0_contract=None,
                what_would_change_my_mind=None):
    pos = {
        "round": round_, "thesis": thesis, "claims": claims or [],
        "agreement_vector": agreement_vector or {}, "abstain_reasons": abstain_reasons or {},
        "objections": objections or [], "verifications": verifications or [],
        "concessions": concessions or [], "what_would_change_my_mind": what_would_change_my_mind or [],
        "open_questions": [],
    }
    if round0_contract:
        pos["round0_contract"] = round0_contract
    return pos


def mk_ledger(initial_thesis="A thesis.", final_thesis="A thesis.", concessions=None, survivals=None,
              why_final_superior="Not superior; held.", residual_risks_accepted=None):
    return {
        "initial_thesis": initial_thesis, "final_thesis": final_thesis,
        "concessions": concessions or [], "survivals": survivals or [],
        "why_final_superior": why_final_superior,
        "residual_risks_accepted": residual_risks_accepted or [],
    }
