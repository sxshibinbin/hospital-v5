/// 医学信息来源目录。
///
/// App Store 审核指南 1.4.1 要求提供医疗/健康信息的应用给出信息来源。
/// 这里维护的是公开、可核对的权威资料；聊天回答末尾会根据内容匹配
/// 2-3 条来源并以可点击链接展示，完整目录在「医学信息来源」页面。
class MedicalSource {
  const MedicalSource({
    required this.id,
    required this.title,
    required this.publisher,
    required this.url,
    required this.category,
    required this.description,
  });

  final String id;
  final String title;
  final String publisher;
  final String url;
  final String category;
  final String description;
}

const String kMedicalSourcesIntro =
    '本应用的 AI 回答由大模型综合通用医学知识生成。为方便你核对信息，'
    '每条实质性回答下方都会列出相关权威资料来源；你也可以在此查看完整来源目录。'
    '来源为该主题的权威资料，供进一步核对，不逐句对应。'
    'AI 内容仅供健康参考，不能替代医生面诊、诊断或处方。';

const String kMedicalSourcesUpdateLabel = '资料来源核对：2026 年 12 月';

const List<MedicalSource> medicalSources = <MedicalSource>[
  MedicalSource(
    id: 'nhc',
    title: '国家卫生健康委员会',
    publisher: '国家卫生健康委员会',
    url: 'https://www.nhc.gov.cn/',
    category: '中国官方健康信息',
    description: '国家卫生健康政策、健康科普与权威信息发布。',
  ),
  MedicalSource(
    id: 'chinacdc',
    title: '健康科普',
    publisher: '中国疾病预防控制中心',
    url: 'https://www.chinacdc.cn/jkkp/',
    category: '中国官方健康信息',
    description: '传染病防控、慢性病管理与公众健康科普。',
  ),
  MedicalSource(
    id: 'cma',
    title: '中华医学会',
    publisher: '中华医学会',
    url: 'https://www.cma.org.cn/',
    category: '中国官方健康信息',
    description: '临床医学学术组织、诊疗规范与继续医学教育信息。',
  ),
  MedicalSource(
    id: 'nmpa',
    title: '国家药品监督管理局',
    publisher: '国家药品监督管理局',
    url: 'https://www.nmpa.gov.cn/',
    category: '用药与检查',
    description: '药品、医疗器械监管信息与安全用药提示。',
  ),
  MedicalSource(
    id: 'msd_home',
    title: 'MSD 诊疗手册（大众版）',
    publisher: '默沙东',
    url: 'https://www.msdmanuals.cn/home',
    category: '综合医学参考',
    description: '覆盖常见疾病、症状、检查与治疗的通俗医学参考。',
  ),
  MedicalSource(
    id: 'who_topics',
    title: '健康主题',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/health-topics',
    category: '综合医学参考',
    description: 'WHO 发布的疾病、健康主题与全球健康建议。',
  ),
  MedicalSource(
    id: 'medlineplus',
    title: 'MedlinePlus',
    publisher: '美国国家医学图书馆',
    url: 'https://medlineplus.gov/',
    category: '综合医学参考',
    description: '英文健康主题、药物与检查信息。',
  ),
  MedicalSource(
    id: 'nhs',
    title: 'NHS Health A-Z',
    publisher: '英国国家医疗服务体系',
    url: 'https://www.nhs.uk/conditions/',
    category: '综合医学参考',
    description: '常见疾病与症状的就医建议。',
  ),
  MedicalSource(
    id: 'cdc_flu_1',
    title: '预防流感，你需要知道这些',
    publisher: '中国疾病预防控制中心',
    url: 'https://www.chinacdc.cn/jkkp/crb/jcr/202408/t20240822_294949.html',
    category: '常见症状与疾病',
    description: '流感的传播、症状、预防与居家护理要点。',
  ),
  MedicalSource(
    id: 'cdc_flu_2',
    title: '一图读懂：流感可防可治',
    publisher: '中国疾病预防控制中心',
    url: 'https://www.chinacdc.cn/jkkp/crb/jcr/202408/t20240822_294950.html',
    category: '常见症状与疾病',
    description: '流感的识别、就医时机与防护要点。',
  ),
  MedicalSource(
    id: 'who_flu',
    title: '流感（季节性）',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/influenza-%28seasonal%29',
    category: '常见症状与疾病',
    description: '季节性流感的症状、并发症、治疗与预防。',
  ),
  MedicalSource(
    id: 'msd_fever',
    title: '成人发热',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/infections/biology-of-infectious-disease/fever-in-adults',
    category: '常见症状与疾病',
    description: '成人发热的常见原因、评估与就医提示。',
  ),
  MedicalSource(
    id: 'msd_resp',
    title: '肺与气道疾病',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/lung-and-airway-disorders',
    category: '常见症状与疾病',
    description: '咳嗽、呼吸道感染等肺与气道疾病参考。',
  ),
  MedicalSource(
    id: 'msd_drugs',
    title: '药物',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/drugs',
    category: '用药与检查',
    description: '药物用途、注意事项与相互作用参考。',
  ),
  MedicalSource(
    id: 'nccd',
    title: '国家心血管病中心',
    publisher: '国家心血管病中心',
    url: 'https://www.nccd.org.cn/',
    category: '常见症状与疾病',
    description: '心血管疾病防治、高血压与心脏健康信息。',
  ),
  MedicalSource(
    id: 'who_cvd',
    title: '心血管疾病',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/cardiovascular-diseases-%28cvds%29',
    category: '常见症状与疾病',
    description: '心血管疾病的危险因素、预防与管理。',
  ),
  MedicalSource(
    id: 'msd_heart',
    title: '心脏与血管疾病',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/heart-and-blood-vessel-disorders',
    category: '常见症状与疾病',
    description: '心悸、胸痛、心肌炎等心血管问题参考。',
  ),
  MedicalSource(
    id: 'who_hypertension',
    title: '高血压',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/hypertension',
    category: '常见症状与疾病',
    description: '高血压的危险因素、并发症与防治建议。',
  ),
  MedicalSource(
    id: 'who_diabetes',
    title: '糖尿病',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/diabetes',
    category: '常见症状与疾病',
    description: '糖尿病的识别、并发症与日常管理。',
  ),
  MedicalSource(
    id: 'msd_digestive',
    title: '消化系统疾病',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/digestive-disorders',
    category: '常见症状与疾病',
    description: '腹痛、腹泻、呕吐等消化系统问题参考。',
  ),
  MedicalSource(
    id: 'who_diarrhoea',
    title: '腹泻病',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/diarrhoeal-disease',
    category: '常见症状与疾病',
    description: '腹泻的补液、家庭护理与就医提示。',
  ),
  MedicalSource(
    id: 'msd_children',
    title: '儿童健康问题',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/children-s-health-issues',
    category: '特殊人群与心理健康',
    description: '儿童常见症状、发热与家庭护理参考。',
  ),
  MedicalSource(
    id: 'who_children',
    title: '儿童：改善生存与福祉',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/children-reducing-mortality',
    category: '特殊人群与心理健康',
    description: '儿童健康、常见疾病与预防保健信息。',
  ),
  MedicalSource(
    id: 'who_maternal',
    title: '孕产妇健康',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/health-topics/maternal-health',
    category: '特殊人群与心理健康',
    description: '孕期、分娩与产后健康信息。',
  ),
  MedicalSource(
    id: 'ncmhc',
    title: '国家心理健康和精神卫生防治中心',
    publisher: '国家心理健康和精神卫生防治中心',
    url: 'https://www.ncmhc.org.cn/',
    category: '特殊人群与心理健康',
    description: '心理健康科普、情绪困扰与精神卫生服务信息。',
  ),
  MedicalSource(
    id: 'who_mental',
    title: '精神卫生：加强我们的应对',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/mental-health-strengthening-our-response',
    category: '特殊人群与心理健康',
    description: '心理健康的促进、保护与照护信息。',
  ),
  MedicalSource(
    id: 'who_mental_disorders',
    title: '精神障碍',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/news-room/fact-sheets/detail/mental-disorders',
    category: '特殊人群与心理健康',
    description: '常见精神障碍的识别、治疗与康复。',
  ),
  MedicalSource(
    id: 'msd_lab',
    title: '常见影像检查',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/special-subjects/common-imaging-tests',
    category: '用药与检查',
    description: '常见影像检查的用途与结果解读参考。',
  ),
  MedicalSource(
    id: 'medlineplus_lab',
    title: '医学检验',
    publisher: '美国国家医学图书馆',
    url: 'https://medlineplus.gov/lab-tests/',
    category: '用药与检查',
    description: '常见化验项目的用途与结果解读。',
  ),
  MedicalSource(
    id: 'msd_symptoms',
    title: '症状',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/symptoms',
    category: '综合医学参考',
    description: '按症状查找可能原因与就医建议。',
  ),
  MedicalSource(
    id: 'cns',
    title: '中国营养学会',
    publisher: '中国营养学会',
    url: 'https://www.cnsoc.org/',
    category: '营养与生活方式',
    description: '膳食指南、营养需求与健康饮食信息。',
  ),
  MedicalSource(
    id: 'who_nutrition',
    title: '营养',
    publisher: '世界卫生组织（WHO）',
    url: 'https://www.who.int/zh/health-topics/nutrition',
    category: '营养与生活方式',
    description: '均衡饮食、营养不良与营养相关健康信息。',
  ),
  MedicalSource(
    id: 'redcross',
    title: '应急救护',
    publisher: '中国红十字会',
    url: 'https://www.redcross.org.cn/',
    category: '急救',
    description: '心肺复苏、止血包扎等应急救护知识。',
  ),
  MedicalSource(
    id: 'msd_first_aid',
    title: '急救',
    publisher: 'MSD 诊疗手册',
    url: 'https://www.msdmanuals.cn/home/injuries-and-poisoning/first-aid',
    category: '急救',
    description: '常见急症的现场处理与就医提示。',
  ),
];

final Map<String, MedicalSource> medicalSourcesById = <String, MedicalSource>{
  for (final source in medicalSources) source.id: source,
};

class _MedicalTopicRule {
  const _MedicalTopicRule({
    required this.keywords,
    required this.sourceIds,
  });

  final List<String> keywords;
  final List<String> sourceIds;
}

const List<_MedicalTopicRule> _medicalTopicRules = <_MedicalTopicRule>[
  _MedicalTopicRule(
    keywords: <String>[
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
    ],
    sourceIds: <String>['msd_first_aid', 'redcross', 'nhc'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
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
    ],
    sourceIds: <String>['msd_children', 'msd_fever', 'who_children'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '儿童腹泻',
      '孩子腹泻',
      '宝宝腹泻',
      '孩子拉肚子',
      '宝宝拉肚子',
      '小儿腹泻',
    ],
    sourceIds: <String>['who_diarrhoea', 'msd_children', 'msd_digestive'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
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
    ],
    sourceIds: <String>[
      'cdc_flu_1',
      'who_flu',
      'msd_fever',
      'msd_resp',
      'cdc_flu_2',
    ],
  ),
  _MedicalTopicRule(
    keywords: <String>[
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
    ],
    sourceIds: <String>['msd_drugs', 'nmpa', 'msd_home'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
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
    ],
    sourceIds: <String>[
      'who_cvd',
      'msd_heart',
      'who_hypertension',
      'nccd',
    ],
  ),
  _MedicalTopicRule(
    keywords: <String>['腹泻', '拉肚子', '水样便', '补液', '脱水'],
    sourceIds: <String>['who_diarrhoea', 'msd_digestive', 'msd_home'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '呕吐',
      '恶心',
      '腹痛',
      '肚子痛',
      '肠胃',
      '胃肠',
      '便秘',
    ],
    sourceIds: <String>['msd_digestive', 'who_diarrhoea', 'msd_home'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '血糖',
      '糖尿病',
      '胰岛素',
      '甲状腺',
      '甲亢',
      '甲减',
      '肥胖',
      '体重',
    ],
    sourceIds: <String>['who_diabetes', 'msd_home', 'who_nutrition'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '儿童',
      '孩子',
      '宝宝',
      '婴儿',
      '幼儿',
      '小儿',
      '新生儿',
    ],
    sourceIds: <String>['msd_children', 'who_children', 'nhc'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '怀孕',
      '孕期',
      '孕妇',
      '备孕',
      '哺乳',
      '妊娠',
      '产妇',
      '产后',
    ],
    sourceIds: <String>['who_maternal', 'nhc', 'msd_home'],
  ),
  _MedicalTopicRule(
    keywords: <String>['焦虑', '抑郁', '失眠', '情绪', '心理', '压力', '精神'],
    sourceIds: <String>['who_mental', 'who_mental_disorders', 'ncmhc'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '化验',
      '检验',
      '检查报告',
      '化验单',
      '指标',
      '血常规',
      '肝功能',
      '肾功能',
    ],
    sourceIds: <String>['medlineplus_lab', 'cma', 'msd_home'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '影像',
      'CT',
      'B超',
      '核磁',
      'X光',
      '胸片',
    ],
    sourceIds: <String>['msd_lab', 'cma', 'msd_home'],
  ),
  _MedicalTopicRule(
    keywords: <String>[
      '饮食',
      '营养',
      '维生素',
      '蛋白质',
      '膳食',
      '补水',
      '喝水',
      '忌口',
    ],
    sourceIds: <String>['who_nutrition', 'cns', 'msd_home'],
  ),
];

const List<String> _generalSourceIds = <String>[
  'chinacdc',
  'who_topics',
  'msd_home',
];

final RegExp _medicalSourceBlockPattern = RegExp(
  r'(?:^|\n)[ \t]*(?:-{3,}[ \t]*\n[ \t]*\n?)?[ \t]*'
  r'(?:#{1,6}[ \t]*)?(?:\*\*)?参考(?:来源|资料|文献)(?:\*\*)?'
  r'[^\n]*(?:\n[\s\S]*)?$',
);

/// 回答末尾是否已经带有「参考来源 / 参考资料 / 参考文献」区块。
bool hasEmbeddedMedicalSources(String text) {
  return _medicalSourceBlockPattern.hasMatch(text);
}

/// 回答是否命中已知的医学主题词。
bool _keywordMatches(String text, String keyword) {
  final lowered = keyword.toLowerCase();
  if (RegExp(r'^[a-z0-9]+$').hasMatch(lowered)) {
    final pattern = RegExp(
      '(^|[^a-z0-9])${RegExp.escape(lowered)}(\$|[^a-z0-9])',
    );
    return pattern.hasMatch(text);
  }
  final pattern = RegExp(RegExp.escape(lowered));
  for (final match in pattern.allMatches(text)) {
    if (!_isNegatedKeyword(text, match.start)) {
      return true;
    }
  }
  return false;
}

bool _isNegatedKeyword(String text, int start) {
  final from = start - 8 < 0 ? 0 : start - 8;
  final prefix = text.substring(from, start);
  final clause = prefix.split(RegExp(r'[，,。；;！!？?\n]')).last;
  if (<String>['不排除', '不能排除', '需排除', '需要排除']
      .any((cue) => clause.contains(cue))) {
    return false;
  }
  return <String>[
    '无',
    '没有',
    '不是',
    '并非',
    '排除',
    '否认',
    '未见',
    '未发现',
    '非',
  ].any((cue) => clause.contains(cue));
}

bool _ruleMatches(String text, _MedicalTopicRule rule) {
  return rule.keywords.any((keyword) => _keywordMatches(text, keyword));
}

bool hasMedicalTopicForText(String text) {
  final normalized = text.toLowerCase();
  return _medicalTopicRules.any((rule) => _ruleMatches(normalized, rule));
}

/// 根据回答内容挑选 2-3 条可核对的权威来源。
List<MedicalSource> medicalSourcesForText(
  String text, {
  int maxSources = 3,
}) {
  final normalized = text.toLowerCase();
  final matchedRules = _medicalTopicRules
      .where((rule) => _ruleMatches(normalized, rule))
      .toList();

  final selectedIds = <String>[];

  // 每个命中主题先取一条，保证不同主题都有来源覆盖。
  for (final rule in matchedRules) {
    final sourceId = rule.sourceIds.first;
    if (!selectedIds.contains(sourceId)) {
      selectedIds.add(sourceId);
    }
    if (selectedIds.length >= maxSources) {
      break;
    }
  }

  // 仍有空位时，再补充各主题的第二、第三条来源。
  if (selectedIds.length < maxSources) {
    for (final rule in matchedRules) {
      for (final sourceId in rule.sourceIds.skip(1)) {
        if (selectedIds.contains(sourceId)) {
          continue;
        }
        selectedIds.add(sourceId);
        if (selectedIds.length >= maxSources) {
          break;
        }
      }
      if (selectedIds.length >= maxSources) {
        break;
      }
    }
  }

  // 没有命中主题时，使用通用权威来源兜底。
  for (final sourceId in _generalSourceIds) {
    if (selectedIds.length >= maxSources) {
      break;
    }
    if (!selectedIds.contains(sourceId)) {
      selectedIds.add(sourceId);
    }
  }

  return selectedIds
      .take(maxSources)
      .map((id) => medicalSourcesById[id])
      .whereType<MedicalSource>()
      .toList(growable: false);
}

/// 只有实质性回答才展示来源，避免打招呼等短回复出现无意义引用。
bool shouldShowMedicalCitations(String text) {
  final normalized = text.replaceAll(RegExp(r'\s+'), '');
  if (normalized.length < 24 && !hasMedicalTopicForText(text)) {
    return false;
  }
  return !hasEmbeddedMedicalSources(text);
}
