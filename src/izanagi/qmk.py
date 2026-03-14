"""QMK keymap generator for the Izanagi layout on Lily58."""


def generate_keymap() -> str:
    """Generate a QMK keymap.c string for Lily58 with the Izanagi layout."""
    return _KEYMAP_TEMPLATE


_KEYMAP_TEMPLATE = r"""#include QMK_KEYBOARD_H

// --- Layer definitions ---
enum layers {
    _BASE,
    _SYM,
    _NUM,
    _FUN,
};

// --- Custom keycodes ---
enum custom_keycodes {
    NN_MACRO = SAFE_RANGE,
};

// --- Tap-hold aliases ---
#define NUM_TAB  LT(_NUM, KC_TAB)
#define SYM_L    MO(_SYM)
#define FUN_DEL  LT(_FUN, KC_DEL)

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {

    /* _BASE  – Izanagi layout
     * ,-----------------------------------------. ,-----------------------------------------.
     * | ESC  |  X   |  L   |  C   |  E   |  F   | |  H   |  S   |  T   |  B   |  W   | BSPC |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * | TAB  |  O   |  U   |  I   |  A   |  V   | |  D   |  N   |  K   |  Y   |  R   | BSLS |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * | LSFT |  Q   |  ,   |  J   |  .   |  -   | |  P   |  M   |  ;   |  G   |  Z   | RSFT |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     *                       |NUM/TAB| SPC |SYM  |NN| |QK_REP|SYM  | ENT |FUN/DEL|
     *                       `----------------------------' `----------------------------'
     */
    [_BASE] = LAYOUT(
        KC_ESC,  KC_X,    KC_L,    KC_C,    KC_E,    KC_F,               KC_H,    KC_S,    KC_T,    KC_B,    KC_W,    KC_BSPC,
        KC_TAB,  KC_O,    KC_U,    KC_I,    KC_A,    KC_V,               KC_D,    KC_N,    KC_K,    KC_Y,    KC_R,    KC_BSLS,
        KC_LSFT, KC_Q,    KC_COMM, KC_J,    KC_DOT,  KC_MINS,            KC_P,    KC_M,    KC_SCLN, KC_G,    KC_Z,    KC_RSFT,
                                    NUM_TAB, KC_SPC,  SYM_L,  NN_MACRO,  QK_REP,  SYM_L,   KC_ENT,  FUN_DEL
    ),

    /* _SYM  – Symbol layer
     * ,-----------------------------------------. ,-----------------------------------------.
     * |      |  ^   |  <   |  (   |  {   |  ~   | |  `   |  }   |  )   |  >   |  &   |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * |      |  !   |  =   |  -   |  _   |  +   | |  \   |  :   |  ;   |  "   |  '   |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * |      |  @   |  |   |  *   |  /   |  %   | |  $   |  ?   |  #   |  .   |      |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     *                       |      |      |      | |      |      |      |      |
     *                       `----------------------------' `----------------------------'
     */
    [_SYM] = LAYOUT(
        _______, KC_CIRC, KC_LABK, KC_LPRN, KC_LCBR, KC_TILD,            KC_GRV,  KC_RCBR, KC_RPRN, KC_RABK, KC_AMPR, _______,
        _______, KC_EXLM, KC_EQL,  KC_MINS, KC_UNDS, KC_PLUS,            KC_BSLS, KC_COLN, KC_SCLN, KC_DQUO, KC_QUOT, _______,
        _______, KC_AT,   KC_PIPE, KC_ASTR, KC_SLSH, KC_PERC,            KC_DLR,  KC_QUES, KC_HASH, KC_DOT,  XXXXXXX, _______,
                                   _______, _______, _______, _______,    _______, _______, _______, _______
    ),

    /* _NUM  – Number + Navigation layer
     * ,-----------------------------------------. ,-----------------------------------------.
     * |      |      |      |      |      |      | |      |  7   |  8   |  9   |  0   |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * |      | LGUI | LALT | LCTL | LSFT |      | | LEFT | DOWN |  UP  |RIGHT |      |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * |      |      |      |      |      |      | | HOME |  4   |  5   |  6   | END  |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     *                       |      |      |      | |      |      |      |      |
     *                       `----------------------------' `----------------------------'
     */
    [_NUM] = LAYOUT(
        _______, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,            XXXXXXX, KC_7,    KC_8,    KC_9,    KC_0,    _______,
        _______, KC_LGUI, KC_LALT, KC_LCTL, KC_LSFT, XXXXXXX,            KC_LEFT, KC_DOWN, KC_UP,   KC_RGHT, XXXXXXX, _______,
        _______, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,            KC_HOME, KC_4,    KC_5,    KC_6,    KC_END,  _______,
                                   _______, _______, _______, _______,    _______, _______, _______, _______
    ),

    /* _FUN  – Function + Media layer
     * ,-----------------------------------------. ,-----------------------------------------.
     * |      | F12  |  F7  |  F8  |  F9  |      | |      |      |      |      |      |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * |      | F11  |  F4  |  F5  |  F6  |      | | RSFT | RCTL | RALT | RGUI |      |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     * |      | F10  |  F1  |  F2  |  F3  |      | | VOLD | MUTE | VOLU |      |      |      |
     * |------+------+------+------+------+------| |------+------+------+------+------+------|
     *                       |      |      |      | |      |      |      |      |
     *                       `----------------------------' `----------------------------'
     */
    [_FUN] = LAYOUT(
        _______, KC_F12,  KC_F7,   KC_F8,   KC_F9,   XXXXXXX,            XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, _______,
        _______, KC_F11,  KC_F4,   KC_F5,   KC_F6,   XXXXXXX,            KC_RSFT, KC_RCTL, KC_RALT, KC_RGUI, XXXXXXX, _______,
        _______, KC_F10,  KC_F1,   KC_F2,   KC_F3,   XXXXXXX,            KC_VOLD, KC_MUTE, KC_VOLU, XXXXXXX, XXXXXXX, _______,
                                   _______, _______, _______, _______,    _______, _______, _______, _______
    ),
};

// --- NN macro: tap N twice ---
bool process_record_user(uint16_t keycode, keyrecord_t *record) {
    switch (keycode) {
        case NN_MACRO:
            if (record->event.pressed) {
                tap_code(KC_N);
                tap_code(KC_N);
            }
            return false;
    }
    return true;
}
"""
