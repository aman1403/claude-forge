"""Tests for deck generation renderer in backend/mcp_tools/deck_generator.py."""

from backend.mcp_tools.deck_generator import (
    _esc,
    _format_bullet,
    _format_cell,
    _slugify,
    _render_slide_html,
    _render_full_html,
)


class TestEsc:
    def test_escapes_ampersand(self):
        assert "&amp;" in _esc("a & b")

    def test_escapes_angle_brackets(self):
        assert "&lt;" in _esc("<script>")
        assert "&gt;" in _esc("</script>")

    def test_escapes_quotes(self):
        assert "&quot;" in _esc('say "hello"')

    def test_plain_text_unchanged(self):
        assert _esc("hello world") == "hello world"


class TestFormatBullet:
    def test_bold_converted_to_highlight_span(self):
        result = _format_bullet("Revenue: **$130.5B**")
        assert '<span class="highlight">$130.5B</span>' in result

    def test_html_escaped_in_bullet(self):
        result = _format_bullet("x < y")
        assert "&lt;" in result

    def test_no_bold_unchanged(self):
        result = _format_bullet("plain text")
        assert "highlight" not in result


class TestFormatCell:
    def test_positive_value_gets_green_span(self):
        result = _format_cell("+5.2%")
        assert '<span class="positive">' in result

    def test_negative_value_no_special_class(self):
        result = _format_cell("-3.1%")
        assert "positive" not in result

    def test_plain_text(self):
        assert _format_cell("hello") == "hello"


class TestSlugify:
    def test_lowercases_and_replaces_spaces(self):
        assert _slugify("Hello World") == "hello_world"

    def test_removes_special_chars(self):
        assert _slugify("Q1 2026: Review!") == "q1_2026_review"

    def test_truncates_to_60_chars(self):
        long_title = "a" * 100
        assert len(_slugify(long_title)) <= 60

    def test_strips_leading_trailing_underscores(self):
        assert _slugify("  hello  ") == "hello"


class TestRenderSlideHtml:
    def test_title_slide(self):
        slide = {"type": "title", "title": "My Deck", "subtitle": "NVDA", "meta": "2026"}
        html = _render_slide_html(slide, 0)
        assert "slide-title" in html
        assert "My Deck" in html
        assert "NVDA" in html
        assert "2026" in html

    def test_content_slide_with_bullets(self):
        slide = {"type": "content", "title": "Summary", "bullets": ["Point A", "Point B"]}
        html = _render_slide_html(slide, 1)
        assert "slide-content" in html
        assert "Point A" in html
        assert "Point B" in html

    def test_content_slide_with_body(self):
        slide = {"type": "content", "title": "Overview", "body": "Some paragraph text."}
        html = _render_slide_html(slide, 0)
        assert "body-text" in html
        assert "Some paragraph text." in html

    def test_table_slide(self):
        slide = {
            "type": "table",
            "title": "Financials",
            "headers": ["Metric", "Value"],
            "rows": [["Revenue", "$100B"], ["Profit", "$20B"]],
        }
        html = _render_slide_html(slide, 0)
        assert "<table>" in html
        assert "Revenue" in html
        assert "$100B" in html

    def test_chart_slide(self):
        slide = {
            "type": "chart",
            "title": "Revenue",
            "chart_type": "bar",
            "categories": ["FY24", "FY25"],
            "values": [60.9, 96.3],
        }
        html = _render_slide_html(slide, 0)
        assert "chart-container" in html
        assert "bar" in html

    def test_slide_number(self):
        slide = {"type": "content", "title": "Test", "body": "x"}
        html = _render_slide_html(slide, 4)
        assert "5" in html  # 0-indexed, so index 4 = slide 5

    def test_unknown_type_falls_back_to_content(self):
        slide = {"type": "unknown_type", "title": "Mystery"}
        html = _render_slide_html(slide, 0)
        assert "slide-content" in html


class TestRenderFullHtml:
    def test_produces_valid_html_document(self):
        slides = [
            {"type": "title", "title": "Test Deck"},
            {"type": "content", "title": "Slide 2", "body": "Hello"},
        ]
        html = _render_full_html("Test Deck", slides)
        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "</html>" in html
        assert "Test Deck" in html

    def test_includes_css(self):
        html = _render_full_html("T", [{"type": "title", "title": "T"}])
        assert "<style>" in html
        assert "DM Sans" in html

    def test_multiple_slides_rendered(self):
        slides = [
            {"type": "title", "title": "A"},
            {"type": "content", "title": "B", "body": "text"},
            {"type": "content", "title": "C", "body": "more"},
        ]
        html = _render_full_html("Deck", slides)
        assert html.count("class=\"slide ") == 3
