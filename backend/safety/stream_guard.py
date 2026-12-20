"""Sentence-buffered streaming guard.

The raw model stream may contain a dosage or a diagnosis before the sentence
is complete. Buffering a sentence before sending it prevents a partial dose
or diagnosis from reaching the client and lets us rewrite diagnosis language
without dropping the whole answer.
"""

from __future__ import annotations

import re

from .diagnosis import rewrite_diagnosis_segment
from .guard import check_output
from .schemas import SafetyDecision


class UnsafeStream(Exception):
    def __init__(self, decision: SafetyDecision, text: str, raw_text: str):
        super().__init__("unsafe streamed output")
        self.decision = decision
        self.text = text
        self.raw_text = raw_text


class SafeOutputBuffer:
    CARD_OPEN = "[CARD]"
    CARD_CLOSE = "[/CARD]"
    SENTENCE_END_RE = re.compile(r"[。！？!?；;\n]")

    def __init__(self, scope: str = "all", max_chars: int = 180):
        self.scope = scope
        self.max_chars = max_chars
        self.buffer = ""
        self.raw_text = ""
        self.emitted_text = ""

    def push(self, chunk: str) -> str:
        self.buffer += chunk or ""
        return self._drain(final=False)

    def flush(self) -> str:
        return self._drain(final=True)

    def _drain(self, final: bool) -> str:
        pieces = []
        while True:
            unit = self._take_unit(final)
            if unit is None:
                break
            pieces.append(self._process(unit))
        return "".join(pieces)

    def _take_unit(self, final: bool) -> str | None:
        if not self.buffer:
            return None

        card_start = self.buffer.find(self.CARD_OPEN)
        card_end = self.buffer.find(self.CARD_CLOSE)

        if card_start != -1 and (card_end == -1 or card_start < card_end):
            if card_start > 0:
                return self._cut(card_start)
            if card_end == -1:
                if final:
                    return self._cut(len(self.buffer))
                return None
            return self._cut(card_end + len(self.CARD_CLOSE))

        if card_end != -1 and card_start == -1:
            return self._cut(card_end + len(self.CARD_CLOSE))

        match = self.SENTENCE_END_RE.search(self.buffer)
        if match is not None:
            return self._cut(match.end())

        if len(self.buffer) >= self.max_chars:
            return self._cut(self.max_chars)

        if final:
            return self._cut(len(self.buffer))
        return None

    def _cut(self, end: int) -> str:
        unit = self.buffer[:end]
        self.buffer = self.buffer[end:]
        return unit

    def _process(self, unit: str) -> str:
        if not unit:
            return ""
        self.raw_text += unit
        rewritten = rewrite_diagnosis_segment(unit)
        decision = check_output(rewritten, scope=self.scope)
        if decision.blocked:
            raise UnsafeStream(decision, rewritten, self.raw_text)
        self.emitted_text += rewritten
        return rewritten

