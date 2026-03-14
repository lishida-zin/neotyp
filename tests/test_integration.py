"""日本語テキストを使った統合テスト"""
from izanagi.romaji import to_kunrei_romaji
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY, COLEMAK_DH

JA_TEXT = "今日は天気がいいので散歩に出かけました。先生が感謝の気持ちを伝えてくださいました。"

def test_romaji_then_analyze():
    """ローマ字変換→解析のパイプラインが動作する"""
    romaji = to_kunrei_romaji(JA_TEXT)
    assert len(romaji) > 0
    result = Analyzer(IZANAGI).analyze(romaji)
    assert result.total_chars > 0
    assert result.bigram_count > 0

def test_japanese_sfb_rate_reasonable():
    """日本語テキストでSFB率が妥当な範囲"""
    romaji = to_kunrei_romaji(JA_TEXT)
    result = Analyzer(IZANAGI).analyze(romaji)
    # ん専用キー未使用時でも8%以下を期待（実測 ~6%）
    assert result.sfb_rate < 0.08, f"SFB rate too high: {result.sfb_rate:.2%}"

def test_japanese_alternation_rate():
    """日本語テキストで交互打鍵率が高い"""
    romaji = to_kunrei_romaji(JA_TEXT)
    result = Analyzer(IZANAGI).analyze(romaji)
    # CV構造による高い交互打鍵率を期待
    assert result.alternation_rate > 0.55, f"Alternation too low: {result.alternation_rate:.2%}"

def test_izanagi_beats_qwerty_sfb():
    """伊邪那岐がQWERTYよりSFB率で優れている"""
    romaji = to_kunrei_romaji(JA_TEXT)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.sfb_rate < qw.sfb_rate, (
        f"Izanagi({iz.sfb_rate:.2%}) should beat QWERTY({qw.sfb_rate:.2%})"
    )

def test_izanagi_beats_qwerty_alternation():
    """伊邪那岐がQWERTYより交互打鍵率で優れている"""
    romaji = to_kunrei_romaji(JA_TEXT)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.alternation_rate > qw.alternation_rate

def test_izanagi_beats_qwerty_home_row():
    """伊邪那岐がQWERTYよりホーム行使用率で優れている"""
    romaji = to_kunrei_romaji(JA_TEXT)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.home_row_rate > qw.home_row_rate

def test_izanagi_beats_colemak_alternation_japanese():
    """日本語では伊邪那岐がColemak-DHより交互打鍵率で優れている"""
    romaji = to_kunrei_romaji(JA_TEXT)
    iz = Analyzer(IZANAGI).analyze(romaji)
    cm = Analyzer(COLEMAK_DH).analyze(romaji)
    assert iz.alternation_rate > cm.alternation_rate, (
        f"Izanagi({iz.alternation_rate:.2%}) should beat Colemak-DH({cm.alternation_rate:.2%}) for Japanese"
    )

def test_code_text_analysis():
    """プログラミングテキストでも解析できる"""
    code = "def create_user(name): return {'name': name, 'email': email}"
    result = Analyzer(IZANAGI).analyze(code)
    assert result.total_chars > 0
    assert result.sfb_rate < 0.15  # コードでも15%以下
