import unittest

from backend.blueprint import ValidationError, demo_blueprint, validate_request


class BlueprintTests(unittest.TestCase):
    def test_valid_request(self):
        prompt, preferences = validate_request(
            {"prompt": "Design a secure serverless web application.", "preferences": {"region": "us-east-1"}}
        )
        self.assertEqual(preferences["region"], "us-east-1")
        self.assertIn("serverless", prompt)

    def test_short_prompt_rejected(self):
        with self.assertRaises(ValidationError):
            validate_request({"prompt": "too short"})

    def test_demo_blueprint_has_required_sections(self):
        result = demo_blueprint("Design a secure web application with audit logs.", {})
        for field in ("services", "data_flow", "security", "reliability", "observability", "cost_notes"):
            self.assertIn(field, result)


if __name__ == "__main__":
    unittest.main()
