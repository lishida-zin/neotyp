from dataclasses import dataclass

from izanagi.keyboard import Finger, Hand, Key, KeyboardModel


@dataclass
class Layout:
    name: str
    char_to_key: dict[str, Key]
    keyboard: KeyboardModel

    def get_finger(self, char: str) -> Finger:
        return self.char_to_key[char].finger

    def get_hand(self, char: str) -> Hand:
        return self.char_to_key[char].hand

    def is_same_finger(self, c1: str, c2: str) -> bool:
        if c1 not in self.char_to_key or c2 not in self.char_to_key:
            return False
        return self.char_to_key[c1].finger == self.char_to_key[c2].finger

    def is_same_hand(self, c1: str, c2: str) -> bool:
        if c1 not in self.char_to_key or c2 not in self.char_to_key:
            return False
        return self.char_to_key[c1].hand == self.char_to_key[c2].hand


def _build_layout(name: str, mapping: dict[str, int]) -> Layout:
    """文字->物理キーインデックスのマッピングからLayoutを構築"""
    kb = KeyboardModel.split_58()
    char_to_key = {}
    for char, idx in mapping.items():
        char_to_key[char] = kb.alpha_keys[idx]
    return Layout(name=name, char_to_key=char_to_key, keyboard=kb)


# 伊邪那岐配列
# 左手: 上段 x(0) l(1) c(2) e(3) f(4)
#       ホーム o(5) u(6) i(7) a(8) v(9)
#       下段 q(10) ,(11) j(12) .(13) -(14)
# 右手: 上段 h(15) s(16) t(17) b(18) w(19)
#       ホーム d(20) n(21) k(22) y(23) r(24)
#       下段 p(25) m(26) ;(27) g(28) z(29)
IZANAGI = _build_layout("Izanagi", {
    "x": 0, "l": 1, "c": 2, "e": 3, "f": 4,
    "o": 5, "u": 6, "i": 7, "a": 8, "v": 9,
    "q": 10, "j": 12,
    "h": 15, "s": 16, "t": 17, "b": 18, "w": 19,
    "d": 20, "n": 21, "k": 22, "y": 23, "r": 24,
    "p": 25, "m": 26, "g": 28, "z": 29,
})

# QWERTY配列
QWERTY = _build_layout("QWERTY", {
    "q": 0, "w": 1, "e": 2, "r": 3, "t": 4,
    "a": 5, "s": 6, "d": 7, "f": 8, "g": 9,
    "z": 10, "x": 11, "c": 12, "v": 13, "b": 14,
    "y": 15, "u": 16, "i": 17, "o": 18, "p": 19,
    "h": 20, "j": 21, "k": 22, "l": 23,
    "n": 26, "m": 27,
})

# Colemak-DH配列
COLEMAK_DH = _build_layout("Colemak-DH", {
    "q": 0, "w": 1, "f": 2, "p": 3, "b": 4,
    "a": 5, "r": 6, "s": 7, "t": 8, "g": 9,
    "z": 10, "x": 11, "c": 12, "d": 13, "v": 14,
    "j": 15, "l": 16, "u": 17, "y": 18,
    "k": 20, "n": 21, "e": 22, "i": 23, "o": 24,
    "m": 26, "h": 27,
})
