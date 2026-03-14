from enum import Enum
from pathlib import Path

class CorpusType(Enum):
    JAPANESE = "japanese"
    CODE = "code"
    MIXED = "mixed"

CORPUS_DIR = Path(__file__).parent.parent.parent / "corpus"

def load_corpus(corpus_type: CorpusType, ja_ratio: float = 0.7) -> str:
    if corpus_type == CorpusType.JAPANESE:
        return _load_file("sample_ja.txt")
    elif corpus_type == CorpusType.CODE:
        return _load_file("sample_code.py")
    elif corpus_type == CorpusType.MIXED:
        ja = _load_file("sample_ja.txt")
        code = _load_file("sample_code.py")
        ja_len = int(len(ja + code) * ja_ratio)
        return ja[:ja_len] + code[:len(ja + code) - ja_len]
    raise ValueError(f"Unknown corpus type: {corpus_type}")

def _load_file(filename: str) -> str:
    path = CORPUS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")
    return path.read_text(encoding="utf-8")
