import unittest

from ovos_number_parser import extract_number, pronounce_number


class TestSpanishCienPronounce(unittest.TestCase):
    def test_exact_hundred_is_cien(self):
        # 100 is "cien"; "ciento" only precedes a remainder
        self.assertEqual(pronounce_number(100, "es"), "cien")
        self.assertEqual(pronounce_number(101, "es"), "ciento uno")
        self.assertEqual(pronounce_number(150, "es"), "ciento cincuenta")
        self.assertEqual(pronounce_number(1100, "es"), "mil cien")
        self.assertEqual(pronounce_number(100000, "es"), "cien mil")

    def test_roundtrip_up_to_100000(self):
        bad = []
        for n in list(range(0, 3000)) + list(range(3000, 100001, 331)):
            if extract_number(pronounce_number(n, "es"), lang="es") != n:
                bad.append(n)
        self.assertEqual(bad, [], f"round-trip failures: {bad[:10]}")


if __name__ == "__main__":
    unittest.main()
