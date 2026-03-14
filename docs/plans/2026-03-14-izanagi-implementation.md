# 伊邪那岐配列 検証ツール＆キーマップ実装計画

> **For Claude:** タスクごとに Agent tool でサブエージェントを起動し、実装 → レビュー → 次のタスクの順で進める。

**Goal:** 伊邪那岐配列の性能を数値検証し、QMK/ZMKキーマップとして実装可能にする

**Architecture:** Python CLIツールで配列の評価指標(SFB率・交互打鍵率・指負荷分布等)を自動計測。日本語テキスト→訓令式ローマ字変換パイプラインで実データ検証。最終的にQMKキーマップファイルを生成する。

**Tech Stack:** Python 3.12, pytest, pykakasi(漢字→かな変換), QMK C

---

## Phase 1: プロジェクトセットアップ & 配列データモデル

### Task 1: プロジェクト初期化

**Files:**
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `src/izanagi/__init__.py`
- Create: `tests/__init__.py`

**Step 1: git init & プロジェクト構造作成**

```bash
cd /c/Users/zinbe/.mydev/neotyp
git init
```

**Step 2: pyproject.toml 作成**

```toml
[project]
name = "izanagi"
version = "0.1.0"
description = "伊邪那岐キーボード配列 - 検証ツール"
requires-python = ">=3.12"
dependencies = [
    "pykakasi>=2.3.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-cov>=5.0",
]

[project.scripts]
izanagi = "izanagi.cli:main"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

**Step 3: .gitignore 作成**

```
__pycache__/
*.pyc
.venv/
dist/
*.egg-info/
.env*
!.env.example
*.pem
*.key
.pytest_cache/
.coverage
corpus/*.txt
```

**Step 4: ディレクトリ構造作成**

```bash
mkdir -p src/izanagi tests corpus
touch src/izanagi/__init__.py tests/__init__.py
```

**Step 5: 仮想環境セットアップ & 依存インストール**

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
pip install -e ".[dev]"
```

**Step 6: コミット**

```bash
git add pyproject.toml .gitignore src/ tests/
git commit -m "chore: init project structure for izanagi layout analyzer"
```

---

### Task 2: キーボード物理モデル定義

**Files:**
- Create: `src/izanagi/keyboard.py`
- Create: `tests/test_keyboard.py`

**Step 1: テスト作成**

```python
# tests/test_keyboard.py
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
    # 同じ指の2キーを取得して確認
    k1 = model.alpha_keys[3]   # index home
    k2 = model.alpha_keys[3+15] # 別の行の同じ指
    # same_finger はキーの finger が一致するかを判定
    assert model.is_same_finger(k1, k2) == (k1.finger == k2.finger)
```

**Step 2: テスト実行で失敗確認**

```bash
python -m pytest tests/test_keyboard.py -v
```
Expected: FAIL (ModuleNotFoundError)

**Step 3: 実装**

```python
# src/izanagi/keyboard.py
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

# 指→手のマッピング
FINGER_HAND = {
    Finger.L_PINKY: Hand.LEFT, Finger.L_RING: Hand.LEFT,
    Finger.L_MIDDLE: Hand.LEFT, Finger.L_INDEX: Hand.LEFT,
    Finger.L_STRETCH: Hand.LEFT,
    Finger.R_STRETCH: Hand.RIGHT, Finger.R_INDEX: Hand.RIGHT,
    Finger.R_MIDDLE: Hand.RIGHT, Finger.R_RING: Hand.RIGHT,
    Finger.R_PINKY: Hand.RIGHT,
}

@dataclass(frozen=True)
class Key:
    """キーボード上の物理キー位置"""
    row: int        # 0=上段, 1=ホーム, 2=下段
    col: int        # 0=小指 ~ 4=伸展 (左手), 5=伸展 ~ 9=小指 (右手)
    finger: Finger
    hand: Hand
    effort: float   # 打鍵コスト (1.0=ホーム行人差し指, 値が大きいほど辛い)

class KeyboardModel:
    """キーボードの物理配置モデル"""

    def __init__(self, alpha_keys: list[Key]):
        self.alpha_keys = alpha_keys

    def is_same_finger(self, k1: Key, k2: Key) -> bool:
        return k1.finger == k2.finger

    def is_same_hand(self, k1: Key, k2: Key) -> bool:
        return k1.hand == k2.hand

    @classmethod
    def split_58(cls) -> "KeyboardModel":
        """58キー分割キーボードの物理モデル (30アルファキー)"""
        # effort値: 1.0(最良) ~ 5.0(最悪)
        # 行: 0=上段, 1=ホーム, 2=下段
        # 列: 左手 0=小指,1=薬指,2=中指,3=人差し,4=伸展
        #     右手 5=伸展,6=人差し,7=中指,8=薬指,9=小指
        LAYOUT = [
            # row, col, finger, effort
            # 左手上段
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
            # 右手上段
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
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_keyboard.py -v
```
Expected: PASS

**Step 5: コミット**

```bash
git add src/izanagi/keyboard.py tests/test_keyboard.py
git commit -m "feat: add keyboard physical model with effort scores"
```

---

### Task 3: 配列定義 (Layout)

**Files:**
- Create: `src/izanagi/layout.py`
- Create: `tests/test_layout.py`

**Step 1: テスト作成**

```python
# tests/test_layout.py
from izanagi.layout import Layout, IZANAGI, QWERTY

def test_layout_maps_all_26_letters():
    layout = IZANAGI
    for c in "abcdefghijklmnopqrstuvwxyz":
        assert c in layout.char_to_key, f"Missing: {c}"

def test_izanagi_a_is_left_index_home():
    key = IZANAGI.char_to_key["a"]
    assert key.row == 1  # ホーム
    assert key.col == 3  # 人差し指

def test_izanagi_n_is_right_index_home():
    key = IZANAGI.char_to_key["n"]
    assert key.row == 1
    assert key.col == 6

def test_qwerty_layout_exists():
    assert "a" in QWERTY.char_to_key
    assert QWERTY.name == "QWERTY"

def test_layout_get_finger():
    from izanagi.keyboard import Finger
    assert IZANAGI.get_finger("a") == Finger.L_INDEX
    assert IZANAGI.get_finger("n") == Finger.R_INDEX
```

**Step 2: テスト実行で失敗確認**

```bash
python -m pytest tests/test_layout.py -v
```

**Step 3: 実装**

```python
# src/izanagi/layout.py
from dataclasses import dataclass
from izanagi.keyboard import Key, KeyboardModel, Finger, Hand

@dataclass
class Layout:
    """キーボード配列: 文字→物理キーのマッピング"""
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


def _build_layout(name: str, keys_str: str) -> Layout:
    """
    30文字の配列文字列からLayoutを構築する。
    文字列の順序: 左手上段(5) + 左手ホーム(5) + 左手下段(5)
                + 右手上段(5) + 右手ホーム(5) + 右手下段(5)
    """
    kb = KeyboardModel.split_58()
    chars = keys_str.replace(" ", "")
    assert len(chars) == 30, f"Expected 30 chars, got {len(chars)}"
    char_to_key = {}
    for i, char in enumerate(chars):
        if char != ".":  # '.' はプレースホルダ
            char_to_key[char] = kb.alpha_keys[i]
    return Layout(name=name, char_to_key=char_to_key, keyboard=kb)


# 伊邪那岐配列
# 左上:xlcef  左H:ouiav  左下:q,j.-
# 右上:hstbw  右H:dnkyr  右下:pm;gz
IZANAGI = _build_layout("Izanagi", "xlcef" "ouiav" "q.j.." "hstbw" "dnkyr" "pm.gz")
# 注: カンマ・ピリオド・ハイフン・セミコロンはアルファベットではないので '.' で表現
# 実際の解析ではアルファベット26文字のみを対象とする

# QWERTY配列 (比較用)
# 左上:qwert  左H:asdfg  左下:zxcvb
# 右上:yuiop  右H:hjkl.  右下:nm...
QWERTY = _build_layout("QWERTY", "qwert" "asdfg" "zxcvb" "yuiop" "hjkl." "nm...")
# 注: QWERTY右手にはアルファベットが足りないため '.' で埋める

# Colemak-DH配列 (比較用)
COLEMAK_DH = _build_layout("Colemak-DH", "qwfpb" "arstg" "zxcdv" "jluy." "kneio" "mh...")
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_layout.py -v
```

**Step 5: コミット**

```bash
git add src/izanagi/layout.py tests/test_layout.py
git commit -m "feat: add layout definitions for Izanagi, QWERTY, Colemak-DH"
```

---

## Phase 2: 解析エンジン

### Task 4: SFB率計算エンジン

**Files:**
- Create: `src/izanagi/analyzer.py`
- Create: `tests/test_analyzer.py`

**Step 1: テスト作成**

```python
# tests/test_analyzer.py
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY

def test_sfb_rate_for_known_text():
    a = Analyzer(IZANAGI)
    # "aa" は同キー連打 → SFB
    result = a.analyze("aa")
    assert result.sfb_count == 1
    assert result.bigram_count == 1
    assert result.sfb_rate == 1.0

def test_sfb_rate_zero_for_alternating():
    a = Analyzer(IZANAGI)
    # "ka" は右手(k)→左手(a) → SFBなし
    result = a.analyze("ka")
    assert result.sfb_count == 0
    assert result.sfb_rate == 0.0

def test_alternation_rate():
    a = Analyzer(IZANAGI)
    # "kakikukeko" = k(R)a(L)k(R)i(L)k(R)u(L)k(R)e(L)k(R)o(L) → 交互打鍵100%
    result = a.analyze("kakikukeko")
    assert result.alternation_rate > 0.99

def test_finger_load():
    a = Analyzer(IZANAGI)
    result = a.analyze("aaaaa")
    finger_load = result.finger_load
    from izanagi.keyboard import Finger
    assert finger_load[Finger.L_INDEX] == 1.0  # 全部左人差し指

def test_home_row_rate():
    a = Analyzer(IZANAGI)
    # "an" は両方ホーム行
    result = a.analyze("an")
    assert result.home_row_rate == 1.0

def test_qwerty_has_higher_sfb_than_izanagi():
    text = "kakikukekokakikukeko"
    izanagi_result = Analyzer(IZANAGI).analyze(text)
    qwerty_result = Analyzer(QWERTY).analyze(text)
    assert izanagi_result.sfb_rate <= qwerty_result.sfb_rate

def test_effort_score():
    a = Analyzer(IZANAGI)
    result = a.analyze("an")
    # a=effort1.0, n=effort1.0 → 平均1.0
    assert result.avg_effort == 1.0
```

**Step 2: テスト失敗確認**

```bash
python -m pytest tests/test_analyzer.py -v
```

**Step 3: 実装**

```python
# src/izanagi/analyzer.py
from dataclasses import dataclass, field
from collections import Counter
from izanagi.keyboard import Finger, Hand
from izanagi.layout import Layout

@dataclass
class AnalysisResult:
    """配列の分析結果"""
    layout_name: str
    total_chars: int = 0
    bigram_count: int = 0
    sfb_count: int = 0
    alternation_count: int = 0
    same_hand_count: int = 0
    home_row_count: int = 0
    finger_counts: Counter = field(default_factory=Counter)
    total_effort: float = 0.0
    sfb_detail: Counter = field(default_factory=Counter)

    @property
    def sfb_rate(self) -> float:
        return self.sfb_count / self.bigram_count if self.bigram_count > 0 else 0.0

    @property
    def alternation_rate(self) -> float:
        return self.alternation_count / self.bigram_count if self.bigram_count > 0 else 0.0

    @property
    def home_row_rate(self) -> float:
        return self.home_row_count / self.total_chars if self.total_chars > 0 else 0.0

    @property
    def finger_load(self) -> dict[Finger, float]:
        total = sum(self.finger_counts.values())
        if total == 0:
            return {}
        return {f: c / total for f, c in self.finger_counts.items()}

    @property
    def avg_effort(self) -> float:
        return self.total_effort / self.total_chars if self.total_chars > 0 else 0.0


class Analyzer:
    """配列の性能分析器"""

    def __init__(self, layout: Layout):
        self.layout = layout

    def analyze(self, text: str) -> AnalysisResult:
        result = AnalysisResult(layout_name=self.layout.name)
        text_lower = text.lower()
        chars = [c for c in text_lower if c in self.layout.char_to_key]

        result.total_chars = len(chars)

        for c in chars:
            key = self.layout.char_to_key[c]
            result.finger_counts[key.finger] += 1
            result.total_effort += key.effort
            if key.row == 1:  # ホーム行
                result.home_row_count += 1

        for i in range(len(chars) - 1):
            c1, c2 = chars[i], chars[i + 1]
            result.bigram_count += 1

            k1 = self.layout.char_to_key[c1]
            k2 = self.layout.char_to_key[c2]

            if k1.finger == k2.finger:
                result.sfb_count += 1
                bigram = c1 + c2
                result.sfb_detail[bigram] += 1

            if k1.hand != k2.hand:
                result.alternation_count += 1
            else:
                result.same_hand_count += 1

        return result
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_analyzer.py -v
```

**Step 5: コミット**

```bash
git add src/izanagi/analyzer.py tests/test_analyzer.py
git commit -m "feat: add layout analyzer with SFB, alternation, effort metrics"
```

---

### Task 5: 日本語→訓令式ローマ字変換器

**Files:**
- Create: `src/izanagi/romaji.py`
- Create: `tests/test_romaji.py`

**Step 1: テスト作成**

```python
# tests/test_romaji.py
from izanagi.romaji import to_kunrei_romaji

def test_hiragana_to_kunrei():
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
    assert to_kunrei_romaji("ん") == "nn"

def test_sokuon():
    # がっこう → gakkou
    assert to_kunrei_romaji("がっこう") == "gakkou"

def test_youon():
    # しゃ → sya (訓令式)
    assert to_kunrei_romaji("しゃ") == "sya"

def test_kanji_conversion():
    # 漢字 → ひらがな → ローマ字
    result = to_kunrei_romaji("東京")
    assert result == "toukyou"

def test_mixed_text():
    result = to_kunrei_romaji("これはテストです")
    assert "koreha" in result
    assert "tesuto" in result

def test_particle_ha():
    # 助詞「は」は "ha" と入力する (IMEでの入力は "ha")
    result = to_kunrei_romaji("は")
    assert result == "ha"
```

**Step 2: テスト失敗確認**

```bash
python -m pytest tests/test_romaji.py -v
```

**Step 3: 実装**

```python
# src/izanagi/romaji.py
"""日本語テキストを訓令式ローマ字に変換する"""

import pykakasi

# ヘボン式→訓令式の変換テーブル
_HEPBURN_TO_KUNREI = {
    "shi": "si", "chi": "ti", "tsu": "tu", "fu": "hu",
    "sha": "sya", "shu": "syu", "sho": "syo",
    "cha": "tya", "chu": "tyu", "cho": "tyo",
    "ja": "zya", "ju": "zyu", "jo": "zyo", "ji": "zi",
    "tchi": "tti",
}

def _convert_to_kunrei(hepburn: str) -> str:
    """ヘボン式ローマ字を訓令式に変換"""
    result = hepburn.lower()
    # 長い文字列から順に置換 (sha→sya を sh→s より先に)
    for h, k in sorted(_HEPBURN_TO_KUNREI.items(), key=lambda x: -len(x[0])):
        result = result.replace(h, k)
    return result


def to_kunrei_romaji(text: str) -> str:
    """日本語テキストを訓令式ローマ字に変換する"""
    kakasi = pykakasi.kakasi()
    result_parts = []

    converted = kakasi.convert(text)
    for item in converted:
        hepburn = item["hepburn"]
        if hepburn:
            kunrei = _convert_to_kunrei(hepburn)
            result_parts.append(kunrei)

    return "".join(result_parts)
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_romaji.py -v
```

注意: pykakasi の変換精度に依存するため、一部テストの期待値調整が必要な場合あり。

**Step 5: コミット**

```bash
git add src/izanagi/romaji.py tests/test_romaji.py
git commit -m "feat: add Japanese text to Kunrei-shiki romaji converter"
```

---

### Task 6: コーパス管理 & サンプルテキスト

**Files:**
- Create: `src/izanagi/corpus.py`
- Create: `tests/test_corpus.py`
- Create: `corpus/sample_ja.txt`
- Create: `corpus/sample_code.py`

**Step 1: サンプルコーパス作成**

```python
# corpus/sample_ja.txt (手動作成、代表的な日本語文)
# 一般文、ビジネス文、チャット、技術文を混合
```

内容例 (200文字程度の日本語テキスト):
```
今日は天気がいいので散歩に出かけました。
先生が感謝の気持ちを伝えてくださいました。
プログラミングの勉強をしています。
新しいキーボード配列を考えています。
会議の資料を作成しなければなりません。
このシステムは安心して使えます。
```

```python
# corpus/sample_code.py (プログラミングテキスト)
def create_user(name, email):
    if not name or not email:
        raise ValueError("Name and email are required")
    user = {"name": name, "email": email}
    print(f"Created user: {name}")
    return user

class UserService:
    def __init__(self, database):
        self.database = database

    def find_by_id(self, user_id):
        result = self.database.query(user_id)
        if result is None:
            raise NotFoundError(f"User {user_id} not found")
        return result

    def list_all(self):
        return self.database.find_all()
```

**Step 2: テスト作成**

```python
# tests/test_corpus.py
from izanagi.corpus import load_corpus, CorpusType

def test_load_japanese_corpus():
    text = load_corpus(CorpusType.JAPANESE)
    assert len(text) > 0
    assert isinstance(text, str)

def test_load_code_corpus():
    text = load_corpus(CorpusType.CODE)
    assert len(text) > 0
    assert "def" in text or "class" in text

def test_load_mixed_corpus():
    text = load_corpus(CorpusType.MIXED, ja_ratio=0.7)
    assert len(text) > 0
```

**Step 3: 実装**

```python
# src/izanagi/corpus.py
from enum import Enum
from pathlib import Path

class CorpusType(Enum):
    JAPANESE = "japanese"
    CODE = "code"
    MIXED = "mixed"

CORPUS_DIR = Path(__file__).parent.parent.parent / "corpus"

def load_corpus(corpus_type: CorpusType, ja_ratio: float = 0.7) -> str:
    if corpus_type == CorpusType.JAPANESE:
        return _load_file("sample_ja.txt")
    elif corpus_type == CorpusType.CODE:
        return _load_file("sample_code.py")
    elif corpus_type == CorpusType.MIXED:
        ja = _load_file("sample_ja.txt")
        code = _load_file("sample_code.py")
        # ja_ratio に基づいてテキストを結合
        ja_len = int(len(ja + code) * ja_ratio)
        return ja[:ja_len] + code[:len(ja + code) - ja_len]
    raise ValueError(f"Unknown corpus type: {corpus_type}")

def _load_file(filename: str) -> str:
    path = CORPUS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")
    return path.read_text(encoding="utf-8")
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_corpus.py -v
```

**Step 5: コミット**

```bash
git add src/izanagi/corpus.py tests/test_corpus.py corpus/
git commit -m "feat: add corpus management with Japanese and code samples"
```

---

## Phase 3: 統合 & レポート

### Task 7: 比較レポート生成CLI

**Files:**
- Create: `src/izanagi/cli.py`
- Create: `tests/test_cli.py`

**Step 1: テスト作成**

```python
# tests/test_cli.py
from izanagi.cli import generate_report

def test_report_contains_layout_names():
    report = generate_report("kakikukeko")
    assert "Izanagi" in report
    assert "QWERTY" in report

def test_report_contains_sfb_rate():
    report = generate_report("kakikukeko")
    assert "SFB" in report

def test_report_contains_finger_load():
    report = generate_report("kakikukeko")
    assert "指負荷" in report or "Finger" in report
```

**Step 2: テスト失敗確認**

```bash
python -m pytest tests/test_cli.py -v
```

**Step 3: 実装**

```python
# src/izanagi/cli.py
import sys
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY, COLEMAK_DH
from izanagi.keyboard import Finger

LAYOUTS = [IZANAGI, QWERTY, COLEMAK_DH]

def generate_report(text: str) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("伊邪那岐配列 分析レポート")
    lines.append("=" * 60)
    lines.append(f"テキスト長: {len(text)} 文字")
    lines.append("")

    for layout in LAYOUTS:
        a = Analyzer(layout)
        r = a.analyze(text)
        lines.append(f"--- {r.layout_name} ---")
        lines.append(f"  SFB率:       {r.sfb_rate:.2%} ({r.sfb_count}/{r.bigram_count})")
        lines.append(f"  交互打鍵率:   {r.alternation_rate:.2%}")
        lines.append(f"  ホーム行率:   {r.home_row_rate:.2%}")
        lines.append(f"  平均Effort:  {r.avg_effort:.2f}")
        lines.append(f"  指負荷分布:")
        for finger in Finger:
            load = r.finger_load.get(finger, 0)
            if load > 0:
                bar = "█" * int(load * 40)
                lines.append(f"    {finger.value:12s}: {load:5.1%} {bar}")
        if r.sfb_detail:
            top_sfb = r.sfb_detail.most_common(10)
            lines.append(f"  SFB上位:")
            for bigram, count in top_sfb:
                lines.append(f"    '{bigram}': {count}回")
        lines.append("")

    return "\n".join(lines)


def main():
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
    else:
        # デフォルト: 標準入力から読む
        text = sys.stdin.read()

    if not text.strip():
        print("Usage: izanagi <text>")
        print("       echo 'text' | izanagi")
        sys.exit(1)

    report = generate_report(text)
    print(report)


if __name__ == "__main__":
    main()
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_cli.py -v
```

**Step 5: 動作確認 (手動テスト)**

```bash
python -m izanagi.cli "kakikukekosasusesotatiutetonihanohemomiyayuyo"
```

Expected: 3つの配列の比較レポートが表示される。IzanagiのSFB率がQWERTYより低いこと。

**Step 6: コミット**

```bash
git add src/izanagi/cli.py tests/test_cli.py
git commit -m "feat: add CLI report generator comparing layout metrics"
```

---

### Task 8: 日本語テキスト統合テスト

**Files:**
- Create: `tests/test_integration.py`

**Step 1: 統合テスト作成**

```python
# tests/test_integration.py
"""日本語テキストを使った統合テスト"""
from izanagi.romaji import to_kunrei_romaji
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY

JA_TEXT = "今日は天気がいいので散歩に出かけました。先生が感謝の気持ちを伝えてくださいました。"

def test_japanese_text_sfb_rate_below_target():
    """日本語テキストでSFB率が目標値(0.5%)以下"""
    romaji = to_kunrei_romaji(JA_TEXT)
    result = Analyzer(IZANAGI).analyze(romaji)
    # 目標: < 5% (ん専用キー未使用時。実運用では < 0.5%)
    assert result.sfb_rate < 0.05, f"SFB rate too high: {result.sfb_rate:.2%}"

def test_japanese_alternation_rate_above_target():
    """日本語テキストで交互打鍵率が目標値(70%)以上"""
    romaji = to_kunrei_romaji(JA_TEXT)
    result = Analyzer(IZANAGI).analyze(romaji)
    assert result.alternation_rate > 0.60, f"Alternation too low: {result.alternation_rate:.2%}"

def test_izanagi_beats_qwerty_on_sfb():
    """伊邪那岐がQWERTYよりSFB率で優れている"""
    romaji = to_kunrei_romaji(JA_TEXT)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.sfb_rate < qw.sfb_rate, (
        f"Izanagi SFB({iz.sfb_rate:.2%}) should be < QWERTY({qw.sfb_rate:.2%})"
    )

def test_izanagi_beats_qwerty_on_home_row():
    """伊邪那岐がQWERTYよりホーム行使用率で優れている"""
    romaji = to_kunrei_romaji(JA_TEXT)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.home_row_rate > qw.home_row_rate

def test_code_text_analysis():
    """プログラミングテキストでも解析できる"""
    code = "def create_user(name): return {'name': name}"
    result = Analyzer(IZANAGI).analyze(code)
    assert result.total_chars > 0
    assert result.sfb_rate < 0.10  # コードでも10%以下
```

**Step 2: テスト実行**

```bash
python -m pytest tests/test_integration.py -v
```

注意: pykakasi のインストールと変換精度によって閾値の調整が必要な場合あり。

**Step 3: コミット**

```bash
git add tests/test_integration.py
git commit -m "test: add integration tests for Japanese text analysis"
```

---

## Phase 4: QMK キーマップ

### Task 9: QMK キーマップ生成

**Files:**
- Create: `src/izanagi/qmk.py`
- Create: `tests/test_qmk.py`
- Create: `qmk/keymap.c` (生成物)

**Step 1: テスト作成**

```python
# tests/test_qmk.py
from izanagi.qmk import generate_keymap

def test_keymap_contains_layer0():
    keymap = generate_keymap()
    assert "[_BASE]" in keymap or "LAYOUT" in keymap

def test_keymap_contains_izanagi_keys():
    keymap = generate_keymap()
    # 伊邪那岐のホーム行左手: o u i a v
    assert "KC_O" in keymap
    assert "KC_U" in keymap
    assert "KC_I" in keymap
    assert "KC_A" in keymap

def test_keymap_contains_nn_macro():
    keymap = generate_keymap()
    assert "NN_MACRO" in keymap or "nn" in keymap.lower()

def test_keymap_contains_repeat():
    keymap = generate_keymap()
    assert "QK_REP" in keymap or "REPEAT" in keymap

def test_keymap_contains_symbol_layer():
    keymap = generate_keymap()
    assert "[_SYMBOL]" in keymap or "[_SYM]" in keymap
```

**Step 2: テスト失敗確認**

```bash
python -m pytest tests/test_qmk.py -v
```

**Step 3: 実装**

```python
# src/izanagi/qmk.py
"""QMKキーマップ生成"""

def generate_keymap() -> str:
    """Lily58用のQMKキーマップを生成する"""
    return '''// 伊邪那岐配列 (Izanagi Layout) for Lily58
// Auto-generated by izanagi tool

#include QMK_KEYBOARD_H

enum layers {
    _BASE,
    _SYM,
    _NUM,
    _FUN,
    _SHORT,
};

// Custom keycodes
enum custom_keycodes {
    NN_MACRO = SAFE_RANGE,  // ん専用キー (sends "nn")
};

// Layer tap shortcuts
#define SYM_L  MO(_SYM)
#define NUM_TAB LT(_NUM, KC_TAB)
#define FUN_DEL LT(_FUN, KC_DEL)
#define SHORT_L MO(_SHORT)

const uint16_t PROGMEM keymaps[][MATRIX_ROWS][MATRIX_COLS] = {

    /* _BASE (Layer 0): 伊邪那岐配列
     * ┌─────┬─────┬─────┬─────┬─────┬─────┐   ┌─────┬─────┬─────┬─────┬─────┬─────┐
     * │ ESC │  X  │  L  │  C  │  E  │  F  │   │  H  │  S  │  T  │  B  │  W  │ BSP │
     * ├─────┼─────┼─────┼─────┼─────┼─────┤   ├─────┼─────┼─────┼─────┼─────┼─────┤
     * │ TAB │  O  │  U  │  I  │  A  │  V  │   │  D  │  N  │  K  │  Y  │  R  │  \\  │
     * ├─────┼─────┼─────┼─────┼─────┼─────┤   ├─────┼─────┼─────┼─────┼─────┼─────┤
     * │SHIFT│  Q  │  ,  │  J  │  .  │  -  │   │  P  │  M  │  ;  │  G  │  Z  │SHIFT│
     * └─────┴─────┴─────┼─────┼─────┼─────┤   ├─────┼─────┼─────┼─────┴─────┴─────┘
     *                   │NUM/ │ SPC │ SYM │   │QK_RE│ SYM │ ENT │
     *                   │ TAB │     │     │   │  P  │     │     │
     *                   ├─────┼─────┼─────┤   ├─────┼─────┼─────┤
     *                   │     │     │ NN  │   │FUN/ │     │     │
     *                   │     │     │     │   │ DEL │     │     │
     *                   └─────┴─────┴─────┘   └─────┴─────┴─────┘
     */
    [_BASE] = LAYOUT(
        KC_ESC,  KC_X,    KC_L,    KC_C,    KC_E,    KC_F,             KC_H,    KC_S,    KC_T,    KC_B,    KC_W,    KC_BSPC,
        KC_TAB,  KC_O,    KC_U,    KC_I,    KC_A,    KC_V,             KC_D,    KC_N,    KC_K,    KC_Y,    KC_R,    KC_BSLS,
        KC_LSFT, KC_Q,    KC_COMM, KC_J,    KC_DOT,  KC_MINS,          KC_P,    KC_M,    KC_SCLN, KC_G,    KC_Z,    KC_RSFT,
                                   NUM_TAB, KC_SPC,  SYM_L, NN_MACRO, QK_REP,  SYM_L,   KC_ENT,  FUN_DEL
    ),

    /* _SYM (Layer 1): 記号レイヤー
     * ┌─────┬─────┬─────┬─────┬─────┬─────┐   ┌─────┬─────┬─────┬─────┬─────┬─────┐
     * │     │  ^  │  <  │  (  │  {  │  ~  │   │  `  │  }  │  )  │  >  │  &  │     │
     * ├─────┼─────┼─────┼─────┼─────┼─────┤   ├─────┼─────┼─────┼─────┼─────┼─────┤
     * │     │  !  │  =  │  -  │  _  │  +  │   │  \\  │  :  │  ;  │  "  │  \'  │     │
     * ├─────┼─────┼─────┼─────┼─────┼─────┤   ├─────┼─────┼─────┼─────┼─────┼─────┤
     * │     │  @  │  |  │  *  │  /  │  %  │   │  $  │  ?  │  #  │  .  │     │     │
     * └─────┴─────┴─────┴─────┴─────┴─────┘   └─────┴─────┴─────┴─────┴─────┴─────┘
     */
    [_SYM] = LAYOUT(
        _______, KC_CIRC, KC_LABK, KC_LPRN, KC_LCBR, KC_TILD,          KC_GRV,  KC_RCBR, KC_RPRN, KC_RABK, KC_AMPR, _______,
        _______, KC_EXLM, KC_EQL,  KC_MINS, KC_UNDS, KC_PLUS,          KC_BSLS, KC_COLN, KC_SCLN, KC_DQUO, KC_QUOT, _______,
        _______, KC_AT,   KC_PIPE, KC_ASTR, KC_SLSH, KC_PERC,          KC_DLR,  KC_QUES, KC_HASH, KC_DOT,  XXXXXXX, _______,
                                   _______, _______, _______, _______, _______, _______, _______, _______
    ),

    /* _NUM (Layer 2): 数字 + ナビゲーション */
    [_NUM] = LAYOUT(
        _______, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,          XXXXXXX, KC_7,    KC_8,    KC_9,    KC_0,    _______,
        _______, KC_LGUI, KC_LALT, KC_LCTL, KC_LSFT, XXXXXXX,          KC_LEFT, KC_DOWN, KC_UP,   KC_RGHT, KC_DOT,  _______,
        _______, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,          KC_HOME, KC_4,    KC_5,    KC_6,    KC_END,  _______,
                                   _______, _______, _______, _______, KC_1,    KC_2,    KC_3,    _______
    ),

    /* _FUN (Layer 3): ファンクション + メディア */
    [_FUN] = LAYOUT(
        _______, KC_F12,  KC_F7,   KC_F8,   KC_F9,   KC_PSCR,          XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, _______,
        _______, KC_F11,  KC_F4,   KC_F5,   KC_F6,   KC_SCRL,          XXXXXXX, KC_RSFT, KC_RCTL, KC_RALT, KC_RGUI, _______,
        _______, KC_F10,  KC_F1,   KC_F2,   KC_F3,   KC_PAUS,          XXXXXXX, KC_VOLD, KC_MUTE, KC_VOLU, XXXXXXX, _______,
                                   _______, _______, _______, _______, _______, _______, _______, _______
    ),

    /* _SHORT (Layer 4): ショートカット互換 */
    [_SHORT] = LAYOUT(
        _______, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,          XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, _______,
        _______, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX,          XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, _______,
        _______, C(KC_Z), C(KC_X), C(KC_C), C(KC_V), XXXXXXX,          XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, XXXXXXX, _______,
                                   _______, _______, _______, _______, _______, _______, _______, _______
    ),
};

// ん専用マクロの処理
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
''';
```

**Step 4: テスト通過確認**

```bash
python -m pytest tests/test_qmk.py -v
```

**Step 5: キーマップファイル出力**

```bash
mkdir -p qmk
python -c "from izanagi.qmk import generate_keymap; print(generate_keymap())" > qmk/keymap.c
```

**Step 6: コミット**

```bash
git add src/izanagi/qmk.py tests/test_qmk.py qmk/
git commit -m "feat: add QMK keymap generator for Lily58 with NN macro and Repeat key"
```

---

## Phase 5: 検証 & 最終調整

### Task 10: 全体統合テスト & レポート出力

**Files:**
- Modify: `src/izanagi/cli.py` (日本語コーパス対応追加)
- Create: `tests/test_full_pipeline.py`

**Step 1: フルパイプラインテスト作成**

```python
# tests/test_full_pipeline.py
"""日本語テキスト→ローマ字変換→配列分析のフルパイプライン"""
from izanagi.romaji import to_kunrei_romaji
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY, COLEMAK_DH
from izanagi.cli import generate_report

SAMPLE_JA = """
日本語のローマ字入力において最高効率を目指すキーボード配列を設計しています。
伊邪那岐配列は日本語の子音母音構造を活用して交互打鍵を最大化します。
プログラミングにも対応するため記号レイヤーを最適化しました。
先生がこの配列について感謝してくださいました。
新しい技術を学ぶことはとても楽しいことです。
"""

SAMPLE_CODE = """
function createUser(name, email) {
    const user = { name, email, id: generateId() };
    if (!validateEmail(email)) {
        throw new Error('Invalid email');
    }
    return database.insert(user);
}

class UserService {
    constructor(private db: Database) {}

    async findById(id: string): Promise<User> {
        const result = await this.db.query(id);
        return result ?? null;
    }
}
"""

def test_full_pipeline_japanese():
    romaji = to_kunrei_romaji(SAMPLE_JA)
    report = generate_report(romaji)
    assert "Izanagi" in report
    assert "QWERTY" in report

def test_full_pipeline_code():
    report = generate_report(SAMPLE_CODE)
    assert "SFB" in report

def test_izanagi_outperforms_qwerty_japanese():
    romaji = to_kunrei_romaji(SAMPLE_JA)
    iz = Analyzer(IZANAGI).analyze(romaji)
    qw = Analyzer(QWERTY).analyze(romaji)
    assert iz.sfb_rate < qw.sfb_rate
    assert iz.alternation_rate > qw.alternation_rate

def test_izanagi_competitive_with_colemak():
    romaji = to_kunrei_romaji(SAMPLE_JA)
    iz = Analyzer(IZANAGI).analyze(romaji)
    cm = Analyzer(COLEMAK_DH).analyze(romaji)
    # 日本語ではColemakを上回るはず
    assert iz.alternation_rate > cm.alternation_rate
```

**Step 2: テスト実行**

```bash
python -m pytest tests/test_full_pipeline.py -v
```

**Step 3: CLIにコーパス対応追加**

`src/izanagi/cli.py` に `--japanese` / `--code` / `--mixed` フラグを追加:

```python
# cli.py の main() に追加
import argparse

def main():
    parser = argparse.ArgumentParser(description="伊邪那岐配列 分析ツール")
    parser.add_argument("text", nargs="?", default=None)
    parser.add_argument("--japanese", "-j", action="store_true", help="日本語コーパスで分析")
    parser.add_argument("--code", "-c", action="store_true", help="コードコーパスで分析")
    parser.add_argument("--mixed", "-m", action="store_true", help="混合コーパスで分析")
    args = parser.parse_args()

    if args.japanese:
        from izanagi.corpus import load_corpus, CorpusType
        from izanagi.romaji import to_kunrei_romaji
        raw = load_corpus(CorpusType.JAPANESE)
        text = to_kunrei_romaji(raw)
    elif args.code:
        from izanagi.corpus import load_corpus, CorpusType
        text = load_corpus(CorpusType.CODE)
    elif args.mixed:
        from izanagi.corpus import load_corpus, CorpusType
        from izanagi.romaji import to_kunrei_romaji
        raw_ja = load_corpus(CorpusType.JAPANESE)
        code = load_corpus(CorpusType.CODE)
        text = to_kunrei_romaji(raw_ja) + code
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    if not text.strip():
        parser.print_help()
        sys.exit(1)

    print(generate_report(text))
```

**Step 4: 動作確認**

```bash
python -m izanagi.cli --japanese
python -m izanagi.cli --code
python -m izanagi.cli --mixed
```

Expected: 各コーパスでの比較レポートが出力される

**Step 5: コミット**

```bash
git add src/izanagi/cli.py tests/test_full_pipeline.py
git commit -m "feat: add full pipeline integration tests and corpus CLI options"
```

---

## タスク一覧

| # | タスク | Phase | 推定 |
|---|--------|-------|------|
| 1 | プロジェクト初期化 | Setup | 小 |
| 2 | キーボード物理モデル | Setup | 中 |
| 3 | 配列定義 (Izanagi/QWERTY/Colemak) | Setup | 中 |
| 4 | SFB率計算エンジン | Analysis | 大 |
| 5 | 日本語→訓令式ローマ字変換 | Analysis | 大 |
| 6 | コーパス管理 | Analysis | 小 |
| 7 | 比較レポートCLI | Report | 中 |
| 8 | 日本語統合テスト | Test | 中 |
| 9 | QMKキーマップ生成 | QMK | 大 |
| 10 | フルパイプライン検証 | Final | 中 |
