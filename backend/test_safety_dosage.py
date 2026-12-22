"""Output guard regression tests for explicit medication dosages."""

import unittest

from safety.wordbank import match_words


class DosageGuardTests(unittest.TestCase):
    def assert_dosage_blocked(self, text: str) -> None:
        hits = match_words(text)
        self.assertIn("S3", {hit["category"] for hit in hits})

    def test_review_screenshot_dosage_lines_are_blocked(self):
        cases = [
            "对乙酰氨基酚（扑热息痛）：每次 500-650mg，间隔≥4小时，24h≤4g",
            "布洛芬：每次400mg，必要时服用",
            "成人每次服用500毫克",
            "每日三次，每次1片",
            "每天2次，每次1粒",
            "布洛芬4片",
            "每天服用1片",
            "24h≤4g",
            "每日不超过4g",
            "一天最多4片",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assert_dosage_blocked(text)

    def test_non_medication_quantities_are_not_blocked(self):
        cases = [
            "多喝水，每天1500ml",
            "建议每晚23点前入睡",
            "保证蛋白质摄入，如鸡蛋、豆腐和鱼肉",
            "发热期及退热后48小时内注意休息",
            "每天吃500克蔬菜",
            "每天摄入50克蛋白质",
            "血红蛋白 130g/L，白蛋白 40g/L",
            "每天不超过500克蔬菜",
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertNotIn(
                    "S3",
                    {hit["category"] for hit in match_words(text)},
                )


if __name__ == "__main__":
    unittest.main()
