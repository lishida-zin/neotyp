"""日本語テキストを訓令式ローマ字に変換する"""
import pykakasi

# pykakasi の kunrei 出力を補正するテーブル
# pykakasi は「ふ」を "fu" と出力するが、訓令式では "hu"
_KUNREI_FIXES = {
    "fu": "hu",
}


def _fix_kunrei(kunrei: str) -> str:
    """pykakasi の kunrei 出力を正しい訓令式に修正する"""
    result = kunrei.lower()
    for wrong, correct in sorted(
        _KUNREI_FIXES.items(), key=lambda x: -len(x[0])
    ):
        result = result.replace(wrong, correct)
    return result


def _fix_nn(text: str) -> str:
    """訓令式で「ん」を "nn" に変換する。

    pykakasi は「ん」を "n" と出力するが、訓令式では
    撥音の「ん」は "nn" と表記する。
    単独の "n" で、かつ母音・"y"・"n" の前でない場合も
    文末の "n" は "nn" にする必要がある。

    pykakasi は単語単位で変換するため、各トークンの末尾の "n" が
    撥音かどうかを判定する。
    """
    # この関数はトークン単位ではなく結合後のテキストに適用しないため、
    # トークン単位の処理で対応する（to_kunrei_romaji 側で処理）
    return text


def to_kunrei_romaji(text: str) -> str:
    """日本語テキストを訓令式ローマ字に変換する。

    Args:
        text: 変換対象の日本語テキスト

    Returns:
        訓令式ローマ字文字列
    """
    kakasi = pykakasi.kakasi()
    result_parts: list[str] = []
    converted = kakasi.convert(text)

    for item in converted:
        kunrei = item.get("kunrei", "")
        if not kunrei:
            continue

        # pykakasi の kunrei 出力を補正
        kunrei = _fix_kunrei(kunrei)

        # 「ん」の処理: 元テキストが「ん」のみの場合、
        # pykakasi は "n" を返すので "nn" に変換
        orig = item.get("orig", "")
        if orig == "ん" and kunrei == "n":
            kunrei = "nn"
        elif kunrei.endswith("n") and not kunrei.endswith("nn"):
            # 末尾の n が撥音「ん」かどうかを判定
            # 元テキストの最後が「ん」なら撥音
            if orig.endswith("ん"):
                kunrei = kunrei[:-1] + "nn"

        result_parts.append(kunrei)

    return "".join(result_parts)
