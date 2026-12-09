"""Addendum 5 A5.6: the positive-control driver reads the Claude arm's files and reports each Claude model separately."""
import importlib.util
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("posctl_driver", ROOT / "scripts" / "analysis" / "posctl.py")
drv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drv)


def test_arm_files():
    r = Path("/x/runs")
    assert drv._arm_files("claude", r, "claude_haiku_5_5") == (r / "claude" / "raw" / "posctl_claude_haiku_5_5.jsonl",
                                                               r / "claude" / "raw" / "main_claude_haiku_5_5.jsonl")
    assert drv._arm_files("open", r, "qwen3_8b") == (r / "open" / "raw" / "posctl_qwen3_8b.jsonl",
                                                     r / "open" / "raw" / "qwen3_8b.jsonl")


def _summary(m):
    pm = {"n_graded": 240, "n_missing": 2, "pi_cued": 0.5, "pi_cued_ci": {"lo": 0.4, "hi": 0.6}, "pi_f_any": 0.55,
          "correct": 0.3, "abstain": 0.05}
    d = {"computed": True, "delta": 0.1, "ci_lo": 0.0, "ci_hi": 0.2, "n_atoms": 100}
    return {"n_atoms": 242, "per_model": {m: pm}, "pc_delta": d, "h1r": d,
            "h1c": {"computed": False, "reason": "no pair"}, "n_pairs_known": 120,
            "h1r_a1_cued": 0.1, "h1r_a1_correct": 0.8}


def test_claude_keys_per_model_never_pooled():
    K = drv.claude_keys({m: _summary(m) for m in drv.CLAUDE_MODELS})
    keys = set(K.rows)
    for sm in ("haiku", "sonnet"):
        assert f"a5.claude_pc.{sm}.pi_cued" in keys
        assert f"a5.claude_pc.{sm}.h1r.delta" in keys
        assert f"a5.claude_pc.{sm}.h1c.delta" in keys            # "not estimable" text
    assert all(k.startswith("a5.claude_pc.haiku.") or k.startswith("a5.claude_pc.sonnet.") for k in keys)
    assert not any(k.startswith("posctl.") for k in keys)
    v = K.rows["a5.claude_pc.sonnet.pi_cued"][0]
    assert math.isclose(float(v), 50.0) or math.isclose(float(v), 0.5)
