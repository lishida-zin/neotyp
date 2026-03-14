from dataclasses import dataclass, field
from collections import Counter
from izanagi.keyboard import Finger, Hand
from izanagi.layout import Layout

@dataclass
class AnalysisResult:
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
            if key.row == 1:
                result.home_row_count += 1

        for i in range(len(chars) - 1):
            c1, c2 = chars[i], chars[i + 1]
            result.bigram_count += 1
            k1 = self.layout.char_to_key[c1]
            k2 = self.layout.char_to_key[c2]

            if k1.finger == k2.finger:
                result.sfb_count += 1
                result.sfb_detail[c1 + c2] += 1

            if k1.hand != k2.hand:
                result.alternation_count += 1
            else:
                result.same_hand_count += 1

        return result
