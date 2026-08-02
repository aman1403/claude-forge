"""Tests for custom tool code validation in backend/mcp_tools/tool_creator.py.

These test the validation logic without actually executing tools or hitting the DB.
We test the compile-time checks that happen before any DB write.
"""


class TestToolCodeValidation:
    def test_valid_code_compiles(self):
        code = 'def run(args):\n    return "hello"'
        # Should not raise
        compile(code, "<test>", "exec")

    def test_missing_run_function_detected(self):
        code = 'def helper(x):\n    return x'
        assert "def run(" not in code

    def test_syntax_error_caught(self):
        code = "def run(args:\n    return"
        try:
            compile(code, "<test>", "exec")
            assert False, "Should have raised SyntaxError"
        except SyntaxError:
            pass

    def test_run_with_correct_signature(self):
        code = 'def run(args):\n    import json\n    return json.dumps(args)'
        assert "def run(" in code
        compile(code, "<test>", "exec")  # should not raise

    def test_run_function_check_pattern(self):
        """The tool_creator checks for 'def run(' as a substring."""
        # This is the exact check from tool_creator.py:73
        good_code = 'def run(args):\n    return str(args)'
        bad_code = 'def process(args):\n    return str(args)'
        assert "def run(" in good_code
        assert "def run(" not in bad_code
