import sys
import argparse
from izanagi.analyzer import Analyzer
from izanagi.layout import IZANAGI, QWERTY, COLEMAK_DH
from izanagi.keyboard import Finger

LAYOUTS = [IZANAGI, QWERTY, COLEMAK_DH]

def generate_report(text: str) -> str:
    if not text.strip():
        return "テキストが空です。分析するテキストを入力してください。"

    lines = []
    lines.append("=" * 60)
    lines.append("伊邪那岐配列 分析レポート")
    lines.append("=" * 60)
    lines.append(f"テキスト長: {len(text)} 文字 (英字のみカウント)")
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
                bar = "#" * int(load * 40)
                lines.append(f"    {finger.value:12s}: {load:5.1%} {bar}")
        if r.sfb_detail:
            top_sfb = r.sfb_detail.most_common(10)
            lines.append(f"  SFB上位:")
            for bigram, count in top_sfb:
                lines.append(f"    '{bigram}': {count}回")
        lines.append("")

    return "\n".join(lines)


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
        return

    print(generate_report(text))


if __name__ == "__main__":
    main()
