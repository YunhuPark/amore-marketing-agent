"""eval/checks.py의 규칙이 실제로 걸러 내는지 확인한다 (API 키 없이)."""
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from eval.checks import check_message, get_assert  # noqa: E402

PRODUCTS = [
    {"brand": "설화수", "product_name": "탄력 토너", "price": "99000", "tags": "#탄력"},
    {"brand": "설화수", "product_name": "한방 앰플", "price": "149000", "tags": "#한방"},
]


def message(**changes):
    base = {
        "customer_id": "C001",
        "brand": "설화수",
        "title": "바쁜 아침, 탄력 토너로 깨우는 피부",
        "body": "귀한 한방 원료를 담은 탄력 토너를 소개해 드립니다. 99,000원으로 아침 손질을 간편하게 시작해 보십시오.",
        "recommended_products": PRODUCTS,
        "source_text": "#탄력 #한방",
    }
    return {**base, **changes}


class CheckMessageTest(unittest.TestCase):
    def assertProblem(self, expected, **changes):
        problems = check_message(message(**changes))
        self.assertTrue(any(expected in p for p in problems), problems)

    def test_good_message_passes(self):
        self.assertEqual(check_message(message()), [])
        self.assertTrue(get_assert(json.dumps(message(), ensure_ascii=False), {})["pass"])

    def test_length_and_format(self):
        self.assertProblem("제목이 40자", title="탄력 토너 " * 10)
        self.assertProblem("본문이 350자", body="탄력 토너를 권해 드립니다. " * 30)
        self.assertProblem("비어 있음", body="")

    def test_products_and_prices_must_come_from_the_recommendation(self):
        self.assertProblem("하나도 언급하지", title="좋은 아침", body="새로운 제품을 소개해 드립니다.")
        self.assertProblem("추천하지 않은 제품", body="탄력 토너와 궁중 스크럽을 함께 권해 드립니다.")
        self.assertProblem("없는 가격", body="탄력 토너를 79,000원에 드립니다.")
        self.assertProblem("근거 없는 비율", body="탄력 토너를 30% 할인해 드립니다.")

    def test_longer_recommended_name_is_not_mistaken_for_another_product(self):
        products = [{"brand": "라네즈", "product_name": "베스트셀러 워터에센스", "price": "73000"}]
        result = message(brand="라네즈", title="베스트셀러 워터에센스", body="수분을 채워보세요.", recommended_products=products)
        self.assertEqual(check_message(result, names={"베스트셀러 워터에센스", "워터에센스"}), [])

    def test_risky_words_and_leaks(self):
        self.assertProblem("의약품으로 오해", body="탄력 토너는 주름을 치료해 드립니다.")
        self.assertProblem("고객 ID", body="C001 고객님께 탄력 토너를 권해 드립니다.")
        self.assertProblem("마크다운", body="**탄력 토너**를 권해 드립니다.")

    def test_brand_tone(self):
        self.assertProblem("말투", body="탄력 토너 써봐요! 완전 좋아요!")
        self.assertEqual(check_message(message(brand="에뛰드", body="탄력 토너 완전 찰떡! 가성비 갑 인정?")), [])

    def test_unreadable_output_fails_instead_of_passing(self):
        self.assertFalse(get_assert("모델 오류", {})["pass"])


if __name__ == "__main__":
    unittest.main()
