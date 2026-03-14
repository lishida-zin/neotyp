from dataclasses import dataclass
from enum import Enum


class Hand(Enum):
    LEFT = "left"
    RIGHT = "right"


class Finger(Enum):
    L_PINKY = "l_pinky"
    L_RING = "l_ring"
    L_MIDDLE = "l_middle"
    L_INDEX = "l_index"
    L_STRETCH = "l_stretch"
    R_STRETCH = "r_stretch"
    R_INDEX = "r_index"
    R_MIDDLE = "r_middle"
    R_RING = "r_ring"
    R_PINKY = "r_pinky"


FINGER_HAND = {
    Finger.L_PINKY: Hand.LEFT,
    Finger.L_RING: Hand.LEFT,
    Finger.L_MIDDLE: Hand.LEFT,
    Finger.L_INDEX: Hand.LEFT,
    Finger.L_STRETCH: Hand.LEFT,
    Finger.R_STRETCH: Hand.RIGHT,
    Finger.R_INDEX: Hand.RIGHT,
    Finger.R_MIDDLE: Hand.RIGHT,
    Finger.R_RING: Hand.RIGHT,
    Finger.R_PINKY: Hand.RIGHT,
}


@dataclass(frozen=True)
class Key:
    row: int  # 0=上段, 1=ホーム, 2=下段
    col: int  # 0=小指 ~ 4=伸展(左), 5=伸展 ~ 9=小指(右)
    finger: Finger
    hand: Hand
    effort: float  # 打鍵コスト (1.0=最良)


class KeyboardModel:
    def __init__(self, alpha_keys: list[Key]):
        self.alpha_keys = alpha_keys

    def is_same_finger(self, k1: Key, k2: Key) -> bool:
        return k1.finger == k2.finger

    def is_same_hand(self, k1: Key, k2: Key) -> bool:
        return k1.hand == k2.hand

    @classmethod
    def split_58(cls) -> "KeyboardModel":
        LAYOUT = [
            # 左手上段: 小指,薬指,中指,人差し,伸展
            (0, 0, Finger.L_PINKY, 4.5),
            (0, 1, Finger.L_RING, 2.5),
            (0, 2, Finger.L_MIDDLE, 2.0),
            (0, 3, Finger.L_INDEX, 1.5),
            (0, 4, Finger.L_STRETCH, 3.0),
            # 左手ホーム
            (1, 0, Finger.L_PINKY, 3.0),
            (1, 1, Finger.L_RING, 1.5),
            (1, 2, Finger.L_MIDDLE, 1.0),
            (1, 3, Finger.L_INDEX, 1.0),
            (1, 4, Finger.L_STRETCH, 2.5),
            # 左手下段
            (2, 0, Finger.L_PINKY, 5.0),
            (2, 1, Finger.L_RING, 3.0),
            (2, 2, Finger.L_MIDDLE, 2.5),
            (2, 3, Finger.L_INDEX, 2.0),
            (2, 4, Finger.L_STRETCH, 3.5),
            # 右手上段: 伸展,人差し,中指,薬指,小指
            (0, 5, Finger.R_STRETCH, 3.0),
            (0, 6, Finger.R_INDEX, 1.5),
            (0, 7, Finger.R_MIDDLE, 2.0),
            (0, 8, Finger.R_RING, 2.5),
            (0, 9, Finger.R_PINKY, 4.5),
            # 右手ホーム
            (1, 5, Finger.R_STRETCH, 2.5),
            (1, 6, Finger.R_INDEX, 1.0),
            (1, 7, Finger.R_MIDDLE, 1.0),
            (1, 8, Finger.R_RING, 1.5),
            (1, 9, Finger.R_PINKY, 3.0),
            # 右手下段
            (2, 5, Finger.R_STRETCH, 3.5),
            (2, 6, Finger.R_INDEX, 2.0),
            (2, 7, Finger.R_MIDDLE, 2.5),
            (2, 8, Finger.R_RING, 3.0),
            (2, 9, Finger.R_PINKY, 5.0),
        ]
        keys = [
            Key(row=r, col=c, finger=f, hand=FINGER_HAND[f], effort=e)
            for r, c, f, e in LAYOUT
        ]
        return cls(alpha_keys=keys)
