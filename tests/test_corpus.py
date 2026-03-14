from izanagi.corpus import load_corpus, CorpusType

def test_load_japanese_corpus():
    text = load_corpus(CorpusType.JAPANESE)
    assert len(text) > 100
    assert isinstance(text, str)

def test_load_code_corpus():
    text = load_corpus(CorpusType.CODE)
    assert len(text) > 100
    assert "def" in text or "class" in text

def test_load_mixed_corpus():
    text = load_corpus(CorpusType.MIXED, ja_ratio=0.7)
    assert len(text) > 0
