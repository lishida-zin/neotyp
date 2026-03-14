from izanagi.romaji import to_kunrei_romaji

def test_hiragana_basic():
    assert to_kunrei_romaji("かきくけこ") == "kakikukeko"

def test_shi_to_si():
    assert to_kunrei_romaji("し") == "si"

def test_chi_to_ti():
    assert to_kunrei_romaji("ち") == "ti"

def test_tsu_to_tu():
    assert to_kunrei_romaji("つ") == "tu"

def test_fu_to_hu():
    assert to_kunrei_romaji("ふ") == "hu"

def test_nn():
    result = to_kunrei_romaji("ん")
    # pykakasi may output "n" or "nn" - we need "nn"
    assert result == "nn"

def test_sokuon():
    result = to_kunrei_romaji("がっこう")
    assert "kk" in result  # gakkou

def test_youon_sha_to_sya():
    result = to_kunrei_romaji("しゃ")
    assert result == "sya"

def test_youon_cha_to_tya():
    result = to_kunrei_romaji("ちゃ")
    assert result == "tya"

def test_katakana():
    result = to_kunrei_romaji("テスト")
    assert result == "tesuto"

def test_vowels_only():
    assert to_kunrei_romaji("あいうえお") == "aiueo"
