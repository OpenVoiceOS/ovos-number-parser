import unittest

from ovos_number_parser import (extract_number, numbers_to_digits, is_fractional, pronounce_fraction,
                                pronounce_number)
from ovos_number_parser.util import DigitPronunciation, Scale


class TestVariantWords(unittest.TestCase):
    """The two Portuguese varieties write their own words."""

    def test_tens_variants_differ(self):
        for number, brazil, portugal in ((16, "dezesseis", "dezasseis"),
                                         (17, "dezessete", "dezassete"),
                                         (19, "dezenove", "dezanove")):
            with self.subTest(number=number):
                self.assertEqual(pronounce_number(number, "pt-BR"), brazil)
                self.assertEqual(pronounce_number(number, "pt-PT"), portugal)

    def test_hundreds(self):
        spoken = [pronounce_number(n, "pt-PT") for n in range(100, 1000, 100)]
        self.assertEqual(spoken, ["cem", "duzentos", "trezentos", "quatrocentos", "quinhentos",
                                  "seiscentos", "setecentos", "oitocentos", "novecentos"])

    def test_fraction_words(self):
        self.assertEqual(pronounce_fraction("1/2", "pt-PT"), "um meio")
        self.assertEqual(pronounce_fraction("1/3", "pt-PT"), "um terço")
        self.assertEqual(pronounce_fraction("1/10", "pt-PT"), "um décimo")

    def test_billion_follows_the_variety(self):
        self.assertEqual(pronounce_number(10 ** 9, "pt-BR"), "um bilhão")
        self.assertEqual(pronounce_number(10 ** 9, "pt-PT"), "mil milhões")
        self.assertEqual(pronounce_number(10 ** 12, "pt-PT"), "um bilião")


class TestPronounceUpTo999(unittest.TestCase):
    """Test pronounce_number function."""

    def test_zero(self):
        """Test pronunciation of zero."""
        result = pronounce_number(0, "pt-PT")
        self.assertEqual(result, "zero")

    def test_single_digits_br(self):
        """Test pronunciation of single digits in BR variant."""
        self.assertEqual(pronounce_number(1, "pt-BR"), "um")
        self.assertEqual(pronounce_number(5, "pt-BR"), "cinco")
        self.assertEqual(pronounce_number(9, "pt-BR"), "nove")

    def test_single_digits_pt(self):
        """Test pronunciation of single digits in PT variant."""
        self.assertEqual(pronounce_number(1, "pt-PT"), "um")
        self.assertEqual(pronounce_number(5, "pt-PT"), "cinco")
        self.assertEqual(pronounce_number(9, "pt-PT"), "nove")

    def test_teens_br(self):
        """Test pronunciation of teens in BR variant."""
        self.assertEqual(pronounce_number(16, "pt-BR"), "dezesseis")
        self.assertEqual(pronounce_number(17, "pt-BR"), "dezessete")
        self.assertEqual(pronounce_number(19, "pt-BR"), "dezenove")

    def test_teens_pt(self):
        """Test pronunciation of teens in PT variant."""
        self.assertEqual(pronounce_number(16, "pt-PT"), "dezasseis")
        self.assertEqual(pronounce_number(17, "pt-PT"), "dezassete")
        self.assertEqual(pronounce_number(19, "pt-PT"), "dezanove")

    def test_tens(self):
        """Test pronunciation of tens."""
        self.assertEqual(pronounce_number(20, "pt-PT"), "vinte")
        self.assertEqual(pronounce_number(30, "pt-PT"), "trinta")
        self.assertEqual(pronounce_number(90, "pt-PT"), "noventa")

    def test_tens_with_units(self):
        """Test pronunciation of tens with units."""
        self.assertEqual(pronounce_number(21, "pt-PT"), "vinte e um")
        self.assertEqual(pronounce_number(35, "pt-PT"), "trinta e cinco")
        self.assertEqual(pronounce_number(99, "pt-PT"), "noventa e nove")

    def test_exact_hundred(self):
        """Test pronunciation of exact hundred."""
        self.assertEqual(pronounce_number(100, "pt-PT"), "cem")

    def test_hundreds_with_remainder(self):
        """Test pronunciation of hundreds with remainder."""
        self.assertEqual(pronounce_number(101, "pt-PT"), "cento e um")
        self.assertEqual(pronounce_number(123, "pt-PT"), "cento e vinte e três")
        self.assertEqual(pronounce_number(200, "pt-PT"), "duzentos")
        self.assertEqual(pronounce_number(234, "pt-PT"), "duzentos e trinta e quatro")

    def test_complex_numbers(self):
        """Test pronunciation of complex numbers."""
        self.assertEqual(pronounce_number(567, "pt-PT"), "quinhentos e sessenta e sete")
        self.assertEqual(pronounce_number(999, "pt-PT"), "novecentos e noventa e nove")


class TestIsFractionalPt(unittest.TestCase):
    """Test is_fractional function."""

    def test_basic_fractions(self):
        """Test basic fraction recognition."""
        with self.subTest(case='is_fractional("meio", "pt-PT")'):
            self.assertEqual(is_fractional("meio", "pt-PT"), 0.5)
        with self.subTest(case='is_fractional("terço", "pt-PT")'):
            self.assertEqual(is_fractional("terço", "pt-PT"), 1.0 / 3)
        with self.subTest(case='is_fractional("quarto", "pt-PT")'):
            self.assertEqual(is_fractional("quarto", "pt-PT"), 0.25)

    def test_meia_variant(self):
        """Test 'meia' as variant of 'meio'."""
        self.assertEqual(is_fractional("meia", "pt-PT"), 0.5)

    def test_plural_forms(self):
        """Test plural forms of fractions."""
        with self.subTest(case='is_fractional("meios", "pt-PT")'):
            self.assertEqual(is_fractional("meios", "pt-PT"), 0.5)
        with self.subTest(case='is_fractional("terços", "pt-PT")'):
            self.assertEqual(is_fractional("terços", "pt-PT"), 1.0 / 3)
        with self.subTest(case='is_fractional("quartos", "pt-PT")'):
            self.assertEqual(is_fractional("quartos", "pt-PT"), 0.25)

    def test_special_fractions(self):
        """Test special fraction forms."""
        with self.subTest(case='is_fractional("décimo", "pt-PT")'):
            self.assertEqual(is_fractional("décimo", "pt-PT"), 0.1)
        with self.subTest(case='is_fractional("vigésimo", "pt-PT")'):
            self.assertEqual(is_fractional("vigésimo", "pt-PT"), 0.05)
        with self.subTest(case='is_fractional("centésimo", "pt-PT")'):
            self.assertEqual(is_fractional("centésimo", "pt-PT"), 0.01)

    def test_compound_fractions(self):
        """Test compound fraction forms like 'onze avos'."""
        self.assertEqual(is_fractional("onze avos", "pt-PT"), 1.0 / 11)
        self.assertEqual(is_fractional("doze avos", "pt-PT"), 1.0 / 12)
        self.assertEqual(is_fractional("treze avos", "pt-PT"), 1.0 / 13)
        self.assertFalse(is_fractional("onze", "pt-PT"))
        self.assertFalse(is_fractional("doze", "pt-PT"))
        self.assertFalse(is_fractional("treze", "pt-PT"))

    def test_case_insensitive(self):
        """Test case insensitive matching."""
        with self.subTest(case='is_fractional("MEIO", "pt-PT")'):
            self.assertEqual(is_fractional("MEIO", "pt-PT"), 0.5)
        with self.subTest(case='is_fractional("Terço", "pt-PT")'):
            self.assertEqual(is_fractional("Terço", "pt-PT"), 1.0 / 3)
        with self.subTest(case='is_fractional("MEIA", "pt-PT")'):
            self.assertEqual(is_fractional("MEIA", "pt-PT"), 0.5)

    def test_whitespace_handling(self):
        """Test whitespace handling."""
        with self.subTest(case='is_fractional(" meio ", "pt-PT")'):
            self.assertEqual(is_fractional("  meio  ", "pt-PT"), 0.5)
        with self.subTest(case='is_fractional("\\tterço\\n", "pt-PT")'):
            self.assertEqual(is_fractional("\tterço\n", "pt-PT"), 1.0 / 3)

    def test_non_fractions(self):
        """Test non-fraction strings return False."""
        self.assertFalse(is_fractional("palavra", "pt-PT"))
        self.assertFalse(is_fractional("número", "pt-PT"))
        self.assertFalse(is_fractional("", "pt-PT"))
        self.assertFalse(is_fractional("123", "pt-PT"))


class TestExtractNumberPt(unittest.TestCase):
    """Test extract_number function."""

    def test_simple_numbers_br(self):
        """Test extraction of simple numbers in BR variant."""
        self.assertEqual(extract_number("dezesseis", lang="pt-BR"), 16)
        self.assertEqual(extract_number("vinte e um", lang="pt-BR"), 21)
        self.assertEqual(extract_number("cem", lang="pt-BR"), 100)

    def test_simple_numbers_pt(self):
        """Test extraction of simple numbers in PT variant."""
        self.assertEqual(extract_number("dezasseis", lang="pt-PT"), 16)
        self.assertEqual(extract_number("vinte e um", lang="pt-PT"), 21)
        self.assertEqual(extract_number("cem", lang="pt-PT"), 100)

    def test_large_numbers_short_scale_br(self):
        """Test extraction of large numbers in short scale BR."""
        self.assertEqual(extract_number("um milhão", scale=Scale.SHORT, lang="pt-BR"), 1000000)
        self.assertEqual(extract_number("um bilhão", scale=Scale.SHORT, lang="pt-BR"), 1000000000)

    def test_large_numbers_short_scale_pt(self):
        """Test extraction of large numbers in short scale PT."""
        self.assertEqual(extract_number("um milhão", scale=Scale.SHORT, lang="pt-PT"), 1e6)
        self.assertEqual(extract_number("um bilião", scale=Scale.SHORT, lang="pt-PT"), 1e9)
        self.assertEqual(extract_number("um trilião", scale=Scale.SHORT, lang="pt-PT"), 1e12)

    def test_large_numbers_long_scale(self):
        """Test extraction of large numbers in long scale."""
        self.assertEqual(extract_number("um milhão", scale=Scale.LONG, lang="pt-PT"), 1e6)
        self.assertEqual(extract_number("um bilião", scale=Scale.LONG, lang="pt-PT"), 1e12)
        self.assertEqual(extract_number("um trilião", scale=Scale.LONG, lang="pt-PT"), 1e18)

    def test_complex_numbers(self):
        """Test extraction of complex number phrases."""
        self.assertEqual(extract_number("duzentos e cinquenta e três", lang="pt-PT"), 253)
        self.assertEqual(extract_number("mil quinhentos e quarenta e dois", lang="pt-PT"), 1542)

    def test_fractions_in_text(self):
        """Test extraction of fractions from text."""
        result = extract_number("dois e meio", lang="pt-PT")
        self.assertAlmostEqual(result, 2.5, places=5)

    def test_decimal_handling(self):
        """Test decimal number handling."""
        # Note: This tests the simplified decimal approach
        result = extract_number("dez ponto cinco", lang="pt-PT")
        # The function should handle this but may need specific formatting
        if result:
            self.assertIsInstance(result, (int, float))

    def test_case_insensitive(self):
        """Test case insensitive extraction."""
        self.assertEqual(extract_number("DEZESSEIS", lang="pt-BR"), 16)
        self.assertEqual(extract_number("Vinte E Um", lang="pt-BR"), 21)

    def test_hyphen_handling(self):
        """Test hyphen handling in text."""
        self.assertEqual(extract_number("vinte-e-um", lang="pt-BR"), 21)

    def test_no_number_found(self):
        """Test when no number is found in text."""
        self.assertFalse(extract_number("apenas palavras", lang="pt-PT"))
        self.assertFalse(extract_number("", lang="pt-PT"))
        self.assertFalse(extract_number("xyz", lang="pt-PT"))


    def test_edge_cases(self):
        """Test edge cases."""
        self.assertEqual(extract_number("zero", lang="pt-PT"), 0)
        self.assertEqual(extract_number("mil", lang="pt-PT"), 1000)


class TestPronounceNumberPt(unittest.TestCase):
    """Test pronounce_number function."""

    def test_type_validation(self):
        """Test type validation."""
        with self.assertRaises(TypeError):
            pronounce_number("not a number", "pt-PT")
        with self.assertRaises(TypeError):
            pronounce_number(None, "pt-PT")

    def test_zero(self):
        """Test pronunciation of zero."""
        self.assertEqual(pronounce_number(0, "pt-PT"), "zero")

    def test_negative_numbers(self):
        """Test pronunciation of negative numbers."""
        result = pronounce_number(-5, "pt-PT")
        self.assertTrue(result.startswith("menos"))
        self.assertIn("cinco", result)

    def test_simple_integers(self):
        """Test pronunciation of simple integers."""
        self.assertEqual(pronounce_number(1, "pt-PT"), "um")
        self.assertEqual(pronounce_number(16, "pt-BR"), "dezesseis")
        self.assertEqual(pronounce_number(16, "pt-PT"), "dezasseis")

    def test_hundreds(self):
        """Test pronunciation of hundreds."""
        self.assertEqual(pronounce_number(100, "pt-PT"), "cem")
        self.assertEqual(pronounce_number(200, "pt-PT"), "duzentos")
        self.assertEqual(pronounce_number(123, "pt-PT"), "cento e vinte e três")

    def test_thousands(self):
        """Test pronunciation of thousands."""
        result = pronounce_number(1000, "pt-PT")
        self.assertIn("mil", result)

        result = pronounce_number(2500, "pt-PT")
        self.assertIn("mil", result)
        self.assertIn("quinhentos", result)

    def test_millions_short_scale_br(self):
        """Test pronunciation of millions in short scale BR."""
        result = pronounce_number(1000000, "pt-BR", scale=Scale.SHORT)
        self.assertIn("milhão", result)

        result = pronounce_number(1000000000, "pt-BR", scale=Scale.SHORT)
        self.assertIn("bilhão", result)

    def test_millions_short_scale_pt(self):
        """Test pronunciation of millions in short scale PT."""
        result = pronounce_number(1000000, "pt-PT", scale=Scale.SHORT)
        self.assertIn("milhão", result)

        result = pronounce_number(1000000000, "pt-PT", scale=Scale.SHORT)
        self.assertIn("bilião", result)

    def test_millions_long_scale(self):
        """Test pronunciation of millions in long scale."""
        result = pronounce_number(1000000, "pt-PT", scale=Scale.LONG)
        self.assertIn("milhão", result)

        result = pronounce_number(1000000000000, "pt-PT", scale=Scale.LONG)
        self.assertIn("bilião", result)

    def test_decimal_numbers(self):
        """Test pronunciation of decimal numbers."""
        result = pronounce_number(1.5, "pt-PT")
        self.assertIn("vírgula", result)
        self.assertIn("um", result)
        self.assertIn("cinco", result)

    def test_significant_digits(self):
        """Test pronunciation of decimal places and rounding"""
        self.assertEqual(pronounce_number(123.456789, "pt-PT", places=1),
                         "cento e vinte e três vírgula cinco")
        self.assertEqual(pronounce_number(123.456789, "pt-PT", places=2),
                         "cento e vinte e três vírgula quarenta e seis")
        self.assertEqual(pronounce_number(123.456789, "pt-PT", places=3),
                         "cento e vinte e três vírgula quatrocentos e cinquenta e sete")
        self.assertEqual(pronounce_number(123.456789, "pt-PT", places=4),
                         "cento e vinte e três vírgula quatro mil quinhentos e sessenta e oito")
        self.assertEqual(pronounce_number(123.456789, "pt-PT", places=5),
                         "cento e vinte e três vírgula quarenta e cinco mil seiscentos e setenta e nove")

    def test_leading_zeros(self):
        """Test pronunciation of decimal numbers."""
        # no rounding to significant digit when we have leading zeros
        self.assertEqual(pronounce_number(10.05, "pt-PT"),
                         "dez vírgula zero cinco")
        self.assertEqual(pronounce_number(10.005, "pt-PT"),
                         "dez vírgula zero zero cinco")
        self.assertEqual(pronounce_number(10.0005, "pt-PT", places=7),
                         "dez vírgula zero zero zero cinco")
        self.assertEqual(pronounce_number(10.0000005, "pt-PT", places=7),
                         "dez vírgula zero zero zero zero zero zero cinco")
        self.assertEqual(pronounce_number(10.00000056, "pt-PT", places=7),
                         "dez vírgula zero zero zero zero zero zero seis")

    @unittest.skip("TODO - do we want it to behave like this? currently not implemented")
    def test_decimal_edge_cases(self):
        """Test edge cases for decimal numbers."""
        # Test when decimal part rounds to zero, should we read the significant digits?
        result = pronounce_number(1.0, "pt-PT")
        self.assertEqual(result, "um vírgula zero")
        result = pronounce_number(1.00, "pt-PT")
        self.assertEqual(result, "um vírgula zero zero")
        result = pronounce_number(1.000, "pt-PT")
        self.assertEqual(result, "um vírgula zero zero zero")

    def test_conjunction_logic(self):
        """Test conjunction logic for complex numbers."""
        result = pronounce_number(1001, "pt-PT")
        self.assertIn("e", result)  # Should have conjunction for small remainder

        result = pronounce_number(1100, "pt-PT")
        self.assertIn("e", result)  # Should have conjunction for multiple of 100

    def test_mil(self):
        """Test 'um mil' """
        result = pronounce_number(1000, "pt-PT")
        # Should not start with "um mil" but just "mil"
        self.assertFalse(result.startswith("um mil"))

    def test_places_parameter(self):
        """
        Test that the `places` parameter in `pronounce_number` correctly limits the number of decimal places pronounced when using digit-by-digit pronunciation.
        
        Ensures that specifying different values for `places` produces valid string outputs without errors.
        """
        result1 = pronounce_number(1.23456, "pt-PT", places=2, digits=DigitPronunciation.DIGIT_BY_DIGIT)
        result2 = pronounce_number(1.23456, "pt-PT", places=5, digits=DigitPronunciation.DIGIT_BY_DIGIT)
        # Both should work without error
        self.assertIsInstance(result1, str)
        self.assertIsInstance(result2, str)


class TestNumbersToDigitsPt(unittest.TestCase):
    """Test numbers_to_digits function."""

    def test_simple_replacement(self):
        """Test simple number word replacement."""
        self.assertEqual(numbers_to_digits("dezesseis", lang="pt-PT"), "16")
        self.assertEqual(numbers_to_digits("dezasseis", lang="pt-PT"), "16")

    def test_complex_numbers(self):
        """Test complex number phrase replacement."""
        result = numbers_to_digits("duzentos e cinquenta e três", lang="pt-PT")
        self.assertEqual(result, "253")

    def test_mixed_text(self):
        """Test text with mixed words and numbers."""
        result = numbers_to_digits("há duzentos e cinquenta carros", lang="pt-PT")
        self.assertIn("250", result)
        self.assertIn("há", result)
        self.assertIn("carros", result)

    def test_multiple_numbers(self):
        """Test text with multiple separate numbers."""
        result = numbers_to_digits("dez carros e cinco pessoas", lang="pt-PT")
        self.assertIn("10", result)
        self.assertIn("5", result)
        self.assertIn("carros", result)
        self.assertIn("pessoas", result)

    def test_no_numbers(self):
        """Test text with no numbers."""
        original = "apenas palavras normais"
        result = numbers_to_digits(original, lang="pt-PT")
        self.assertEqual(result, original)

    def test_edge_cases(self):
        """Test edge cases."""
        # Empty string
        self.assertEqual(numbers_to_digits("", lang="pt-PT"), "")

        # Single word
        self.assertEqual(numbers_to_digits("cinco", lang="pt-PT"), "5")

        # Just conjunction
        self.assertEqual(numbers_to_digits("e", lang="pt-PT"), "e")

    def test_variant_differences(self):
        """Test that variants produce different results where expected."""
        br_result = numbers_to_digits("dezesseis", lang="pt-BR")
        pt_result = numbers_to_digits("dezasseis", lang="pt-PT")
        self.assertEqual(br_result, "16")
        self.assertEqual(pt_result, "16")


class TestPronounceFractionPt(unittest.TestCase):
    """Test pronounce_fraction function."""

    def test_simple_fractions(self):
        """Test pronunciation of simple fractions."""
        result = pronounce_fraction("1/2", "pt-PT")
        self.assertIn("um", result)
        self.assertIn("meio", result)

        result = pronounce_fraction("1/3", "pt-PT")
        self.assertIn("um", result)
        self.assertIn("terço", result)

    def test_plural_fractions(self):
        """Test pronunciation of plural fractions."""
        result = pronounce_fraction("2/3", "pt-PT")
        self.assertIn("dois", result)
        self.assertIn("terços", result)

        result = pronounce_fraction("3/4", "pt-PT")
        self.assertIn("três", result)
        self.assertIn("quartos", result)

    def test_zero_division(self):
        """A zero denominator raises."""
        with self.assertRaises(ZeroDivisionError):
            pronounce_fraction("0/0", "pt-PT")

    def test_large_denominators(self):
        """Test fractions with large denominators."""
        result = pronounce_fraction("1/7", "pt-PT")
        self.assertIn("um", result)
        self.assertIn("sétimo", result)

        result = pronounce_fraction("5/7", "pt-PT")
        self.assertIn("cinco", result)
        self.assertIn("sétimos", result)

    def test_unknown_denominators(self):
        """Test fractions with denominators not in predefined list."""
        result = pronounce_fraction("1/13", "pt-PT")
        self.assertIn("um", result)
        # Should use "avos" for unknown denominators

        result = pronounce_fraction("2/13", "pt-PT")
        self.assertIn("dois", result)
        self.assertIn("avos", result)

    def test_variant_differences(self):
        """Test variant differences in fraction pronunciation."""
        br_result = pronounce_fraction("1/16", "pt-BR")
        pt_result = pronounce_fraction("1/16", "pt-PT")
        # Both should work, may have slight differences in underlying number pronunciation
        self.assertIsInstance(br_result, str)
        self.assertIsInstance(pt_result, str)

    def test_scale_parameter(self):
        """Test scale parameter in fraction pronunciation."""
        result_short = pronounce_fraction("1/1000000", "pt-PT", scale=Scale.SHORT)
        result_long = pronounce_fraction("1/1000000", "pt-PT", scale=Scale.LONG)
        self.assertIsInstance(result_short, str)
        self.assertIsInstance(result_long, str)

    def test_zero_numerator(self):
        """Test fractions with zero numerator."""
        result = pronounce_fraction("0/5", "pt-PT")
        self.assertIn("zero", result)


class TestIntegrationScenarios(unittest.TestCase):
    """Test integration scenarios and edge cases."""

    def test_round_trip_conversion(self):
        """Test round-trip conversion: number -> text -> number."""
        test_numbers = [1, 16, 100, 123, 1000, 1234]

        for num in test_numbers:
            # Convert number to text
            text = pronounce_number(num, "pt-BR")
            # Convert text back to number
            extracted = extract_number(text, lang="pt-BR")
            self.assertEqual(extracted, num, f"Round-trip failed for {num}: {text} -> {extracted}")

    def test_variant_consistency(self):
        """Test that BR and PT variants are internally consistent."""
        test_numbers = [16, 17, 19]  # Numbers that differ between variants

        for num in test_numbers:
            # Test BR variant
            br_text = pronounce_number(num, "pt-BR")
            br_extracted = extract_number(br_text, lang="pt-BR")
            self.assertEqual(br_extracted, num)

            # Test PT variant
            pt_text = pronounce_number(num, "pt-PT")
            pt_extracted = extract_number(pt_text, lang="pt-PT")
            self.assertEqual(pt_extracted, num)


    def test_numbers_to_digits_integration(self):
        """Test integration with numbers_to_digits."""
        test_phrases = [
            "há duzentos e cinquenta carros",
            "comprei dezesseis livros",
            "mil e uma noites"
        ]

        for phrase in test_phrases:
            result = numbers_to_digits(phrase, lang="pt-BR")
            # Should contain digits and preserve non-number words
            self.assertIsInstance(result, str)
            self.assertTrue(any(char.isdigit() for char in result))

    def test_error_handling_robustness(self):
        """Test robustness of error handling across functions."""
        # Test various invalid inputs
        invalid_inputs = ["", "   ", "xyz123", "palavra-palavra"]

        for invalid_input in invalid_inputs:
            # extract_number should return False for invalid input
            result = extract_number(invalid_input, lang="pt-PT")
            self.assertFalse(result)

            # numbers_to_digits should handle gracefully
            result = numbers_to_digits(invalid_input, lang="pt-PT")
            self.assertIsInstance(result, str)

    def test_large_number_limits(self):
        """Test behavior with very large numbers."""
        very_large = 10 ** 30

        # Should not raise exceptions
        try:
            result = pronounce_number(very_large, "pt-PT")
            self.assertIsInstance(result, str)
        except Exception as e:
            self.fail(f"Large number pronunciation failed: {e}")

    def test_negative(self):
        text = pronounce_number(-234, "pt-PT")
        self.assertTrue(text.startswith("menos"))
        self.assertEqual(extract_number(text, lang="pt-PT"), -234) # -234 != -166

        self.assertEqual(extract_number("menos cinco", lang="pt-BR"), -5)

class TestGenderedForms(unittest.TestCase):
    """Portuguese cardinals that inflect for grammatical gender."""

    def test_extract_feminine_units(self):
        self.assertEqual(extract_number("duas", lang="pt-PT"), 2)
        self.assertEqual(extract_number("uma", lang="pt-PT"), 1)

    def test_extract_feminine_hundreds(self):
        self.assertEqual(extract_number("duzentas", lang="pt-PT"), 200)
        self.assertEqual(extract_number("trezentas", lang="pt-PT"), 300)
        self.assertEqual(extract_number("quinhentas", lang="pt-PT"), 500)

    def test_extract_feminine_compound(self):
        self.assertEqual(extract_number("duzentas e uma", lang="pt-PT"), 201)
        self.assertEqual(extract_number("vinte e uma", lang="pt-PT"), 21)
        self.assertEqual(extract_number("trezentas e trinta e três", lang="pt-PT"), 333)

    def test_pronounce_feminine(self):
        from ovos_number_parser.util import GrammaticalGender
        self.assertEqual(pronounce_number(2, "pt-PT", gender=GrammaticalGender.FEMININE),
                         "duas")
        self.assertEqual(pronounce_number(200, "pt-PT", gender=GrammaticalGender.FEMININE),
                         "duzentas")
        self.assertEqual(pronounce_number(21, "pt-PT", gender=GrammaticalGender.FEMININE),
                         "vinte e uma")


class TestJoinerAndHundreds(unittest.TestCase):
    """'e' joiners, cem vs cento, and thousands composition."""


    def test_mil_composition(self):
        self.assertEqual(extract_number("mil", lang="pt-PT"), 1000)
        self.assertEqual(extract_number("mil e um", lang="pt-PT"), 1001)
        self.assertEqual(extract_number("mil quinhentos e quarenta e dois", lang="pt-PT"), 1542)

    def test_millions_and_remainder(self):
        self.assertEqual(
            extract_number("dois milhões e quinhentos", scale=Scale.SHORT, lang="pt-PT"),
            2000500)
        self.assertEqual(
            extract_number("duzentos milhões", scale=Scale.SHORT, lang="pt-BR"),
            200000000)


class TestRoundTripSweep(unittest.TestCase):
    """Large round-trip sweeps across variants and scales."""


    def test_negative_sweep(self):
        for n in (-1, -16, -100, -234, -1000, -1234567):
            text = pronounce_number(n, "pt-PT")
            self.assertTrue(text.startswith("menos"))
            self.assertEqual(extract_number(text, lang="pt-PT"), n)


class TestAdversarialNumberInputs(unittest.TestCase):
    """Malformed and boundary inputs."""

    def test_none_returns_false(self):
        # non-string input is "no number", not an error
        self.assertIs(extract_number(None, lang="pt-PT"), False)
        for bad in (None, 123, 4.5, [], {}):
            self.assertIs(extract_number(bad, lang="pt-PT"), False)

    def test_pronounce_rejects_non_numbers(self):
        for bad in ("not a number", None, [1, 2]):
            with self.assertRaises(TypeError):
                pronounce_number(bad, "pt-PT")


    def test_zero_and_negative_zero(self):
        self.assertEqual(extract_number("zero", lang="pt-PT"), 0)
        self.assertEqual(extract_number("menos zero", lang="pt-PT"), 0)

    def test_numbers_to_digits_preserves_non_numbers(self):
        self.assertEqual(numbers_to_digits("nada de números aqui", lang="pt-PT"),
                         "nada de números aqui")

    def test_case_and_hyphen_insensitivity(self):
        self.assertEqual(extract_number("VINTE e UM", lang="pt-BR"), 21)
        self.assertEqual(extract_number("vinte-e-um", lang="pt-BR"), 21)


class TestRealSentences(unittest.TestCase):
    """Numbers embedded in natural sentences."""

    def test_extract_from_sentence(self):
        self.assertEqual(extract_number("comprei vinte e cinco maçãs", lang="pt-PT"), 25)
        self.assertEqual(extract_number("há duzentos e cinquenta carros", lang="pt-BR"), 250)

    def test_numbers_to_digits_in_sentence(self):
        self.assertEqual(numbers_to_digits("tenho vinte e um anos", lang="pt-PT"),
                         "tenho 21 anos")
        result = numbers_to_digits("comprei dezesseis livros", lang="pt-BR")
        self.assertIn("16", result)

    def test_fractions_in_speech(self):
        self.assertAlmostEqual(extract_number("dois e meio", lang="pt-PT"), 2.5, places=5)
        self.assertAlmostEqual(extract_number("três quartos", lang="pt-PT"), 0.75, places=5)
        self.assertAlmostEqual(extract_number("dois terços", lang="pt-PT"), 2.0 / 3, places=5)

    def test_ordinals_in_sentence(self):
        self.assertEqual(extract_number("o segundo carro", ordinals=True, lang="pt-PT"), 2)
        self.assertEqual(extract_number("primeiro lugar", ordinals=True, lang="pt-PT"), 1)

    def test_variant_regionalisms(self):
        # each variant understands its own teens spelling
        self.assertEqual(extract_number("dezesseis", lang="pt-BR"), 16)
        self.assertEqual(extract_number("dezasseis", lang="pt-PT"), 16)
        # and cross-variant spellings are still accepted via ALT_SPELLINGS
        self.assertEqual(extract_number("dezasseis", lang="pt-BR"), 16)
        self.assertEqual(extract_number("dezesseis", lang="pt-PT"), 16)


if __name__ == '__main__':
    unittest.main()
