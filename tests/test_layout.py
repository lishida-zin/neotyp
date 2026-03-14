from izanagi.layout import Layout, IZANAGI, QWERTY
from izanagi.keyboard import Finger, Hand

def test_layout_maps_all_26_letters():
    for c in "abcdefghijklmnopqrstuvwxyz":
        assert c in IZANAGI.char_to_key, f"Missing: {c}"

def test_izanagi_a_is_left_index_home():
    key = IZANAGI.char_to_key["a"]
    assert key.row == 1
    assert key.col == 3
    assert key.finger == Finger.L_INDEX

def test_izanagi_n_is_right_index_home():
    key = IZANAGI.char_to_key["n"]
    assert key.row == 1
    assert key.col == 6
    assert key.finger == Finger.R_INDEX

def test_izanagi_vowels_on_left():
    for v in "aeiou":
        assert IZANAGI.get_hand(v) == Hand.LEFT, f"Vowel {v} should be on left hand"

def test_izanagi_consonants_on_right():
    jp_consonants = "nksthrmdbgywpz"
    for c in jp_consonants:
        assert IZANAGI.get_hand(c) == Hand.RIGHT, f"Consonant {c} should be on right hand"

def test_qwerty_layout_exists():
    assert "a" in QWERTY.char_to_key
    assert QWERTY.name == "QWERTY"

def test_layout_get_finger():
    assert IZANAGI.get_finger("a") == Finger.L_INDEX
    assert IZANAGI.get_finger("n") == Finger.R_INDEX

def test_is_same_finger():
    # a と e は伊邪那岐で同じ人差し指列
    assert IZANAGI.is_same_finger("a", "e")
    # a と i は違う指
    assert not IZANAGI.is_same_finger("a", "i")
