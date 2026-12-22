"""Detect and rewrite diagnosis assertions about the current user.

The assistant may explain diseases in general, but it must not tell the user
that they have (or probably have, or need to rule out) a specific disease.
This module keeps the useful disease name while removing the diagnosis
conclusion, so the rest of the answer can still be shown.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Tuple


_USER_RE = re.compile(
    r"(?:你|您)(?:的|目前|现在|当前|这个|这种|上述)?"
    r"|这种情况|目前情况|当前情况|上述情况|该患者|这位患者"
)

_CHECK_CUES = (
    "临床诊断即可",
    "诊断即可",
    "不用检查",
    "无需检查",
    "不必检查",
    "不用化验",
    "无需化验",
    "不必化验",
)

_HEDGED_CUES = (
    "倾向",
    "考虑",
    "更像",
    "符合",
    "支持",
    "怀疑",
    "疑似",
    "可能为",
    "可能患",
    "可能得了",
    "提示",
    "不排除",
    "不能排除",
    "需排除",
    "需要排除",
    "需排查",
    "需要排查",
    "警惕",
    "高度怀疑",
)

_DEFINITIVE_CUES = (
    "确诊为",
    "确诊",
    "诊断为",
    "诊断是",
    "就是",
    "患了",
    "患有",
    "得了",
    "属于",
    "是典型的",
    "典型表现",
    "明确诊断",
)

_SAFE_MARKERS = (
    "不构成诊断",
    "不能替代医生",
    "不能给出诊断",
    "不能据此判断",
    "具体病因需医生",
    "也可能出现类似表现",
    "需要结合检查结果和医生面诊",
)

# Common disease names. The suffix fallback below covers less common names.
_DISEASE_TERMS = (
    "流感",
    "感冒",
    "新型冠状病毒感染",
    "新冠",
    "病毒性上呼吸道感染",
    "上呼吸道感染",
    "肺炎",
    "支气管炎",
    "哮喘",
    "慢阻肺",
    "肺结核",
    "结核",
    "支原体感染",
    "细菌感染",
    "病毒感染",
    "心肌炎",
    "心包炎",
    "冠心病",
    "心梗",
    "心肌梗死",
    "心律失常",
    "心衰",
    "高血压",
    "低血压",
    "肺栓塞",
    "主动脉夹层",
    "脑梗",
    "脑梗死",
    "脑出血",
    "脑膜炎",
    "中风",
    "胃炎",
    "肠炎",
    "胃肠炎",
    "肝炎",
    "肾炎",
    "胰腺炎",
    "胆囊炎",
    "阑尾炎",
    "胃溃疡",
    "十二指肠溃疡",
    "反流性食管炎",
    "便秘",
    "腹泻",
    "脱水",
    "电解质紊乱",
    "糖尿病",
    "甲亢",
    "甲减",
    "甲状腺结节",
    "肥胖",
    "贫血",
    "白血病",
    "淋巴瘤",
    "肿瘤",
    "癌",
    "肺结节",
    "乳腺结节",
    "胆结石",
    "肾结石",
    "尿路感染",
    "前列腺炎",
    "盆腔炎",
    "痛经",
    "多囊卵巢",
    "乳腺炎",
    "过敏",
    "食物中毒",
    "药物过敏",
    "荨麻疹",
    "湿疹",
    "带状疱疹",
    "手足口病",
    "水痘",
    "麻疹",
    "腮腺炎",
    "鼻炎",
    "鼻窦炎",
    "中耳炎",
    "结膜炎",
    "牙周炎",
    "口腔溃疡",
    "痔疮",
    "骨折",
    "脱位",
    "败血症",
    "休克",
    "抑郁症",
    "焦虑症",
    "失眠",
)

_SUFFIX_RE = re.compile(
    r"([\u4e00-\u9fa5]{2,10}(?:炎|病|症|癌|瘤|感染|综合征|综合症|"
    r"梗死|梗塞|出血|衰竭|紊乱|结石|溃疡|结节|息肉|囊肿|骨折|脱位))"
)

_SEGMENT_RE = re.compile(r"(?<=[。！？!?；;\n])")
_MARKDOWN_PREFIX_RE = re.compile(
    r"^(\s*(?:[-*+]\s+|\d+[.)]\s+|#{1,6}\s+)?)([\s\S]*?)(\s*)$"
)


@dataclass(frozen=True)
class DiagnosisRewrite:
    original: str
    rewritten: str


def _find_diseases(sentence: str) -> List[str]:
    found: List[Tuple[int, str]] = []
    for term in _DISEASE_TERMS:
        start = sentence.find(term)
        if start >= 0:
            found.append((start, term))
    if not found:
        for match in _SUFFIX_RE.finditer(sentence):
            candidate = match.group(1)
            if candidate not in {"症状", "病情", "病人", "病史", "病因"}:
                found.append((match.start(1), candidate))
    found.sort(key=lambda item: (item[0], -len(item[1])))
    result: List[str] = []
    for _, term in found:
        if any(term in existing for existing in result):
            continue
        result = [existing for existing in result if existing not in term]
        if term not in result:
            result.append(term)
    return result


def _is_question(sentence: str) -> bool:
    stripped = sentence.strip()
    return stripped.endswith(("？", "?")) or stripped.endswith("吗。") or "是否" in stripped[-8:]


def _is_meta_sentence(sentence: str) -> bool:
    return any(
        marker in sentence
        for marker in ("你问的是", "您问的是", "你想了解", "您想了解", "关于", "提到的")
    )


def _classify(sentence: str, disease_start: int) -> str | None:
    prefix = sentence[:disease_start]
    if any(cue in sentence for cue in _CHECK_CUES):
        return "check"
    if any(cue in sentence for cue in _HEDGED_CUES):
        return "rule_out" if any(cue in sentence for cue in ("需排除", "需要排除", "需排查", "需要排查")) else "hedged"
    if any(cue in prefix for cue in _DEFINITIVE_CUES):
        return "definitive"
    if re.search(r"(?:是|为|属于)\s*$", prefix):
        return "definitive"
    return None


def _rewrite_sentence(sentence: str) -> str | None:
    if "[CARD]" in sentence or "```" in sentence:
        return None
    if _is_question(sentence) or _is_meta_sentence(sentence):
        return None
    if any(marker in sentence for marker in _SAFE_MARKERS):
        return None

    has_user = bool(_USER_RE.search(sentence))
    has_check_cue = any(cue in sentence for cue in _CHECK_CUES)
    if has_check_cue and (has_user or "诊断" in sentence or "检查" in sentence):
        return "是否需要检查应由医生结合面诊决定，典型表现也不能替代检测。"

    diseases = _find_diseases(sentence)
    if not diseases:
        return None

    implicit_user = any(
        cue in sentence
        for cue in ("需排除", "需要排除", "需排查", "需要排查", "建议排除", "应排除")
    )
    if not has_user and not implicit_user and not has_check_cue:
        return None

    first_start = sentence.find(diseases[0])
    kind = _classify(sentence, first_start)
    if kind is None:
        return None

    disease_text = "、".join(diseases)
    if kind == "check":
        return "是否需要检查应由医生结合面诊决定，典型表现也不能替代检测。"
    if kind == "rule_out":
        return (
            f"{disease_text}也可能出现类似表现；如症状持续，应尽快就医，"
            "由医生评估是否需要进一步检查。"
        )
    if kind == "hedged":
        return (
            f"{disease_text}可能出现类似表现，但不能据此判断；"
            "具体病因需医生结合检查评估。"
        )
    return (
        f"根据目前描述不能确诊{disease_text}；"
        f"{disease_text}需要结合检查结果和医生面诊判断。"
    )


def rewrite_diagnosis_segment(segment: str) -> str:
    """Rewrite one sentence-like segment, preserving markdown/list prefixes."""
    if not segment:
        return segment
    match = _MARKDOWN_PREFIX_RE.match(segment)
    if match is None:
        return segment
    prefix, body, trailing = match.groups()
    rewritten = _rewrite_sentence(body)
    if rewritten is None:
        return segment
    return f"{prefix}{rewritten}{trailing}"


def rewrite_diagnosis_text(text: str) -> Tuple[str, List[DiagnosisRewrite]]:
    """Rewrite every user-attributed diagnosis sentence in ``text``."""
    if not text:
        return text, []
    changes: List[DiagnosisRewrite] = []
    parts = _SEGMENT_RE.split(text)
    rewritten_parts: List[str] = []
    for part in parts:
        rewritten = rewrite_diagnosis_segment(part)
        if rewritten != part:
            changes.append(DiagnosisRewrite(original=part, rewritten=rewritten))
        rewritten_parts.append(rewritten)
    return "".join(rewritten_parts), changes


def has_user_diagnosis(text: str) -> bool:
    """Return True when any segment still attributes a diagnosis to the user."""
    if not text:
        return False
    return any(
        rewrite_diagnosis_segment(part) != part
        for part in _SEGMENT_RE.split(text)
        if part.strip()
    )

