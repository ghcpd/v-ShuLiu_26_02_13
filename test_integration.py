#!/usr/bin/env python
"""Integration tests to verify custom_format works with existing functionality."""

from prettytable import PrettyTable
import datetime as dt


def test_existing_formats():
    """Test that existing int_format and float_format still work."""
    print('=== Testing existing int_format and float_format ===')
    pt = PrettyTable(['Name', 'Score', 'Value'])
    pt.add_row(['Alice', 95, 1234567.89])
    pt.int_format['Score'] = '3'
    pt.float_format['Value'] = '.2'
    print('With int_format and float_format:')
    print(pt)
    print()


def test_custom_format_priority():
    """Test that custom_format takes priority over int_format."""
    print('=== Testing custom_format priority over int_format ===')
    pt = PrettyTable(['Name', 'Score'])
    pt.add_row(['Bob', 87])
    pt.int_format['Score'] = '4'  
    pt.custom_format['Score'] = lambda f, v: 'Score: {}%'.format(v)
    print('With custom_format (should override int_format):')
    print(pt)
    assert 'Score: 87%' in pt.get_string()
    print()


def test_html_output():
    """Test that custom_format works with HTML output."""
    print('=== Testing HTML output with custom_format ===')
    pt = PrettyTable(['Date', 'Price'])
    pt.add_row([dt.date(2021, 1, 15), 129.99])
    pt.custom_format['Date'] = lambda f, v: v.strftime('%Y-%m-%d')
    pt.custom_format['Price'] = lambda f, v: '${:.2f}'.format(v)
    html = pt.get_html_string()
    print('HTML Output contains formatted values:', '2021-01-15' in html and '$129.99' in html)
    assert '2021-01-15' in html
    assert '$129.99' in html
    print()


def test_error_handling():
    """Test that invalid custom_format raises appropriate errors."""
    print('=== Testing error handling ===')
    try:
        pt = PrettyTable(['A'])
        pt.custom_format = {'A': 'not_callable'}
        print('ERROR: Should have raised exception!')
        assert False, "Should have raised exception"
    except Exception as e:
        print('Correctly raised exception: {}'.format(type(e).__name__))
        assert 'callable' in str(e).lower() or 'function' in str(e).lower()
    print()


def test_global_formatter():
    """Test global custom_format callable."""
    print('=== Testing global custom_format callable ===')
    def my_format(field, value):
        if field == 'Date':
            return value.strftime('%B %d, %Y')
        if field == 'Amount':
            return '{:,.2f}'.format(value)
        return str(value)
    
    pt = PrettyTable(['Date', 'Amount'])
    pt.add_row([dt.date(2021, 3, 21), 9876.54])
    pt.custom_format = my_format
    output = pt.get_string()
    print(pt)
    assert 'March 21, 2021' in output
    assert '9,876.54' in output
    print()


if __name__ == '__main__':
    test_existing_formats()
    test_custom_format_priority()
    test_html_output()
    test_error_handling()
    test_global_formatter()
    print('✓ All integration tests passed!')
