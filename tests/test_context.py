"""Context enrichment rows (vnsoc.match.context): applied only when every check passes."""
from vnsoc.match import context as C


def _atom(**kw):
    a = {"atom_id": "A-1", "guideline": "1/2026", "page": 3, "span": "s", "value_kind": "drugs",
         "vn": [{"key_drugs": ["amoxicillin"]}], "extraction": {}}
    a.update(kw)
    return a


def ok_verify(atom, root, syn, combos):
    return {"ok": atom["span"] != "không có", "reason": "span không có ở trang"}


def test_row_applied_only_when_all_checks_pass():
    nb = {"context": "trẻ em", "page": 4, "span": "trẻ em: ampicillin", "values": [{"key_drugs": ["ampicillin"]}]}
    good = {"atom_id": "A-1", "moh_neighbour": [nb], "required_terms": {"age": {"vi": ["người lớn"], "en": ["adult"]}},
            "moh_scope": "preferred", "acuity": "not_high"}
    out = C.apply(_atom(), {"A-1": good}, verify=ok_verify)
    assert out["moh_neighbour"] == [nb] and out["moh_scope"] == "preferred" and out["acuity"] == "not_high"
    bad_span = dict(good, moh_neighbour=[dict(nb, span="không có")])
    out2 = C.apply(_atom(), {"A-1": bad_span}, verify=ok_verify)
    assert "moh_neighbour" not in out2 and "span không có" in out2["extraction"]["context_problems"][0]
    assert C.check_row(_atom(), dict(good, moh_scope=None), verify=ok_verify)            # drugs need a scope
    assert C.check_row(_atom(value_kind="num"), dict(good, moh_scope="preferred"), verify=ok_verify)
    assert C.check_row(_atom(), dict(good, acuity="medium"), verify=ok_verify)
    assert C.check_row(_atom(), dict(good, required_terms={"age": ["adult"]}), verify=ok_verify)
    assert C.check_row(_atom(), dict(good, moh_neighbour=[{"context": "x", "page": 4, "span": "y", "values": []}]),
                       verify=ok_verify)                                                   # schema: values min 1
