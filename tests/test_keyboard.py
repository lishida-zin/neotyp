from izanagi.keyboard import Key, Finger, Hand, KeyboardModel

def test_key_has_position_and_finger():
    key = Key(row=1, col=3, finger=Finger.L_INDEX, hand=Hand.LEFT, effort=1.0)
    assert key.finger == Finger.L_INDEX
    assert key.hand == Hand.LEFT
    assert key.effort == 1.0

def test_keyboard_model_has_30_alpha_keys():
    model = KeyboardModel.split_58()
    assert len(model.alpha_keys) == 30

def test_same_finger_detection():
    model = KeyboardModel.split_58()
    # 同じ列のキー（人差し指上段と人差し指ホーム）はsame finger
    left_index_upper = model.alpha_keys[3]   # col=3, row=0
    left_index_home = model.alpha_keys[8]    # col=3, row=1
    assert model.is_same_finger(left_index_upper, left_index_home)

def test_different_finger_detection():
    model = KeyboardModel.split_58()
    left_index = model.alpha_keys[8]   # L_INDEX home
    left_middle = model.alpha_keys[7]  # L_MIDDLE home
    assert not model.is_same_finger(left_index, left_middle)

def test_same_hand_detection():
    model = KeyboardModel.split_58()
    k1 = model.alpha_keys[0]  # left pinky
    k2 = model.alpha_keys[3]  # left index
    assert model.is_same_hand(k1, k2)

def test_different_hand_detection():
    model = KeyboardModel.split_58()
    k_left = model.alpha_keys[0]    # left hand
    k_right = model.alpha_keys[15]  # right hand
    assert not model.is_same_hand(k_left, k_right)
