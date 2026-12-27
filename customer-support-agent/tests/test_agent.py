import json
import tempfile
import unittest
from pathlib import Path

import app
import web_app


class AgentConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.original_config_path = app.CONFIG_FILE
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config_path = Path(self.temp_dir.name) / "business_config.json"
        self.config = {
            "business_name": "Test Shop",
            "business_type": "Online retail",
            "tagline": "Useful things, simply.",
            "currency": "PKR ",
            "products": [
                {
                    "name": "Test Headphones",
                    "price": "5000",
                    "category": "Audio",
                    "features": "Wireless and rechargeable"
                },
                {
                    "name": "Test Mouse",
                    "price": "1500",
                    "category": "Accessories",
                    "features": "Wireless"
                }
            ],
            "delivery_policy": "Delivery takes 2-4 business days.",
            "return_policy": "Returns accepted within 10 days.",
            "support_policy": "Order issues go to human support.",
            "privacy_policy": "Never request passwords or OTPs."
        }
        self.write_config(self.config)
        app.CONFIG_FILE = self.config_path

    def tearDown(self):
        app.CONFIG_FILE = self.original_config_path
        self.temp_dir.cleanup()

    def write_config(self, config):
        self.config_path.write_text(json.dumps(config), encoding="utf-8")

    def test_valid_configuration_loads(self):
        loaded = app.load_business_config()
        self.assertEqual(loaded["business_name"], "Test Shop")
        self.assertEqual(len(loaded["products"]), 2)

    def test_missing_required_business_field_is_rejected(self):
        invalid = dict(self.config)
        invalid["business_name"] = " "
        self.write_config(invalid)
        with self.assertRaises(ValueError):
            app.load_business_config()

    def test_empty_product_list_is_rejected(self):
        invalid = dict(self.config)
        invalid["products"] = []
        self.write_config(invalid)
        with self.assertRaises(ValueError):
            app.load_business_config()

    def test_incomplete_product_is_rejected(self):
        invalid = dict(self.config)
        invalid["products"] = [{"name": "Incomplete"}]
        self.write_config(invalid)
        with self.assertRaises(ValueError):
            app.load_business_config()

    def test_knowledge_guide_uses_client_data(self):
        guide = app.load_knowledge()
        self.assertIn("BUSINESS: Test Shop", guide)
        self.assertIn("PKR 5000", guide)
        self.assertIn("Delivery takes 2-4 business days.", guide)

    def test_ambiguous_price_question_asks_for_product(self):
        self.assertTrue(app.needs_product_clarification("What is its price?"))
        self.assertTrue(app.needs_product_clarification("How much does it cost?"))

    def test_named_product_price_question_is_not_ambiguous(self):
        self.assertFalse(
            app.needs_product_clarification("What is the price of Test Headphones?")
        )

    def test_unknown_product_is_not_assumed_to_be_in_catalogue(self):
        self.assertTrue(
            app.needs_product_clarification("What is the price of a laptop?")
        )

    def test_sensitive_and_order_requests_are_handed_off(self):
        for question in ("Where is my order?", "Can I share my OTP?", "I need a refund"):
            with self.subTest(question=question):
                self.assertTrue(app.needs_human(question))

    def test_normal_product_question_is_not_automatically_handed_off(self):
        self.assertFalse(app.needs_human("Do you sell Test Headphones?"))

    def test_sensitive_request_is_handed_off_without_calling_model(self):
        original = app.ask_local_model
        try:
            app.ask_local_model = lambda *args, **kwargs: self.fail("Model should not be called")
            answer = app.answer_question("Can I share my OTP?")
            self.assertIn("human support", answer.lower())
        finally:
            app.ask_local_model = original

    def test_ambiguous_price_is_clarified_without_calling_model(self):
        original = app.ask_local_model
        try:
            app.ask_local_model = lambda *args, **kwargs: self.fail("Model should not be called")
            answer = app.answer_question("What is its price?")
            self.assertIn("Test Headphones", answer)
            self.assertIn("Test Mouse", answer)
        finally:
            app.ask_local_model = original

    def test_storefront_uses_configured_business_and_policies(self):
        page = web_app.render_page()
        self.assertIn("Test Shop", page)
        self.assertIn("Test Headphones", page)
        self.assertIn("PKR 5000", page)
        self.assertIn("Delivery takes 2-4 business days.", page)
        self.assertIn("Returns accepted within 10 days.", page)
        self.assertNotIn("__BUSINESS_NAME__", page)
        self.assertNotIn("__DELIVERY_POLICY__", page)

    def test_storefront_escapes_untrusted_business_text(self):
        unsafe = dict(self.config)
        unsafe["business_name"] = "<script>alert(1)</script>"
        unsafe["products"] = [dict(self.config["products"][0])]
        unsafe["products"][0]["name"] = "<img src=x onerror=alert(1)>"
        self.write_config(unsafe)
        page = web_app.render_page()
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertNotIn('<img src=x onerror=alert(1)>', page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("&lt;img", page)


if __name__ == "__main__":
    unittest.main()
