"""医学信息来源引用的单元测试。"""

import unittest

from medical_citations import (
    MEDICAL_CITATION_PROMPT,
    MEDICAL_SOURCES,
    SOURCES_BY_KEY,
    _TOPIC_RULES,
    _matched_rules,
    build_medical_sources_block,
    select_sources,
    should_cite,
    strip_medical_sources_block,
)


class MedicalCitationsTests(unittest.TestCase):
    def test_flu_answer_selects_respiratory_sources(self):
        text = (
            "你的情况更像流感或病毒性上呼吸道感染。建议居家休息、补液，"
            "并在医生指导下判断是否需要奥司他韦。"
        )
        sources = select_sources(text)
        self.assertGreaterEqual(len(sources), 2)
        self.assertEqual(sources[0].key, "cdc_flu_1")
        self.assertIn("chinacdc.cn", sources[0].url)

    def test_medication_and_cardiac_topics_are_covered(self):
        text = (
            "服用布洛芬前请确认过敏史和肝肾功能。若退热后持续心悸、水肿，"
            "需要排查病毒性心肌炎，请尽快就医。"
        )
        keys = {source.key for source in select_sources(text)}
        self.assertTrue(keys.intersection({"msd_drugs", "nmpa"}))
        self.assertTrue(keys.intersection({"nccd", "who_cvd", "who_hypertension"}))

    def test_short_greeting_has_no_citations(self):
        self.assertFalse(should_cite("你好"))
        self.assertEqual(build_medical_sources_block("你好"), "")

    def test_short_medical_answer_still_gets_citations(self):
        block = build_medical_sources_block("发烧了，多喝温水并注意休息。")
        self.assertIn("**参考来源**", block)
        self.assertIn("](https://", block)

    def test_short_non_medical_answer_has_no_citations(self):
        self.assertFalse(should_cite("今天天气不错，适合散步。"))

    def test_existing_sources_are_not_duplicated(self):
        text = "这是一段足够长的医学回答。" * 4 + "\n\n**参考来源**（点击链接查看原文）"
        self.assertFalse(should_cite(text))
        self.assertEqual(build_medical_sources_block(text), "")

    def test_model_generated_source_block_is_replaced(self):
        text = (
            "流感发热期间要注意休息和补液。" * 3
            + "\n\n---\n\n**参考来源**\n1. [编造来源](https://example.com/fake)"
        )
        stripped = strip_medical_sources_block(text)
        self.assertNotIn("example.com", stripped)
        self.assertNotIn("参考来源", stripped)

    def test_alternate_source_headings_are_stripped(self):
        text = (
            "流感发热期间要注意休息和补液。" * 3
            + "\n\n### 参考资料\n1. [编造来源](https://example.com/fake)"
        )
        stripped = strip_medical_sources_block(text)
        self.assertNotIn("example.com", stripped)
        self.assertNotIn("参考资料", stripped)

    def test_inline_source_mention_is_not_treated_as_a_source_block(self):
        text = "你可以参考来源可靠的医院和医生建议，再决定是否就诊。"
        self.assertEqual(strip_medical_sources_block(text), text)

    def test_inline_source_mention_does_not_suppress_citations(self):
        text = "你可以参考来源可靠的医院和医生建议，再决定是否就诊。" * 3
        block = build_medical_sources_block(text)
        self.assertIn("**参考来源**", block)

    def test_card_payload_does_not_block_citation(self):
        text = (
            "根据你的描述，目前更像是病毒性上呼吸道感染，建议到内科就诊，"
            "并结合血常规和流感抗原检测结果进一步判断。"
            '[CARD]{"type": "medical_result", "data": {"summary": "发热三天"}}[/CARD]'
        )
        block = build_medical_sources_block(text)
        self.assertIn("**参考来源**", block)

    def test_card_only_answer_still_gets_citations(self):
        text = (
            '[CARD]{"type": "medical_result", "data": '
            '{"summary": "发热三天，建议内科就诊", '
            '"recommended_department": "内科"}}[/CARD]'
        )
        block = build_medical_sources_block(text)
        self.assertIn("**参考来源**", block)

    def test_general_fallback_uses_official_sources(self):
        text = "这是一段没有明显专科关键词的普通健康说明，用于确认兜底来源是否生效。"
        sources = select_sources(text)
        self.assertGreaterEqual(len(sources), 2)
        self.assertEqual(sources[0].key, "chinacdc")

    def test_citation_block_contains_clickable_links(self):
        block = build_medical_sources_block(
            "流感发热期间要注意补液和休息，如果出现呼吸困难请及时就医。"
        )
        self.assertIn("**参考来源**", block)
        self.assertIn("](https://", block)
        self.assertIn("不能替代医生面诊", block)

    def test_medication_answer_adds_dosage_safety_note(self):
        block = build_medical_sources_block(
            "布洛芬和对乙酰氨基酚的剂量应该如何安排？请给出具体服用方法。"
        )
        self.assertIn("用药提醒", block)
        self.assertIn("不要自行调整处方药剂量", block)

    def test_source_catalog_is_unique_and_https(self):
        keys = [source.key for source in MEDICAL_SOURCES]
        self.assertEqual(len(keys), len(set(keys)))
        for source in MEDICAL_SOURCES:
            with self.subTest(source=source.key):
                self.assertTrue(source.url.startswith("https://"))
                self.assertTrue(source.title)
                self.assertTrue(source.publisher)

    def test_topic_rules_reference_known_sources(self):
        for rule in _TOPIC_RULES:
            for key in rule.source_keys:
                with self.subTest(key=key):
                    self.assertIn(key, SOURCES_BY_KEY)

    def test_citation_prompt_forbids_fabricated_sources_and_claims(self):
        self.assertIn("不得自行编造参考来源", MEDICAL_CITATION_PROMPT)
        self.assertIn("不编造具体研究数据", MEDICAL_CITATION_PROMPT)
        self.assertIn("不得对用户下诊断结论", MEDICAL_CITATION_PROMPT)
        self.assertIn("需排除", MEDICAL_CITATION_PROMPT)

    def test_latin_keywords_use_word_boundaries(self):
        for text in ("This is a fact about the product.", "Please use the exact wording."):
            with self.subTest(text=text):
                self.assertEqual(select_sources(text), select_sources("你好"))

    def test_120_requires_emergency_context(self):
        self.assertNotIn("急救", [rule.keywords[0] for rule in _matched_rules("心率120次/分")])
        self.assertIn("急救", [rule.keywords[0] for rule in _matched_rules("请立即拨打120")])

    def test_negation_does_not_hide_other_positive_topics(self):
        self.assertIn("流感", [rule.keywords[0] for rule in _matched_rules("没有发热，只是咳嗽")])
        self.assertIn("心肌炎", [rule.keywords[0] for rule in _matched_rules("不是心脏病，但胸痛")])

    def test_lab_and_imaging_topics_use_distinct_sources(self):
        lab = [source.key for source in select_sources("血常规和肝功能检查报告怎么看")]
        imaging = [source.key for source in select_sources("需要做CT检查吗")]
        self.assertEqual(lab[0], "medlineplus_lab")
        self.assertEqual(imaging[0], "msd_lab")


if __name__ == "__main__":
    unittest.main()
