# 医学信息来源引用。
#
# App Store 审核指南 1.4.1 要求提供医疗/健康信息的应用给出信息来源。
# 大模型不应自行编造文献或 URL，因此这里维护一份经过人工核对的权威来源
# 目录，并在每段实质性医学回答末尾追加固定的「参考来源」Markdown 区块。
# 聊天页也会根据同一份目录做兜底展示；两边修改时需保持来源一致。

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List, Sequence


@dataclass(frozen=True)
class MedicalSource:
    key: str
    title: str
    publisher: str
    url: str
    category: str
    description: str


MEDICAL_SOURCES: Sequence[MedicalSource] = (
    MedicalSource(
        key='nhc',
        title='国家卫生健康委员会',
        publisher='国家卫生健康委员会',
        url='https://www.nhc.gov.cn/',
        category='中国官方健康信息',
        description='国家卫生健康政策、健康科普与权威信息发布。',
    ),
    MedicalSource(
        key='chinacdc',
        title='健康科普',
        publisher='中国疾病预防控制中心',
        url='https://www.chinacdc.cn/jkkp/',
        category='中国官方健康信息',
        description='传染病防控、慢性病管理与公众健康科普。',
    ),
    MedicalSource(
        key='cma',
        title='中华医学会',
        publisher='中华医学会',
        url='https://www.cma.org.cn/',
        category='中国官方健康信息',
        description='临床医学学术组织、诊疗规范与继续医学教育信息。',
    ),
    MedicalSource(
        key='nmpa',
        title='国家药品监督管理局',
        publisher='国家药品监督管理局',
        url='https://www.nmpa.gov.cn/',
        category='用药与检查',
        description='药品、医疗器械监管信息与安全用药提示。',
    ),
    MedicalSource(
        key='msd_home',
        title='MSD 诊疗手册（大众版）',
        publisher='默沙东',
        url='https://www.msdmanuals.cn/home',
        category='综合医学参考',
        description='覆盖常见疾病、症状、检查与治疗的通俗医学参考。',
    ),
    MedicalSource(
        key='who_topics',
        title='健康主题',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/health-topics',
        category='综合医学参考',
        description='WHO 发布的疾病、健康主题与全球健康建议。',
    ),
    MedicalSource(
        key='cdc_flu_1',
        title='预防流感，你需要知道这些',
        publisher='中国疾病预防控制中心',
        url='https://www.chinacdc.cn/jkkp/crb/jcr/202408/t20240822_294949.html',
        category='常见症状与疾病',
        description='流感的传播、症状、预防与居家护理要点。',
    ),
    MedicalSource(
        key='who_flu',
        title='流感（季节性）',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/influenza-%28seasonal%29',
        category='常见症状与疾病',
        description='季节性流感的症状、并发症、治疗与预防。',
    ),
    MedicalSource(
        key='msd_fever',
        title='成人发热',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/infections/biology-of-infectious-disease/fever-in-adults',
        category='常见症状与疾病',
        description='成人发热的常见原因、评估与就医提示。',
    ),
    MedicalSource(
        key='msd_drugs',
        title='药物',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/drugs',
        category='用药与检查',
        description='药物用途、注意事项与相互作用参考。',
    ),
    MedicalSource(
        key='nccd',
        title='国家心血管病中心',
        publisher='国家心血管病中心',
        url='https://www.nccd.org.cn/',
        category='常见症状与疾病',
        description='心血管疾病防治、高血压与心脏健康信息。',
    ),
    MedicalSource(
        key='who_cvd',
        title='心血管疾病',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/cardiovascular-diseases-%28cvds%29',
        category='常见症状与疾病',
        description='心血管疾病的危险因素、预防与管理。',
    ),
    MedicalSource(
        key='who_hypertension',
        title='高血压',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/hypertension',
        category='常见症状与疾病',
        description='高血压的危险因素、并发症与防治建议。',
    ),
    MedicalSource(
        key='who_diabetes',
        title='糖尿病',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/diabetes',
        category='常见症状与疾病',
        description='糖尿病的识别、并发症与日常管理。',
    ),
    MedicalSource(
        key='msd_digestive',
        title='消化系统疾病',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/digestive-disorders',
        category='常见症状与疾病',
        description='腹痛、腹泻、呕吐等消化系统问题参考。',
    ),
    MedicalSource(
        key='who_diarrhoea',
        title='腹泻病',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/diarrhoeal-disease',
        category='常见症状与疾病',
        description='腹泻的补液、家庭护理与就医提示。',
    ),
    MedicalSource(
        key='msd_children',
        title='儿童健康问题',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/children-s-health-issues',
        category='特殊人群与心理健康',
        description='儿童常见症状、发热与家庭护理参考。',
    ),
    MedicalSource(
        key='who_children',
        title='儿童：改善生存与福祉',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/children-reducing-mortality',
        category='特殊人群与心理健康',
        description='儿童健康、常见疾病与预防保健信息。',
    ),
    MedicalSource(
        key='who_maternal',
        title='孕产妇健康',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/health-topics/maternal-health',
        category='特殊人群与心理健康',
        description='孕期、分娩与产后健康信息。',
    ),
    MedicalSource(
        key='ncmhc',
        title='国家心理健康和精神卫生防治中心',
        publisher='国家心理健康和精神卫生防治中心',
        url='https://www.ncmhc.org.cn/',
        category='特殊人群与心理健康',
        description='心理健康科普、情绪困扰与精神卫生服务信息。',
    ),
    MedicalSource(
        key='who_mental',
        title='精神卫生：加强我们的应对',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/mental-health-strengthening-our-response',
        category='特殊人群与心理健康',
        description='心理健康的促进、保护与照护信息。',
    ),
    MedicalSource(
        key='msd_lab',
        title='常见影像检查',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/special-subjects/common-imaging-tests',
        category='用药与检查',
        description='常见影像检查的用途与结果解读参考。',
    ),
    MedicalSource(
        key='cns',
        title='中国营养学会',
        publisher='中国营养学会',
        url='https://www.cnsoc.org/',
        category='营养与生活方式',
        description='膳食指南、营养需求与健康饮食信息。',
    ),
    MedicalSource(
        key='who_nutrition',
        title='营养',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/health-topics/nutrition',
        category='营养与生活方式',
        description='均衡饮食、营养不良与营养相关健康信息。',
    ),
    MedicalSource(
        key='redcross',
        title='应急救护',
        publisher='中国红十字会',
        url='https://www.redcross.org.cn/',
        category='急救',
        description='心肺复苏、止血包扎等应急救护知识。',
    ),
    MedicalSource(
        key='msd_first_aid',
        title='急救',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/injuries-and-poisoning/first-aid',
        category='急救',
        description='常见急症的现场处理与就医提示。',
    ),
    MedicalSource(
        key='medlineplus',
        title='MedlinePlus',
        publisher='美国国家医学图书馆',
        url='https://medlineplus.gov/',
        category='综合医学参考',
        description='英文健康主题、药物与检查信息。',
    ),
    MedicalSource(
        key='nhs',
        title='NHS Health A-Z',
        publisher='英国国家医疗服务体系',
        url='https://www.nhs.uk/conditions/',
        category='综合医学参考',
        description='常见疾病与症状的就医建议。',
    ),
    MedicalSource(
        key='cdc_flu_2',
        title='一图读懂：流感可防可治',
        publisher='中国疾病预防控制中心',
        url='https://www.chinacdc.cn/jkkp/crb/jcr/202408/t20240822_294950.html',
        category='常见症状与疾病',
        description='流感的识别、就医时机与防护要点。',
    ),
    MedicalSource(
        key='msd_resp',
        title='肺与气道疾病',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/lung-and-airway-disorders',
        category='常见症状与疾病',
        description='咳嗽、呼吸道感染等肺与气道疾病参考。',
    ),
    MedicalSource(
        key='msd_heart',
        title='心脏与血管疾病',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/heart-and-blood-vessel-disorders',
        category='常见症状与疾病',
        description='心悸、胸痛、心肌炎等心血管问题参考。',
    ),
    MedicalSource(
        key='who_mental_disorders',
        title='精神障碍',
        publisher='世界卫生组织（WHO）',
        url='https://www.who.int/zh/news-room/fact-sheets/detail/mental-disorders',
        category='特殊人群与心理健康',
        description='常见精神障碍的识别、治疗与康复。',
    ),
    MedicalSource(
        key='msd_symptoms',
        title='症状',
        publisher='MSD 诊疗手册',
        url='https://www.msdmanuals.cn/home/symptoms',
        category='综合医学参考',
        description='按症状查找可能原因与就医建议。',
    ),
    MedicalSource(
        key='medlineplus_lab',
        title='医学检验',
        publisher='美国国家医学图书馆',
        url='https://medlineplus.gov/lab-tests/',
        category='用药与检查',
        description='常见化验项目的用途与结果解读。',
    ),
)

SOURCES_BY_KEY = {source.key: source for source in MEDICAL_SOURCES}


@dataclass(frozen=True)
class _TopicRule:
    keywords: Sequence[str]
    source_keys: Sequence[str]
    priority: int = 0


_TOPIC_RULES: Sequence[_TopicRule] = (
    _TopicRule(
        keywords=(
            '急救',
            '心肺复苏',
            '呼吸困难',
            '意识不清',
            '昏迷',
            '大出血',
            '抽搐',
            '窒息',
            '拨打120',
            '120急救',
            '呼叫120',
            '急诊',
        ),
        source_keys=('msd_first_aid', 'redcross', 'nhc'),
        priority=100,
    ),
    _TopicRule(
        keywords=(
            '儿童发热',
            '儿童发烧',
            '孩子发烧',
            '孩子发热',
            '宝宝发烧',
            '宝宝发热',
            '小儿发热',
            '小儿发烧',
            '婴儿发烧',
            '婴儿发热',
        ),
        source_keys=('msd_children', 'msd_fever', 'who_children'),
        priority=85,
    ),
    _TopicRule(
        keywords=(
            '儿童腹泻',
            '孩子腹泻',
            '宝宝腹泻',
            '孩子拉肚子',
            '宝宝拉肚子',
            '小儿腹泻',
        ),
        source_keys=('who_diarrhoea', 'msd_children', 'msd_digestive'),
        priority=85,
    ),
    _TopicRule(
        keywords=(
            '流感',
            '感冒',
            '发热',
            '发烧',
            '咳嗽',
            '咽痛',
            '喉咙痛',
            '鼻塞',
            '流涕',
            '呼吸道',
            '肺炎',
            '病毒',
            '奥司他韦',
            '抗原',
            '支原体',
        ),
        source_keys=('cdc_flu_1', 'who_flu', 'msd_fever', 'msd_resp', 'cdc_flu_2'),
        priority=60,
    ),
    _TopicRule(
        keywords=(
            '用药',
            '药物',
            '吃药',
            '服药',
            '剂量',
            '抗生素',
            '布洛芬',
            '对乙酰氨基酚',
            '扑热息痛',
            '相互作用',
            '说明书',
            '处方',
        ),
        source_keys=('msd_drugs', 'nmpa', 'msd_home'),
        priority=70,
    ),
    _TopicRule(
        keywords=(
            '心肌炎',
            '心脏',
            '心悸',
            '心慌',
            '胸痛',
            '血压',
            '高血压',
            '水肿',
            '心血管',
            '冠心病',
            '心梗',
            '心律',
        ),
        source_keys=('who_cvd', 'msd_heart', 'who_hypertension', 'nccd'),
        priority=70,
    ),
    _TopicRule(
        keywords=(
            '腹泻',
            '拉肚子',
            '水样便',
            '补液',
            '脱水',
        ),
        source_keys=('who_diarrhoea', 'msd_digestive', 'msd_home'),
        priority=60,
    ),
    _TopicRule(
        keywords=(
            '呕吐',
            '恶心',
            '腹痛',
            '肚子痛',
            '肠胃',
            '胃肠',
            '便秘',
        ),
        source_keys=('msd_digestive', 'who_diarrhoea', 'msd_home'),
        priority=50,
    ),
    _TopicRule(
        keywords=(
            '血糖',
            '糖尿病',
            '胰岛素',
            '甲状腺',
            '甲亢',
            '甲减',
            '肥胖',
            '体重',
        ),
        source_keys=('who_diabetes', 'msd_home', 'who_nutrition'),
        priority=50,
    ),
    _TopicRule(
        keywords=(
            '儿童',
            '孩子',
            '宝宝',
            '婴儿',
            '幼儿',
            '小儿',
            '新生儿',
        ),
        source_keys=('msd_children', 'nhc', 'who_children'),
        priority=80,
    ),
    _TopicRule(
        keywords=(
            '怀孕',
            '孕期',
            '孕妇',
            '备孕',
            '哺乳',
            '妊娠',
            '产妇',
            '产后',
        ),
        source_keys=('who_maternal', 'nhc', 'msd_home'),
        priority=90,
    ),
    _TopicRule(
        keywords=('焦虑', '抑郁', '失眠', '情绪', '心理', '压力', '精神'),
        source_keys=('who_mental', 'who_mental_disorders', 'ncmhc'),
        priority=50,
    ),
    _TopicRule(
        keywords=(
            '化验',
            '检验',
            '检查报告',
            '化验单',
            '指标',
            '血常规',
            '肝功能',
            '肾功能',
        ),
        source_keys=('medlineplus_lab', 'cma', 'msd_home'),
        priority=40,
    ),
    _TopicRule(
        keywords=(
            '影像',
            'CT',
            'B超',
            '核磁',
            'X光',
            '胸片',
        ),
        source_keys=('msd_lab', 'cma', 'msd_home'),
        priority=40,
    ),
    _TopicRule(
        keywords=(
            '饮食',
            '营养',
            '维生素',
            '蛋白质',
            '膳食',
            '补水',
            '喝水',
            '忌口',
        ),
        source_keys=('who_nutrition', 'cns', 'msd_home'),
        priority=20,
    ),
)

_GENERAL_SOURCE_KEYS: Sequence[str] = ('chinacdc', 'who_topics', 'msd_home')

_CARD_BLOCK_PATTERN = re.compile(r'\[CARD\].*?\[/CARD\]', re.S)
_CITATION_BLOCK_PATTERN = re.compile(
    r'(?s)(?:\A|\n)[ \t]*(?:-{3,}[ \t]*\n[ \t]*\n?)?'
    r'[ \t]*(?:#{1,6}[ \t]*)?(?:\*\*)?参考(?:来源|资料|文献)(?:\*\*)?'
    r'[^\n]*(?:\n.*)?\Z'
)

_MEDICATION_KEYWORDS = (
    '用药',
    '药物',
    '吃药',
    '服药',
    '剂量',
    '抗生素',
    '布洛芬',
    '对乙酰氨基酚',
    '扑热息痛',
    '处方',
)


def _visible_text(text: str) -> str:
    return _CARD_BLOCK_PATTERN.sub(' ', text or '')


def strip_medical_sources_block(text: str) -> str:
    """Remove a trailing source block, including model-generated ones."""
    return _CITATION_BLOCK_PATTERN.sub('', text or '').rstrip()


def _has_medical_sources_block(text: str) -> bool:
    return bool(_CITATION_BLOCK_PATTERN.search(text or ''))


def _has_medical_topic(text: str) -> bool:
    visible = _visible_text(text or '')
    if _matched_rules(visible):
        return True
    return any(
        list(_keyword_occurrences(visible, keyword))
        for keyword in _MEDICATION_KEYWORDS
    )


def should_cite(text: str) -> bool:
    # 实质性回答才追加来源；短问候或已带来源的回答不重复追加。
    raw = (text or '').strip()
    visible = _visible_text(raw).strip()
    if (
        len(visible) < 24
        and '[CARD]' not in raw
        and not _has_medical_topic(visible)
    ):
        return False
    return not _has_medical_sources_block(raw)


_ASCII_KEYWORD_RE = re.compile(r'^[a-z0-9]+$')
_NEGATORS = ('无', '没有', '不是', '并非', '排除', '否认', '未见', '未发现', '非')


def _keyword_occurrences(text: str, keyword: str):
    lowered = keyword.lower()
    if _ASCII_KEYWORD_RE.match(lowered):
        pattern = re.compile(
            r'(?<![a-z0-9])' + re.escape(lowered) + r'(?![a-z0-9])'
        )
        yield from pattern.finditer(text)
        return
    yield from re.compile(re.escape(lowered)).finditer(text)


def _is_negated_keyword(text: str, start: int) -> bool:
    prefix = text[max(0, start - 8):start]
    prefix = re.split(r'[，,。；;！!？?\n]', prefix)[-1]
    if any(cue in prefix for cue in ('不排除', '不能排除', '需排除', '需要排除')):
        return False
    return any(negator in prefix for negator in _NEGATORS)


def _rule_matches(text: str, rule: _TopicRule) -> bool:
    for keyword in rule.keywords:
        for match in _keyword_occurrences(text, keyword):
            if not _is_negated_keyword(text, match.start()):
                return True
    return False


def _matched_rules(text: str) -> List[_TopicRule]:
    visible = _visible_text(text or '').lower()
    matched = [rule for rule in _TOPIC_RULES if _rule_matches(visible, rule)]
    order = {id(rule): index for index, rule in enumerate(_TOPIC_RULES)}
    matched.sort(key=lambda rule: (-rule.priority, order[id(rule)]))
    return matched


def _select_sources_with_meta(text: str, max_sources: int = 3):
    matched_rules = _matched_rules(text)

    selected_keys: List[str] = []

    # 每个命中主题先取一条，保证不同主题都有来源覆盖。
    for rule in matched_rules:
        key = rule.source_keys[0]
        if key not in selected_keys:
            selected_keys.append(key)
        if len(selected_keys) >= max_sources:
            break

    # 仍有空位时补充各主题的第二、第三条来源。
    if len(selected_keys) < max_sources:
        for rule in matched_rules:
            for key in rule.source_keys[1:]:
                if key in selected_keys:
                    continue
                selected_keys.append(key)
                if len(selected_keys) >= max_sources:
                    break
            if len(selected_keys) >= max_sources:
                break

    # 没有命中主题时使用通用权威来源兜底。
    for key in _GENERAL_SOURCE_KEYS:
        if len(selected_keys) >= max_sources:
            break
        if key not in selected_keys:
            selected_keys.append(key)

    if not matched_rules and '[CARD]' in (text or ''):
        card_fallback = ('medlineplus_lab', 'msd_lab', 'cma')
        selected_keys = [key for key in card_fallback if key in SOURCES_BY_KEY]

    sources = [SOURCES_BY_KEY[key] for key in selected_keys[:max_sources]]
    return sources, len(matched_rules), not matched_rules


def select_sources(text: str, max_sources: int = 3) -> List[MedicalSource]:
    sources, _, _ = _select_sources_with_meta(text, max_sources=max_sources)
    return sources


def build_medical_sources_block(text: str, max_sources: int = 3) -> str:
    # 生成追加到回答末尾的 Markdown 来源区块；不需要引用时返回空串。
    if not should_cite(text):
        return ''

    sources, matched_count, used_fallback = _select_sources_with_meta(
        text, max_sources=max_sources
    )
    if not sources:
        return ''

    lines = [
        '',
        '---',
        '',
        '**参考来源**',
        '',
        '以下为该主题的权威资料，供进一步核对，不逐句对应。'
        if not used_fallback
        else '以下为相关主题的通用权威入口，供进一步查阅。',
        '',
    ]
    if matched_count > max_sources:
        lines.extend(['仅列出部分主题来源。', ''])
    for index, source in enumerate(sources, start=1):
        lines.append(f'{index}. [{source.publisher}：{source.title}]({source.url})')
    if any(keyword in (text or '') for keyword in _MEDICATION_KEYWORDS):
        lines.extend(
            [
                '',
                '*用药提醒：请按药品说明书或医生、药师指导使用，不要自行调整处方药剂量。*',
            ]
        )
    lines.extend(
        [
            '',
            '*以上内容由 AI 综合医学知识生成，仅供健康参考，不能替代医生面诊、诊断或处方。*',
        ]
    )
    return '\n'.join(lines)


MEDICAL_CITATION_PROMPT = (
    '\n【信息来源与引用规则】\n'
    '1. 不得自行编造参考来源、文献编号或链接；系统会在每条回答末尾自动附上权威来源。\n'
    '2. 涉及疾病、症状、检查、用药、剂量、营养或康复建议时，使用审慎措辞，'
    '并提醒用户以医生面诊、药师审核和药品说明书为准。\n'
    '3. 不提供具体处方剂量；如用户询问剂量，只说明应遵医嘱或按说明书使用，'
    '并建议咨询医生或药师。\n'
    '4. 不编造具体研究数据、疗效倍数、百分比或绝对化结论；无法确认时使用审慎的定性表述。\n'
    '5. 不得对用户下诊断结论，包括“倾向”“考虑”“需排除”“可能为”等鉴别性表述；'
    '应改写为疾病的一般科普，并说明具体病因需医生面诊和检查判断。\n'
)
