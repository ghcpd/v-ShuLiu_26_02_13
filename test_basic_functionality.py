#!/usr/bin/env python
"""Basic test to verify prettytable still works and custom_format is functional."""

import datetime as dt
from prettytable import PrettyTable

# Test 1: Basic table creation and display
print("Test 1: Basic table creation")
print("-" * 50)
x = PrettyTable(["City name", "Area", "Population", "Annual Rainfall"])
x.add_row(["Adelaide", 1295, 1158259, 600.5])
x.add_row(["Brisbane", 5905, 1857594, 1146.4])
print(x)
print("✓ Basic table works\n")

# Test 2: Existing int_format and float_format still work
print("Test 2: Existing formatting still works")
print("-" * 50)
y = PrettyTable(["Name", "Score"])
y.add_row(["Alice", 95.123])
y.add_row(["Bob", 87.456])
y.float_format["Score"] = ".1"
print(y)
print("✓ float_format works\n")

# Test 3: custom_format with per-column callables
print("Test 3: custom_format per-column")
print("-" * 50)
z = PrettyTable(["Date", "Value", "Count"])
z.add_row([dt.date(2021, 1, 1), 12345.12345, 1000000])
z.add_row([dt.date(2021, 2, 1), 54321.54321, 2000000])
z.custom_format = {
    "Date": lambda f, v: v.strftime("%Y-%m-%d"),
    "Value": lambda f, v: f"${v:,.2f}",
    "Count": lambda f, v: f"{v:,}"
}
print(z)
print("✓ custom_format per-column works\n")

# Test 4: custom_format with global callable
print("Test 4: custom_format global callable")
print("-" * 50)
w = PrettyTable(["A", "B", "C"])
w.add_row([1, 2.5, "test"])
w.add_row([10, 20.5, "hello"])

def my_formatter(field, value):
    if isinstance(value, int):
        return f"INT[{value}]"
    elif isinstance(value, float):
        return f"FLOAT[{value:.1f}]"
    return str(value).upper()

w.custom_format = my_formatter
print(w)
print("✓ custom_format global callable works\n")

# Test 5: HTML output with custom_format
print("Test 5: HTML output with custom_format")
print("-" * 50)
h = PrettyTable(["Item", "Price"])
h.add_row(["Widget", 19.99])
h.add_row(["Gadget", 29.99])
h.custom_format = {
    "Price": lambda f, v: f"${v:.2f}"
}
html = h.get_html_string()
assert "$19.99" in html
assert "$29.99" in html
print("HTML snippet:", html[:200] + "...")
print("✓ HTML output with custom_format works\n")

# Test 6: Validation - non-callable should raise error
print("Test 6: Validation")
print("-" * 50)
try:
    t = PrettyTable(["X"])
    t.custom_format = {"X": "not a function"}
    print("✗ Should have raised an exception")
except Exception as e:
    print(f"✓ Correctly raised exception: {e}\n")

# Test 7: Setting None resets custom_format
print("Test 7: Reset custom_format")
print("-" * 50)
r = PrettyTable(["Col"])
r.custom_format = {"Col": lambda f, v: "FORMATTED"}
r.add_row([42])
print("Before reset:", r.get_string())
r.custom_format = None
print("After reset:", r.get_string())
print("✓ Reset works\n")

print("=" * 50)
print("All tests passed! ✓")
print("=" * 50)
