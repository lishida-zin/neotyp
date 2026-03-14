"""フルパイプラインテスト: コーパス→ローマ字変換→解析→レポート"""
from izanagi.romaji import to_kunrei_romaji
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY, COLEMAK_DH
from izanagi.corpus import load_corpus, CorpusType
from izanagi.cli import generate_report

def test_japanese_corpus_pipeline():
    """日本語コーパス→ローマ字→解析のフルパイプライン"""
    ja_text = load_corpus(CorpusType.JAPANESE)
    romaji = to_kunrei_romaji(ja_text)
    assert len(romaji) > 50
    result = Analyzer(IZANAGI).analyze(romaji)
    assert result.total_chars > 50

def test_code_corpus_pipeline():
    """コードコーパス→解析のパイプライン"""
    code = load_corpus(CorpusType.CODE)
    result = Analyzer(IZANAGI).analyze(code)
    assert result.total_chars > 50

def test_mixed_corpus_pipeline():
    """混合コーパス→レポート生成のパイプライン"""
    ja_text = load_corpus(CorpusType.JAPANESE)
    code = load_corpus(CorpusType.CODE)
    romaji = to_kunrei_romaji(ja_text)
    mixed = romaji + code
    report = generate_report(mixed)
    assert "Izanagi" in report
    assert "QWERTY" in report

def test_izanagi_outperforms_qwerty_on_corpus():
    """コーパスデータで伊邪那岐がQWERTYを上回る"""
    ja_text = load_corpus(CorpusType.JAPANESE)
    romaji = to_kunrei_romaji(ja_text)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.sfb_rate < qw.sfb_rate
    assert iz.alternation_rate > qw.alternation_rate

def test_full_report_output():
    """フルレポートが正常に出力される"""
    ja_text = load_corpus(CorpusType.JAPANESE)
    romaji = to_kunrei_romaji(ja_text)
    code = load_corpus(CorpusType.CODE)
    mixed = romaji + code
    report = generate_report(mixed)
    # レポートに必要な情報が含まれている
    assert "SFB" in report
    assert "交互" in report or "Alternation" in report
    assert "ホーム" in report or "Home" in report
