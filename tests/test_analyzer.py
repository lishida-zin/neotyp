from izanagi.analyzer import Analyzer, AnalysisResult
from izanagi.layout import IZANAGI, QWERTY
from izanagi.keyboard import Finger

def test_sfb_rate_for_same_key():
    a = Analyzer(IZANAGI)
    result = a.analyze("aa")
    assert result.sfb_count == 1
    assert result.bigram_count == 1
    assert result.sfb_rate == 1.0

def test_sfb_rate_zero_for_alternating():
    a = Analyzer(IZANAGI)
    # k=右中指, a=左人差し → 別の手
    result = a.analyze("ka")
    assert result.sfb_count == 0
    assert result.sfb_rate == 0.0

def test_alternation_rate_for_japanese_cv():
    a = Analyzer(IZANAGI)
    # kakikukeko: k(R)a(L)k(R)i(L)k(R)u(L)k(R)e(L)k(R)o(L)
    result = a.analyze("kakikukeko")
    assert result.alternation_rate > 0.99

def test_finger_load_single_letter():
    a = Analyzer(IZANAGI)
    result = a.analyze("aaaaa")
    assert result.finger_load[Finger.L_INDEX] == 1.0

def test_home_row_rate():
    a = Analyzer(IZANAGI)
    # a=ホーム行, n=ホーム行
    result = a.analyze("an")
    assert result.home_row_rate == 1.0

def test_home_row_rate_mixed():
    a = Analyzer(IZANAGI)
    # s=上段, n=ホーム行
    result = a.analyze("sn")
    assert result.home_row_rate == 0.5

def test_effort_score():
    a = Analyzer(IZANAGI)
    # a=effort1.0, n=effort1.0
    result = a.analyze("an")
    assert result.avg_effort == 1.0

def test_sfb_detail_tracks_bigrams():
    a = Analyzer(IZANAGI)
    # ae は伊邪那岐で同指(左人差し)
    result = a.analyze("aeae")
    assert "ae" in result.sfb_detail
    assert result.sfb_detail["ae"] == 2

def test_ignores_non_alpha():
    a = Analyzer(IZANAGI)
    result = a.analyze("a1b2c3")
    assert result.total_chars == 3  # a, b, c のみ

def test_qwerty_higher_sfb_than_izanagi():
    text = "kakikukekosasuseso"
    iz = Analyzer(IZANAGI).analyze(text)
    qw = Analyzer(QWERTY).analyze(text)
    assert iz.sfb_rate <= qw.sfb_rate
