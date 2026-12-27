import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app

SAMPLE = {
    "business_name": "Test Shop",
    "business_type": "Online store",
    "tagline": "Useful things, simply",
    "currency": "$",
    "products": [
        {"name": "Blue Bottle", "price": "12", "category": "Home", "features": "Reusable bottle"},
        {"name": "Desk Lamp", "price": "24", "category": "Home", "features": "LED lamp"}
    ],
    "delivery_policy": "Delivery takes 2-4 days.",
    "return_policy": "Returns within 10 days.",
    "support_policy": "Contact human support for order issues.",
    "privacy_policy": "Never ask for passwords or OTPs."
}

class AgentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.config_path = Path(self.temp.name) / "business_config.json"
        self.config_path.write_text(json.dumps(SAMPLE), encoding="utf-8")
        self.patcher = patch.object(app, "CONFIG_FILE", self.config_path)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.temp.cleanup()

    def test_config_loads_and_uses_business_name(self):
        self.assertEqual(app.load_business_config()["business_name"], "Test Shop")
        self.assertIn("Test Shop", app.load_knowledge())

    def test_ambiguous_price_requests_clarification(self):
        self.assertTrue(app.needs_product_clarification("What is its price?"))
        self.assertFalse(app.needs_product_clarification("What is the price of Blue Bottle?"))

    def test_sensitive_and_order_requests_route_to_human(self):
        for question in ("Can I share my OTP?", "Where is my order?", "I need a refund"):
            self.assertTrue(app.needs_human(question))

    def test_answer_routes_without_calling_model(self):
        with patch.object(app, "ask_local_model") as model:
            answer = app.answer_question("What is its price?")
            model.assert_not_called()
            self.assertIn("Blue Bottle", answer)
            answer = app.answer_question("Can I share my OTP?")
            self.assertIn("human support", answer.lower())
            model.assert_not_called()

    def test_invalid_config_fails_clearly(self):
        self.config_path.write_text('{"business_name": "Only name"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            app.load_business_config()

if __name__ == "__main__":
    unittest.main()
