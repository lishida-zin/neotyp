from izanagi.qmk import generate_keymap

def test_keymap_contains_base_layer():
    keymap = generate_keymap()
    assert "_BASE" in keymap

def test_keymap_contains_izanagi_layout():
    keymap = generate_keymap()
    assert "KC_O" in keymap
    assert "KC_U" in keymap
    assert "KC_I" in keymap
    assert "KC_A" in keymap
    assert "KC_N" in keymap

def test_keymap_contains_nn_macro():
    keymap = generate_keymap()
    assert "NN_MACRO" in keymap

def test_keymap_contains_repeat_key():
    keymap = generate_keymap()
    assert "QK_REP" in keymap

def test_keymap_contains_symbol_layer():
    keymap = generate_keymap()
    assert "_SYM" in keymap

def test_keymap_contains_process_record():
    keymap = generate_keymap()
    assert "process_record_user" in keymap

def test_keymap_is_valid_c():
    keymap = generate_keymap()
    # 基本的なCの構造チェック
    assert "#include" in keymap
    assert "const uint16_t PROGMEM keymaps" in keymap
