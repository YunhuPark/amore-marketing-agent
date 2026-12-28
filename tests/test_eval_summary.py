import unittest

from eval.summary import summarize


def row(success, output="{}", reason="", error=None):
    return {"vars": {"customer_id": "C001", "purpose": "신제품_소개"}, "success": success, "error": error,
            "response": {"output": output}, "gradingResult": {"reason": reason}}


class SummaryTest(unittest.TestCase):
    def test_rule_failures_and_generation_errors_are_counted_apart(self):
        text = summarize({"results": {"results": [
            row(True), row(False, reason="근거 없는 비율: 50%; 고객 ID가 그대로 노출됨"), row(False, output=None, error="PermissionDenied: 403\n자세히"),
        ]}})
        self.assertIn("메시지 3개 중 **1개 통과**, 1개 규칙 위반, 1개 생성 실패", text)
        self.assertIn("근거 없는 비율 1", text)
        self.assertIn("1번: `PermissionDenied: 403`", text)


if __name__ == "__main__":
    unittest.main()
