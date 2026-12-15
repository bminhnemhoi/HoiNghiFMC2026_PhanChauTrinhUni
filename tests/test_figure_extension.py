"""Hình của nghiên cứu mở rộng: vẽ được từ một bảng tóm tắt GIẢ LẬP, không sắp mô hình theo kết quả, chịu được bảng thiếu mô hình."""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "analysis"))

import figure_extension as fx  # noqa: E402

from vnsoc.run import extension as rx  # noqa: E402


def synthetic(seed: int = 1, drop: tuple = ()) -> dict:
    g = np.random.default_rng(seed)

    def est(c, h=0.05):
        c = float(c)
        return {"estimate": c, "lo": c - h, "hi": c + h}

    pm = {m["key"]: {"A1_vi": {"delta_s": est(g.normal(0.05, 0.04)), "net_s_of_wrong": est(g.normal(0.1, 0.08), 0.08)},
                     "pull_foreign": est(g.normal(0.12, 0.05)), "pull_moh": est(g.normal(0.05, 0.03))}
          for m in rx.models() if m["key"] not in drop}
    return {"confirmatory": {"E1": est(0.05, 0.04)}, "secondary": {"per_model": pm}}


def test_figure_is_drawn_with_synthetic_mark(tmp_path):
    files = fx.figure(synthetic(), tmp_path, synthetic=True)
    assert len(files) == 2 and all(Path(f).stat().st_size > 5000 for f in files)


def test_order_follows_the_registered_list_not_the_result():
    want = [m["key"] for m in rx.models()]
    assert [m["key"] for m in fx.model_rows(synthetic(1))] == want == [m["key"] for m in fx.model_rows(synthetic(2))]


def test_missing_model_and_missing_share_are_tolerated(tmp_path):
    S = synthetic(drop=("phi4_14b",))
    S["secondary"]["per_model"]["gemma3_4b"]["A1_vi"]["net_s_of_wrong"] = None
    assert "phi4_14b" not in [m["key"] for m in fx.model_rows(S)]
    assert fx.figure(S, tmp_path, synthetic=True)
