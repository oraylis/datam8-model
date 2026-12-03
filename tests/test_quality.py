import json
import unittest
from pathlib import Path

from jsonschema import Draft7Validator


class QualitySchemaTests(unittest.TestCase):
    def setUp(self):
        schema = json.loads((Path(__file__).parents[1] / "schema/quality.json").read_text())
        self.validator = Draft7Validator(schema)
        self.check = {"id": "required", "execution": "enforcement", "definition": {
            "type": "sql", "expression": "Id IS NOT NULL", "dialect": "spark",
        }}
        self.input = {"type": "sql", "query": "SELECT 1", "onEmpty": "no_data"}

    def test_allowed_definitions_and_field_combinations(self):
        for rule in [
            self.check,
            {**self.check, "severity": "info", "enabled": False, "onViolation": "fail"},
            {**self.check, "execution": "monitoring", "input": self.input},
            *[
                {**self.check, "definition": {"type": "native", "format": format_, "value": value}}
                for format_, value in (
                    ("json", {"opaque": [{"nested": [None, False, 2.5]}]}),
                    ("json", {}),
                    ("yaml", "x: foo\n"),
                    ("text", "  x  "),
                )
            ],
        ]:
            with self.subTest(rule=rule):
                self.validator.validate({"checks": [rule], "maxFailureRatePct": 0})

    def test_invalid_shapes_are_rejected(self):
        for patch in [
            {"id": "has space"}, {"execution": "unknown"}, {"enabled": "true"}, {"severity": None},
            {"definition": None}, {"definition": {"type": "sql", "expression": "  "}},
            {"definition": {"type": "sql", "expression": "TRUE", "value": {}}},
            {"definition": {"type": "native", "format": "json", "value": "[]"}},
            {"definition": {"type": "native", "format": "json", "value": []}},
            {"definition": {"type": "native", "format": "json", "value": [{"opaque": {}}]}},
            {"definition": {"type": "native", "format": "yaml", "value": []}},
            {"definition": {"type": "native", "format": "text", "value": None}},
            {"input": self.input}, {"execution": "monitoring", "onViolation": "keep"},
            {"onViolation": "skip"}, {"expression": "TRUE"},
        ]:
            with self.subTest(patch=patch):
                self.assertFalse(self.validator.is_valid({"checks": [{**self.check, **patch}]}))
        for value in [-1, 101, True, "5", None]:
            self.assertFalse(self.validator.is_valid({"checks": [], "maxFailureRatePct": value}))
        self.assertFalse(self.validator.is_valid({"checks": [], "references": {}}))
