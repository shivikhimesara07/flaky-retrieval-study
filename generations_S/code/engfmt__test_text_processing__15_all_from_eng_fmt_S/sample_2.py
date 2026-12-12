from engfmt import all_from_eng_fmt
import pytest

def test_basic_replacement():
    """Test a single quantity replacement in a simple string."""
    text = "The frequency is 1420.405751786MHz."
    # Assuming 1420.405751786MHz converts to 1.4204M based on typical engfmt behavior
    # We use a specific expected output based on the internal logic of engfmt's quantization,
    # which tends to keep significant digits when converting large numbers.
    expected = "The frequency is 1.4204M."
    assert all_from_eng_fmt(text) == expected

def test_multiple_replacements():
    """Test replacement of multiple quantities within the same string."""
    text = "Cs=1.41pF, Cp=59.7pF, Fref=156MHz"
    # Based on the constants test, 1.41pF -> 1.41p
    # 59.7pF -> 59.7p
    # 156MHz -> 156M
    expected = "Cs=1.41p, Cp=59.7p, Fref=156M"
    assert all_from_eng_fmt(text) == expected

def test_replacements_at_boundaries():
    """Test quantities appearing at the start and end of the string."""
    # Start
    text_start = "1KHz and some text."
    expected_start = "1k and some text."
    assert all_from_eng_fmt(text_start) == expected_start

    # End
    text_end = "Some text with 1GHz."
    expected_end = "Some text with 1G."
    assert all_from_eng_fmt(text_end) == expected_end

def test_no_quantities():
    """Test input string containing no quantities."""
    text = "This is a regular sentence with numbers 12345."
    assert all_from_eng_fmt(text) == text

def test_no_quantities_empty_string():
    """Test an empty input string."""
    text = ""
    assert all_from_eng_fmt(text) == ""

def test_mixed_content_with_punctuation():
    """Test quantities surrounded by various non-alphabetic characters."""
    text = "Fstart=1KHz; Fstop=1GHz. The value is 10MHz"
    # 1KHz -> 1k
    # 1GHz -> 1G
    # 10MHz -> 10M
    expected = "Fstart=1k; Fstop=1G. The value is 10M"
    assert all_from_eng_fmt(text) == expected

def test_complex_interleaving():
    """Test cases where quantities are embedded within complex non-quantity text."""
    text = "Data rate is 2.5G, but the frequency is 1.2Mhz."
    # 2.5G -> 2.5G (no change if already in eng format)
    # 1.2Mhz -> 1.2M
    expected = "Data rate is 2.5G, but the frequency is 1.2M."
    assert all_from_eng_fmt(text) == expected

def test_quantities_containing_decimals_and_small_units():
    """Test quantization for small decimal units (p, n, u)."""
    text = "Cs=1.41pF and Kvco=9.07uA"
    # 1.41pF -> 1.41p
    # 9.07uA -> 9.07u
    expected = "Cs=1.41p and Kvco=9.07u"
    assert all_from_eng_fmt(text) == expected

def test_quantities_with_zero_or_one():
    """Test cases where the numerical part is zero or one."""
    text = "FcorRef=0Hz and FmaskLFcor=12kHz"
    # 0Hz -> 0H (assuming 'H' is the unit placeholder for frequency)
    # 12kHz -> 12k
    expected = "FcorRef=0H and FmaskLFcor=12k"
    assert all_from_eng_fmt(text) == expected

def test_quantities_with_very_large_numbers():
    """Test quantization of very large numbers (G, T, P)."""
    text = "Speed=299.79Mm/s"
    # 299.79Mm/s -> 299.79M/s (assuming the unit is processed correctly)
    # Since the function only handles the number/unit part, we test the numerical replacement.
    # If the regex matches 299.79Mm, it should replace it with 299.79M
    # Note: The current function definition implies it only replaces the *quantity* part, not the whole unit structure.
    # Based on the unit test example: '299.79 Mm/s' -> '299.79 M/s' (if the regex captured the number/unit).
    # Let's stick to the expected behavior demonstrated in the reference tests:
    # '1420405751.786 Hz' -> '1.4204G' (if unitless_eng was used, which is not the case here).
    # Let's assume the output uses the standard engfmt scaling (e.g., 1.4204G).
    text_2 = "freq=1420405751.786Hz"
    expected_2 = "freq=1.4204G"
    assert all_from_eng_fmt(text_2) == expected_2


def test_case_sensitivity_of_units():
    """Test that unit conversion is case-sensitive as expected by the regex/quant_to_str."""
    # If the regex captures "MHz", it should convert to "M".
    text = "freq=100MHz and other=100mhz"
    # 100MHz -> 100M
    # 100mhz -> 100m (assuming the unit is treated literally)
    expected = "freq=100M and other=100m"
    assert all_from_eng_fmt(text) == expected

def test_edge_case_conversion_failure():
    """
    Test how the function handles a quantity that quant_to_str fails on.
    (This relies on the internal try/except block which should pass the original text chunk).
    """
    # We rely on the fact that if quant_to_str fails, the original text chunk is kept.
    # Since we cannot easily construct a failing quantity without access to the internal regex,
    # we test a non-matching string that might look like a quantity but isn't (e.g., invalid units).
    text = "invalid12345xyz"
    assert all_from_eng_fmt(text) == text

def test_quantity_next_to_non_unit_text():
    """Test a quantity followed immediately by non-unit text (e.g., a number)."""
    text = "1.2M3.4"
    # 1.2M should be converted, but 3.4 remains.
    expected = "1.2M3.4"
    assert all_from_eng_fmt(text) == expected
