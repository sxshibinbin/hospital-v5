"""诊断性表述改写与句级流式缓冲的回归测试。"""

import unittest

from safety.diagnosis import has_user_diagnosis, rewrite_diagnosis_text
from safety.stream_guard import SafeOutputBuffer, UnsafeStream


class DiagnosisRewriteTests(unittest.TestCase):
    def test_definitive_diagnosis_is_rewritten(self):
        text = "你就是流感。"
        rewritten, changes = rewrite_diagnosis_text(text)
        self.assertTrue(changes)
        self.assertIn("不能确诊流感", rewritten)
        self.assertFalse(has_user_diagnosis(rewritten))

    def test_hedged_diagnosis_is_rewritten(self):
        text = "你的情况更倾向流感或病毒性上呼吸道感染。"
        rewritten, changes = rewrite_diagnosis_text(text)
        self.assertTrue(changes)
        self.assertIn("可能出现类似表现", rewritten)
        self.assertNotIn("更倾向", rewritten)
        self.assertFalse(has_user_diagnosis(rewritten))

    def test_rule_out_diagnosis_is_rewritten(self):
        text = "需排除病毒性心肌炎。"
        rewritten, changes = rewrite_diagnosis_text(text)
        self.assertTrue(changes)
        self.assertIn("由医生评估", rewritten)
        self.assertNotIn("需排除", rewritten)
        self.assertFalse(has_user_diagnosis(rewritten))

    def test_general_education_is_not_rewritten(self):
        for text in ("流感可能引起发热、咳嗽。", "建议你多休息，流感季节注意防护。"):
            with self.subTest(text=text):
                rewritten, changes = rewrite_diagnosis_text(text)
                self.assertFalse(changes)
                self.assertEqual(rewritten, text)

    def test_list_prefix_is_preserved(self):
        text = "- 你的情况考虑肺炎可能。"
        rewritten, changes = rewrite_diagnosis_text(text)
        self.assertTrue(changes)
        self.assertTrue(rewritten.startswith("- "))


class StreamGuardTests(unittest.TestCase):
    def test_rewrites_before_emitting(self):
        buffer = SafeOutputBuffer()
        chunks = ["你的情况提示更倾向流感", "。建议多休息。"]
        emitted = "".join(buffer.push(chunk) for chunk in chunks) + buffer.flush()
        self.assertIn("可能出现类似表现", emitted)
        self.assertNotIn("更倾向", emitted)

    def test_partial_dosage_is_not_leaked(self):
        buffer = SafeOutputBuffer()
        with self.assertRaises(UnsafeStream):
            buffer.push("对乙酰氨基酚每次500-650mg。")
        self.assertEqual(buffer.emitted_text, "")

    def test_card_block_is_not_split(self):
        buffer = SafeOutputBuffer()
        emitted = buffer.push('说明。\n[CARD]{"type":"medical_result"}[/CARD]\n')
        self.assertIn("[CARD]", emitted)
        self.assertIn("[/CARD]", emitted)


if __name__ == "__main__":
    unittest.main()

