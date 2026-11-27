import unittest

from mini_safe_template import render, TemplateError, SafeTemplate


class TestRender(unittest.TestCase):
    def test_basic_substitution(self):
        self.assertEqual(render("Hello, {{name}}!", {"name": "World"}), "Hello, World!")

    def test_multiple_placeholders(self):
        self.assertEqual(
            render("{{a}} + {{b}} = {{c}}", {"a": 1, "b": 2, "c": 3}),
            "1 + 2 = 3",
        )

    def test_whitespace_inside_braces(self):
        self.assertEqual(render("{{  name  }}", {"name": "ok"}), "ok")

    def test_missing_key_raises(self):
        with self.assertRaises(TemplateError) as cm:
            render("{{missing}}", {})
        self.assertIn("missing", str(cm.exception))

    def test_non_string_value_is_converted(self):
        self.assertEqual(render("{{n}}", {"n": 42}), "42")

    def test_none_value_becomes_string_none(self):
        self.assertEqual(render("{{n}}", {"n": None}), "None")

    def test_expression_is_left_alone(self):
        # ``{{ 1 + 1 }}`` is not a valid identifier, so it is not a placeholder.
        self.assertEqual(render("{{ 1 + 1 }}", {}), "{{ 1 + 1 }}")

    def test_dotted_name_is_left_alone(self):
        self.assertEqual(render("{{ user.name }}", {"user.name": "x"}), "{{ user.name }}")

    def test_empty_template(self):
        self.assertEqual(render("", {}), "")

    def test_template_without_placeholders(self):
        self.assertEqual(render("plain text", {}), "plain text")

    def test_unclosed_braces_are_literal(self):
        self.assertEqual(render("{{name", {"name": "x"}), "{{name")

    def test_extra_keys_ignored(self):
        self.assertEqual(render("{{a}}", {"a": 1, "b": 2}), "1")

    def test_data_must_be_mapping(self):
        with self.assertRaises(TypeError):
            render("{{a}}", [("a", 1)])

    def test_template_must_be_str(self):
        with self.assertRaises(TypeError):
            SafeTemplate(123)  # type: ignore[arg-type]

    def test_safe_template_reuse(self):
        tpl = SafeTemplate("{{x}} and {{y}}")
        self.assertEqual(tpl.render({"x": 1, "y": 2}), "1 and 2")
        self.assertEqual(tpl.render({"x": "a", "y": "b"}), "a and b")

    def test_repr(self):
        tpl = SafeTemplate("{{x}}")
        self.assertEqual(repr(tpl), "SafeTemplate('{{x}}')")


if __name__ == "__main__":
    unittest.main()
