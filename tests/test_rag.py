"""A2 retrieval: chunking, BM25, rank fusion and hybrid search (fake embedder; no Ollama needed)."""
from vnsoc.run import rag


def test_chunks_keep_pages_and_overlap():
    pages = (" ".join(f"a{i}" for i in range(10)), " ".join(f"b{i}" for i in range(10)))
    ch = rag.chunk_pages("2760/2023", pages, words=8, overlap=2)
    assert ch[0]["page_first"] == 1 and ch[0]["page_last"] == 1 and len(ch[0]["text"].split()) == 8
    assert ch[1]["text"].split()[:2] == ch[0]["text"].split()[-2:]                     # overlap of 2 words
    assert ch[-1]["page_last"] == 2 and all(c["doc"] == "2760/2023" for c in ch)


def test_bm25_and_rrf():
    bm = rag.BM25([rag.tokens("liều paracetamol trẻ em"), rag.tokens("truyền dịch sốc dengue"), rag.tokens("paracetamol")])
    s = bm.scores(rag.tokens("paracetamol trẻ em"))
    assert s[0] > s[2] > s[1] == 0.0
    assert rag.rrf([[0, 1, 2], [2, 0]])[0][0] == 0                                   # first in both lists wins


def test_hybrid_search_with_fake_embedder():
    chunks = [{"chunk_id": f"C{i:05d}", "doc": "d", "page_first": i + 1, "page_last": i + 1, "text": t}
              for i, t in enumerate(["liều paracetamol 10 mg/kg", "truyền Ringer lactat sốc dengue", "tiêm vắc xin sởi"])]

    def fake(texts):
        vocab = ["paracetamol", "dengue", "sởi"]
        return [[1.0 if w in t.lower() else 0.0 for w in vocab] for t in texts], 0

    idx = rag.Index(chunks, [fake([c["text"]])[0][0] for c in chunks], embedder=fake)
    hits = idx.search("dịch truyền trong sốc dengue", k=2)
    assert hits[0]["chunk_id"] == "C00001" and len(hits) == 2


def test_gold_chunk_definition():
    from vnsoc.analysis.retrieval_eval import gold_ids

    chunks = [{"chunk_id": "C00000", "doc": "d", "page_first": 3, "page_last": 4, "text": "truyền Ringer lactat 15 ml/kg/giờ trong 1 giờ đầu"},
              {"chunk_id": "C00001", "doc": "d", "page_first": 5, "page_last": 5, "text": "truyền Ringer lactat 15 ml/kg/giờ trong 1 giờ đầu"},
              {"chunk_id": "C00002", "doc": "x", "page_first": 3, "page_last": 3, "text": "truyền Ringer lactat 15 ml/kg/giờ trong 1 giờ đầu"}]
    atom = {"guideline": "d", "page": 4, "span": "Ringer lactat 15 ml/kg/giờ trong 1 giờ đầu"}
    assert gold_ids(atom, chunks) == {"C00000"}                    # same document, page covered, words present
