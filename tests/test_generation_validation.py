"""Exercise the real generation functions with offline provider doubles."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]


def load_module(path):
    dependencies = (
        "dotenv", "langchain_google_genai", "langchain_core",
        "langchain_core.prompts", "langchain_core.output_parsers",
        "langchain_core.runnables", "src.rag.vector_store",
    )
    spec = importlib.util.spec_from_file_location("offline_generation", ROOT / path)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {name: MagicMock() for name in dependencies}), patch.object(sys, "path", sys.path[:]):
        spec.loader.exec_module(module)
    return module


class CRMGenerationTest(unittest.TestCase):
    def setUp(self):
        module = load_module("src/agent/message_generator.py")
        self.generator = module.CRMMessageGenerator.__new__(module.CRMMessageGenerator)
        self.generator.personas = {"C001": dict.fromkeys(
            ("age_group", "skin_type", "skin_concern", "preferred_brand",
             "lifestyle_keyword", "purchase_history"), "demo")}
        self.generator.brand_tones = {}
        self.generator.vector_store = MagicMock()
        self.generator.vector_store.search_products.return_value = [{
            "content": "dummy product", "metadata": dict.fromkeys(
                ("brand", "product_name", "category", "price", "tags"), "demo")}]
        self.chain = MagicMock()
        self.generator._build_crm_chain = MagicMock(return_value=self.chain)
        self.chain.invoke.return_value = "제목: 안내\n본문: 더미 제품을 소개합니다."

    def test_empty_search_does_not_call_model(self):
        self.generator.vector_store.search_products.return_value = []
        with self.assertRaises(ValueError):
            self.generator.generate_crm_message("C001")
        self.generator._build_crm_chain.assert_not_called()

    def test_invalid_count_does_not_search_or_call_model(self):
        for count in (0, -1, True, 1.5, "3", None):
            with self.subTest(count=count), self.assertRaises(ValueError):
                self.generator.generate_crm_message("C001", num_products=count)
        self.generator.vector_store.search_products.assert_not_called()
        self.generator._build_crm_chain.assert_not_called()

    def test_malformed_model_response_is_rejected(self):
        for message in (None, 42, "", "   ", "제목: 안내", "본문: 내용",
                        "제목: \n본문: 내용", "제목: 안내\n본문: ",
                        "제목: 안내\n라벨 없는 내용", "설명\n제목: 안내\n본문: 내용",
                        "제목: 하나\n제목: 둘\n본문: 내용",
                        "제목: 안내\n본문: 하나\n본문: 둘",
                        "제목: " + "가" * 41 + "\n본문: 내용",
                        "제목: 안내\n본문: " + "가" * 351):
            with self.subTest(message=message), self.assertRaises(ValueError):
                self.chain.invoke.return_value = message
                self.generator.generate_crm_message("C001")

    def test_multiline_body_and_embedded_labels_are_preserved(self):
        self.chain.invoke.return_value = "제목: 안내\n\n본문: 첫 문장.\n다음 문장: 본문: 표시도 유지."
        result = self.generator.generate_crm_message("C001")
        self.assertEqual(result["title"], "안내")
        self.assertEqual(result["body"], "첫 문장. 다음 문장: 본문: 표시도 유지.")
        self.assertEqual(len(result["recommended_products"]), 1)

    def test_exact_length_limits_are_accepted(self):
        self.chain.invoke.return_value = "제목: " + "가" * 40 + "\n본문: " + "나" * 350
        result = self.generator.generate_crm_message("C001")
        self.assertEqual(len(result["body"]), 350)

    def test_provider_failure_is_propagated(self):
        self.chain.invoke.side_effect = RuntimeError("provider unavailable")
        with self.assertRaisesRegex(RuntimeError, "provider unavailable"):
            self.generator.generate_crm_message("C001")


class FreeformGenerationTest(unittest.TestCase):
    def setUp(self):
        self.module = load_module("src/agent/__init__.py")
        self.chain = self.module.ChatPromptTemplate.from_messages.return_value.__or__.return_value.__or__.return_value

    def test_missing_key_is_an_error_not_generated_copy(self):
        with patch.dict("os.environ", {"GOOGLE_API_KEY": ""}):
            with self.assertRaises(ValueError):
                self.module.get_marketing_message("dummy topic")
        self.module.ChatGoogleGenerativeAI.assert_not_called()

    def test_invalid_topic_does_not_call_provider(self):
        with patch.dict("os.environ", {"GOOGLE_API_KEY": "offline"}):
            for topic in (None, 42, "", "   "):
                with self.subTest(topic=topic), self.assertRaises(ValueError):
                    self.module.get_marketing_message(topic)
        self.module.ChatGoogleGenerativeAI.assert_not_called()

    def test_blank_or_nontext_response_is_rejected(self):
        with patch.dict("os.environ", {"GOOGLE_API_KEY": "offline"}):
            for response in (None, 42, "", "   "):
                self.chain.invoke.return_value = response
                with self.subTest(response=response), self.assertRaises(ValueError):
                    self.module.get_marketing_message("dummy topic")

    def test_valid_copy_is_returned(self):
        self.chain.invoke.return_value = "더미 제품 안내"
        with patch.dict("os.environ", {"GOOGLE_API_KEY": "offline"}):
            self.assertEqual(self.module.get_marketing_message("dummy topic"), "더미 제품 안내")


if __name__ == "__main__":
    unittest.main()
