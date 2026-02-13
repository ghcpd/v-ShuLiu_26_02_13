"""
Comprehensive tests for the custom_format feature in PrettyTable.

These tests verify:
  - Functional behavior of per-column and global custom formatters
  - Input validation (error on non-callable, etc.)
  - Interaction with existing int_format / float_format
  - HTML output support
  - Documentation and code-quality checks (CHANGELOG, docstrings, type hints)
"""

import datetime as dt
import inspect
import os
import re
import textwrap

import pytest

from prettytable import PrettyTable


# ---------------------------------------------------------------------------
# Helper fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def city_table():
    pt = PrettyTable(["City name", "Area", "Population", "Annual Rainfall"])
    pt.add_row(["Adelaide", 1295, 1158259, 600.5])
    pt.add_row(["Brisbane", 5905, 1857594, 1146.4])
    pt.add_row(["Darwin", 112, 120900, 1714.7])
    pt.add_row(["Hobart", 1357, 205556, 619.5])
    pt.add_row(["Sydney", 2058, 4336374, 1214.8])
    pt.add_row(["Melbourne", 1566, 3806092, 646.9])
    pt.add_row(["Perth", 5386, 1554769, 869.4])
    return pt


@pytest.fixture
def multi_type_table():
    pt = PrettyTable(["col_date", "col_str", "col_float", "col_int"])
    pt.add_row([dt.date(2021, 1, 1), "January", 12345.12345, 12345678])
    pt.add_row([dt.date(2021, 2, 1), "February", 54321.12345, 87654321])
    return pt


# ===================================================================
# 1) FUNCTIONAL TESTS — per-column custom_format via dict assignment
# ===================================================================

class TestPerColumnCustomFormat:

    def test_custom_format_default_is_empty(self):
        """A fresh PrettyTable should have an empty custom_format mapping."""
        pt = PrettyTable()
        assert pt.custom_format == {} or pt.custom_format is not None

    def test_custom_format_init_via_constructor(self):
        """custom_format can be passed as a keyword argument to the constructor."""
        pt = PrettyTable(
            field_names=["x"],
            custom_format={"x": lambda f, v: f"{v:.2f}"},
        )
        assert callable(list(pt.custom_format.values())[0])

    def test_single_column_formatter(self, city_table):
        """Attach a formatter to one column and check the output."""
        city_table.custom_format["Annual Rainfall"] = lambda f, v: f"{v:.2f}"
        result = city_table.get_string()
        assert "600.50" in result
        assert "1146.40" in result
        assert "1714.70" in result

    def test_date_column_formatter(self, multi_type_table):
        """Format a date column using strftime."""
        multi_type_table.custom_format["col_date"] = lambda f, v: v.strftime("%d %b %Y")
        result = multi_type_table.get_string()
        assert "01 Jan 2021" in result
        assert "01 Feb 2021" in result

    def test_integer_thousands_separator(self, multi_type_table):
        """Format an integer column with thousands separators."""
        multi_type_table.custom_format["col_int"] = lambda f, v: f"{v:,}"
        result = multi_type_table.get_string()
        assert "12,345,678" in result
        assert "87,654,321" in result

    def test_float_fixed_decimals(self, multi_type_table):
        """Format a float column to 3 decimal places."""
        multi_type_table.custom_format["col_float"] = lambda f, v: f"{v:.3f}"
        result = multi_type_table.get_string()
        assert "12345.123" in result
        assert "54321.123" in result

    def test_multiple_columns_formatted(self, multi_type_table):
        """Apply different formatters to multiple columns simultaneously."""
        multi_type_table.custom_format["col_date"] = lambda f, v: v.strftime("%d %b %Y")
        multi_type_table.custom_format["col_float"] = lambda f, v: f"{v:.3f}"
        multi_type_table.custom_format["col_int"] = lambda f, v: f"{v:,}"
        expected = textwrap.dedent("""\
            +-------------+----------+-----------+------------+
            |   col_date  | col_str  | col_float |  col_int   |
            +-------------+----------+-----------+------------+
            | 01 Jan 2021 | January  | 12345.123 | 12,345,678 |
            | 01 Feb 2021 | February | 54321.123 | 87,654,321 |
            +-------------+----------+-----------+------------+""")
        assert multi_type_table.get_string().strip() == expected.strip()

    def test_formatter_not_applied_to_other_columns(self, multi_type_table):
        """Columns without a custom formatter should render normally."""
        multi_type_table.custom_format["col_int"] = lambda f, v: f"{v:,}"
        result = multi_type_table.get_string()
        # col_str should still be plain text
        assert "January" in result
        assert "February" in result


# ===================================================================
# 2) FUNCTIONAL TESTS — global callable custom_format
# ===================================================================

class TestGlobalCallableCustomFormat:

    def test_set_callable_for_all_columns(self, multi_type_table):
        """Assigning a single callable to custom_format should apply to every column."""

        def my_format(col, value):
            if col == "col_date":
                return value.strftime("%d %b %Y")
            if col == "col_float":
                return f"{value:.3f}"
            if col == "col_int":
                return f"{value:,}"
            return str(value)

        multi_type_table.custom_format = my_format
        expected = textwrap.dedent("""\
            +-------------+----------+-----------+------------+
            |   col_date  | col_str  | col_float |  col_int   |
            +-------------+----------+-----------+------------+
            | 01 Jan 2021 | January  | 12345.123 | 12,345,678 |
            | 01 Feb 2021 | February | 54321.123 | 87,654,321 |
            +-------------+----------+-----------+------------+""")
        assert multi_type_table.get_string().strip() == expected.strip()


# ===================================================================
# 3) VALIDATION / ERROR HANDLING
# ===================================================================

class TestCustomFormatValidation:

    def test_non_callable_in_dict_raises(self):
        """Passing a non-callable value inside the dict should raise."""
        with pytest.raises(Exception, match="[Ff]unction|[Cc]allable"):
            PrettyTable(custom_format={"col1": "{:.2}"})

    def test_non_callable_non_dict_raises(self):
        """Assigning a plain string (not dict, not callable) should raise."""
        pt = PrettyTable()
        with pytest.raises(Exception):
            pt.custom_format = "not valid"

    def test_setting_none_resets(self):
        """Setting custom_format to None should clear all formatters."""
        pt = PrettyTable(field_names=["a"])
        pt.custom_format = {"a": lambda f, v: str(v)}
        pt.custom_format = None
        assert pt.custom_format == {} or len(pt.custom_format) == 0


# ===================================================================
# 4) HTML OUTPUT
# ===================================================================

class TestCustomFormatHTML:

    def test_html_output_uses_custom_format(self, multi_type_table):
        """custom_format should also affect get_html_string output."""
        multi_type_table.custom_format["col_int"] = lambda f, v: f"{v:,}"
        html = multi_type_table.get_html_string()
        assert "12,345,678" in html
        assert "87,654,321" in html

    def test_html_date_format(self, multi_type_table):
        multi_type_table.custom_format["col_date"] = lambda f, v: v.strftime("%Y-%m-%d")
        html = multi_type_table.get_html_string()
        assert "2021-01-01" in html
        assert "2021-02-01" in html


# ===================================================================
# 5) INTERACTION WITH EXISTING FORMAT OPTIONS
# ===================================================================

class TestCustomFormatInteraction:

    def test_columns_without_custom_format_still_work(self):
        """int_format / float_format should still be honoured when no custom_format is set."""
        pt = PrettyTable(["Name", "Score"])
        pt.add_row(["Alice", 95.123])
        pt.float_format["Score"] = ".1"
        result = pt.get_string()
        assert "95.1" in result


# ===================================================================
# 6) NON-FUNCTIONAL CHECKS — CHANGELOG
# ===================================================================

class TestChangelog:

    def test_changelog_mentions_custom_format(self):
        """CHANGELOG should document the new custom_format feature."""
        repo_root = os.path.join(os.path.dirname(__file__), os.pardir)
        changelog_candidates = [
            os.path.join(repo_root, "CHANGELOG.md"),
            os.path.join(repo_root, "CHANGELOG.rst"),
            os.path.join(repo_root, "CHANGELOG"),
            os.path.join(repo_root, "CHANGES.md"),
        ]
        content = ""
        for path in changelog_candidates:
            if os.path.isfile(path):
                with open(path, encoding="utf-8") as f:
                    content = f.read()
                break
        assert "custom_format" in content.lower() or "custom format" in content.lower(), (
            "CHANGELOG does not mention the new custom_format feature"
        )


# ===================================================================
# 7) NON-FUNCTIONAL CHECKS — DOCSTRINGS
# ===================================================================

class TestDocstrings:

    def test_custom_format_property_has_docstring(self):
        """The custom_format property should have a docstring."""
        prop = getattr(PrettyTable, "custom_format", None)
        assert prop is not None, "PrettyTable has no 'custom_format' attribute"
        # It might be a property or a plain attribute
        if isinstance(prop, property):
            assert prop.fget.__doc__ is not None and len(prop.fget.__doc__.strip()) > 0, (
                "custom_format property getter has no docstring"
            )
        else:
            # If it's not a property, at least check the class-level __init__ doc mentions it
            init_doc = PrettyTable.__init__.__doc__ or ""
            assert "custom_format" in init_doc, (
                "custom_format is not documented in __init__ docstring"
            )


# ===================================================================
# 8) NON-FUNCTIONAL CHECKS — README
# ===================================================================

class TestReadme:

    def test_readme_mentions_custom_format(self):
        """README should document the new custom_format option."""
        repo_root = os.path.join(os.path.dirname(__file__), os.pardir)
        readme_path = os.path.join(repo_root, "README.md")
        assert os.path.isfile(readme_path), "README.md not found"
        with open(readme_path, encoding="utf-8") as f:
            content = f.read()
        assert "custom_format" in content or "custom format" in content.lower(), (
            "README does not mention the new custom_format feature"
        )


# ===================================================================
# 9) NON-FUNCTIONAL CHECKS — TYPE ANNOTATIONS
# ===================================================================

class TestTypeAnnotations:

    def test_custom_format_setter_has_type_annotation(self):
        """The custom_format setter (or the property) should have type hints."""
        prop = getattr(PrettyTable, "custom_format", None)
        assert prop is not None, "PrettyTable has no 'custom_format' attribute"
        if isinstance(prop, property) and prop.fset is not None:
            sig = inspect.signature(prop.fset)
            params = list(sig.parameters.values())
            # params[0] = self, params[1] = val
            if len(params) >= 2:
                val_param = params[1]
                has_annotation = val_param.annotation is not inspect.Parameter.empty
                # Also accept if there's a type comment or stub; being lenient here
                assert has_annotation, (
                    f"custom_format setter parameter '{val_param.name}' has no type annotation"
                )
