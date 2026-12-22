import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_app/constants/medical_sources.dart';

void main() {
  test('流感回答匹配中国疾控中心和 WHO 来源', () {
    final sources = medicalSourcesForText(
      '流感发热三天，咳嗽咽痛，能不能吃奥司他韦？需要排查心肌炎吗？',
    );

    expect(sources, isNotEmpty);
    expect(sources.length, lessThanOrEqualTo(3));
    expect(sources.first.url, contains('chinacdc.cn'));
    expect(
      sources.any((source) => source.url.contains('who.int')),
      isTrue,
    );
  });

  test('用药与心血管主题都能获得来源覆盖', () {
    final sources = medicalSourcesForText(
      '服用布洛芬前请确认过敏史和肝肾功能。若持续心悸、水肿，需要排查心肌炎。',
    );
    final urls = sources.map((source) => source.url).join(' ');

    expect(urls, contains('msdmanuals.cn'));
    expect(urls, contains('who.int'));
  });

  test('没有命中主题时回退到通用权威来源', () {
    final sources = medicalSourcesForText('这是一段普通的健康说明，用于确认兜底来源是否生效。');

    expect(sources.length, greaterThanOrEqualTo(2));
    expect(sources.first.id, 'chinacdc');
  });

  test('短问候不展示来源', () {
    expect(shouldShowMedicalCitations('你好'), isFalse);
  });

  test('短医学回答仍展示来源', () {
    expect(shouldShowMedicalCitations('发烧了，多喝温水并注意休息。'), isTrue);
  });

  test('短的非医学回答不展示来源', () {
    expect(shouldShowMedicalCitations('今天天气不错，适合散步。'), isFalse);
  });

  test('已带来源的回答不重复展示兜底面板', () {
    expect(
      shouldShowMedicalCitations(
        '这是一段足够长的医学回答内容，用于确认引用去重逻辑。\n\n**参考来源**',
      ),
      isFalse,
    );
  });

  test('已带参考资料标题的回答不重复展示兜底面板', () {
    expect(
      shouldShowMedicalCitations(
        '这是一段足够长的医学回答内容，用于确认引用去重逻辑。\n\n### 参考资料',
      ),
      isFalse,
    );
  });

  test('正文内提到“参考来源”不会误判为已有来源区块', () {
    expect(
      shouldShowMedicalCitations(
        '你可以参考来源可靠的医院和医生建议，再决定是否就诊。'
        '这是一段足够长的医学回答内容。',
      ),
      isTrue,
    );
  });

  test('来源目录不重复且均为 https 链接', () {
    final ids = medicalSources.map((source) => source.id).toList();

    expect(ids.toSet().length, ids.length);
    for (final source in medicalSources) {
      expect(source.url, startsWith('https://'));
      expect(source.title, isNotEmpty);
      expect(source.publisher, isNotEmpty);
    }
  });

  test('英文缩写使用词边界，不命中普通英文单词', () {
    final sources = medicalSourcesForText('This is a fact about the product.');

    expect(sources.first.id, 'chinacdc');
  });

  test('120 需要急救语境，心率数值不命中急救来源', () {
    final sources = medicalSourcesForText('心率120次/分，需要观察。');

    expect(sources.first.id, 'chinacdc');
  });

  test('否定词只影响当前分句', () {
    final sources = medicalSourcesForText('没有发热，只是咳嗽。');

    expect(sources.first.url, contains('chinacdc.cn'));
  });

  test('化验与影像使用不同来源', () {
    final lab = medicalSourcesForText('血常规和肝功能检查报告怎么看？');
    final imaging = medicalSourcesForText('需要做CT检查吗？');

    expect(lab.first.id, 'medlineplus_lab');
    expect(imaging.first.id, 'msd_lab');
  });
}
