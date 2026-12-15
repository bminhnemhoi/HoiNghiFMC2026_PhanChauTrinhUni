"""Unlocking event of the main-study outputs (Addendum 4 Annex A §6; review M2 round 2 rev-editor#2, rev-methods#10)."""
import pytest

from vnsoc.analysis import unlock


def _setup(root, returned: dict[str, int]):
    d = root / "review" / "coauthor_check"
    (d / "returned").mkdir(parents=True)
    rows = ["item_id,part,reviewer,overlap,primary,est_minutes"]
    rows += [f"A{i:03d},A,thong,0,1,2.0" for i in range(3)] + [f"B{i:03d},B,huong,0,1,1.0" for i in range(2)]
    (d / "assignment.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    for rv, n in returned.items():
        (d / "returned" / f"{rv}.csv").write_text("item_id,answer\n" + "".join(f"x{i},1\n" for i in range(n)),
                                                  encoding="utf-8")
    (root / "state" / "gates").mkdir(parents=True)


@pytest.fixture
def fake_root(tmp_path, monkeypatch):
    from vnsoc.paths import paths

    monkeypatch.setattr(unlock, "_root", lambda root=None: tmp_path)
    monkeypatch.setattr("vnsoc.state.now", lambda: "2026-12-05T10:00:00+07:00")
    return tmp_path, paths


def test_locked_until_both_complete_or_deadline(fake_root):
    root, _ = fake_root
    _setup(root, {"thong": 3})                      # huong missing
    with pytest.raises(unlock.Locked):
        unlock.unlock(today="2026-12-05")
    with pytest.raises(unlock.Locked):
        unlock.require_unlocked()
    rec = unlock.unlock(today=unlock.UNLOCK_DEADLINE)      # deadline reached: fallback of Annex A §9
    assert rec["unlocked"] and rec["fallback_applies"] and rec["reason"] == "fallback_annex_A_9"
    assert unlock.require_unlocked()["reason"] == "fallback_annex_A_9"
    # the first event wins: a later complete import does not move it
    (root / "review" / "coauthor_check" / "returned" / "huong.csv").write_text("item_id\nx\ny\n", encoding="utf-8")
    assert unlock.unlock(today="2026-12-20")["reason"] == "fallback_annex_A_9"


def test_unlock_when_both_imported(fake_root):
    root, _ = fake_root
    _setup(root, {"thong": 3, "huong": 2})
    rec = unlock.unlock(today="2026-12-05")
    assert rec["reason"] == "coauthor_check_imported" and not rec["fallback_applies"]
    assert rec["coauthor"]["thong"]["complete"] and rec["coauthor"]["huong"]["assigned"] == 2


def test_main_output_paths(fake_root):
    root, _ = fake_root
    assert unlock.is_main_output(root / "data" / "runs" / "open" / "qwen3_8b.jsonl.gz")
    assert unlock.is_main_output(root / "data" / "runs" / "claude" / "raw" / "main_claude_haiku_5_5.jsonl")
    assert unlock.is_main_output(root / "data" / "runs" / "claude" / "raw" / "posctl_claude_sonnet_5_5.jsonl")
    assert not unlock.is_main_output(root / "data" / "runs" / "bench_modal_2026-11-18" / "raw" / "x.jsonl")
    assert not unlock.is_main_output(root / "data" / "runs" / "claude" / "raw" / "smoke2_x.jsonl")
