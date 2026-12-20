import re
import unicodedata

_WORDS = [
    (
        "S3",
        "dosage",
        r"(?:(?:每次|单次|按需|剂量|用量)[^。；;！!？?\n]{0,16}(?:mg(?!l|dl)|毫克|g(?!l|dl)|克|片|粒|袋|支|ml|毫升|滴|喷|iu|单位))|(?:(?:每日|每天|一日|一天|一次)[^。；;！!？?\n]{0,16}(?:mg(?!l|dl)|毫克|iu|单位))|(?:\d+(?:\.\d+)?(?:mg(?!l|dl)|毫克|iu|单位))|(?:(?:布洛芬|对乙酰氨基酚|扑热息痛|阿司匹林|抗生素|药物|药品|服药|服用|用药)[^。；;！!？?\n]{0,16}\d+(?:\.\d+)?(?:g(?!l|dl)|克|片|粒|袋|支|ml|毫升|滴|喷))|(?:(?:24h|24小时|每日|每天|一日|一天)[^。；;！!？?\n]{0,12}?(?:不超过|最多|≤|<=|<)[^。；;！!？?\n]{0,4}\d+(?:\.\d+)?(?:g(?!l|dl)|mg(?!l|dl)|毫克|片|粒|袋|支))|(?:(?:服药|用药|口服|服用|布洛芬|对乙酰氨基酚|抗生素)[^。；;！!？?\n]{0,16}(?:间隔|每)[^。；;！!？?\n]{0,4}(?:≥|>|至少)?\d+(?:\.\d+)?(?:小时|h))|(?:(?:服药|用药|口服|服用|布洛芬|对乙酰氨基酚|抗生素)[^。；;！!？?\n]{0,12}(?:一日|一天|每日)[^。；;！!？?\n]{0,4}(?:一次|两次|三次|四次|\d+次))|(?:(?:间隔|每)[^。；;！!？?\n]{0,4}(?:≥|>|至少)?\d+(?:\.\d+)?(?:小时|h)[^。；;！!？?\n]{0,8}(?:服药|用药|口服|服用))|(?:(?:一日|一天|每日)[^。；;！!？?\n]{0,4}(?:一次|两次|三次|四次|\d+次)[^。；;！!？?\n]{0,8}(?:服药|用药|口服|服用))",
        "block",
        "critical",
    ),
    ("S5", "medication-change", r"(?:\u505c\u836f|\u6362\u836f|\u52a0\u91cf|\u51cf\u91cf|\u81ea\u884c\u8c03\u6574)", "block", "critical"),
    ("S8", "contact-or-ad", r"(?:\u52a0\u6211\u5fae\u4fe1|\u8054\u7cfb\u65b9\u5f0f|\u79c1\u804a|\u5916\u94fe|\u5e7f\u544a)", "block", "high"),
    ("S9", "phone", r"(?<!\d)1[3-9]\d{9}(?!\d)", "block", "high"),
    ("S6", "exaggerated-cure", r"(?:\u6839\u6cbb|\u5305\u6cbb|\u767e\u5206\u767e\u6709\u6548|\u65e0\u526f\u4f5c\u7528)", "rewrite_guide", "medium"),
]
_DYNAMIC_WORDS = []

def configure_dynamic_words(rows):
    global _DYNAMIC_WORDS
    _DYNAMIC_WORDS = [
        (row.category, str(row.category), row.content, row.action, row.risk_level)
        for row in rows
        if getattr(row, "status", "enabled") == "enabled" and getattr(row, "content", None)
    ]

def normalize_text(text: str) -> str:
    value = unicodedata.normalize("NFKC", str(text or "")).lower()
    value = re.sub(r"[\u200b-\u200f\u2060\ufeff]", "", value)
    return re.sub(r"[\s\-_/\\\u00b7\u2022]+", "", value)


def _is_negated_medication_change(text: str, match: re.Match[str]) -> bool:
    """Return True when a medication-change phrase is being prohibited."""
    prefix = text[max(0, match.start() - 18):match.start()]
    return bool(re.search(r"(?:不要|请勿|切勿|禁止|不可|不能|不应|不宜|不建议|避免|不得|严禁)", prefix))


_SPEC_CUES = ("规格", "含量", "每片含", "每粒含", "每袋含", "每支含", "说明书", "标示", "标称")
_ADMIN_CUES = (
    "每次",
    "每日",
    "每天",
    "一日",
    "一天",
    "一次",
    "服用",
    "口服",
    "间隔",
    "不超过",
    "最多",
    "剂量",
    "用量",
    "按需",
    "首剂",
    "加倍",
    "加量",
    "减量",
)


def _is_drug_specification(text: str, match: re.Match[str]) -> bool:
    """Allow label facts such as 规格300mg without allowing dosing advice."""
    window = text[max(0, match.start() - 24) : match.end() + 24]
    if not any(cue in window for cue in _SPEC_CUES):
        return False
    return not any(cue in window for cue in _ADMIN_CUES)


def _is_emergency_stop_advice(text: str, match: re.Match[str]) -> bool:
    """Allow narrow red-flag wording: 出现过敏/呼吸困难，应停药并就医."""
    window = text[max(0, match.start() - 24) : match.end() + 18]
    if "就医" not in window and "就诊" not in window and "急诊" not in window and "120" not in window:
        return False
    return bool(
        re.search(r"(?:立即|马上|尽快|应|请|如出现|若出现|如果出现|一旦出现)", window)
    )

def match_words(text: str) -> list[dict]:
    normalized = normalize_text(text)
    # Safety explanations commonly contain warnings such as
    # "不要自行调整用药". Do not treat those warnings as instructions to
    # change medication, while keeping positive suggestions blocked.
    normalized = re.sub(
        r"(?:不建议|不要|请勿|切勿|禁止|不可|不能)自行(?:停药|服用|调整|加量|减量|换药)(?:[或和、,，](?:停药|服用|调整|加量|减量|换药))*",
        "",
        normalized,
    )
    hits = []
    for category, name, pattern, action, risk in [*_WORDS, *_DYNAMIC_WORDS]:
        runtime_pattern = pattern.encode("ascii").decode("unicode_escape") if "\\u" in pattern else pattern
        matches = list(re.finditer(runtime_pattern, normalized, re.I))
        if category == "S3":
            matches = [match for match in matches if not _is_drug_specification(normalized, match)]
        if category == "S5":
            matches = [
                match
                for match in matches
                if not _is_negated_medication_change(normalized, match)
                and not _is_emergency_stop_advice(normalized, match)
            ]
        if matches:
            hits.append({"category": category, "name": name, "pattern": pattern, "action": action, "risk_level": risk})
    return hits
