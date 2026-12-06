from importlib.util import find_spec

from ovos_number_parser import pronounce_fraction


def test_italian_has_no_writer_module():
    assert find_spec("ovos_number_parser.numbers_it") is None


def test_italian_fractions_come_from_numtag():
    assert pronounce_fraction("3/4", "it") == "tre quarti"
    assert pronounce_fraction("1/2", "it") == "un mezzo"


def test_a_fraction_string_is_read_the_way_int_reads_its_parts():
    for text in (" 1/2", "1/2 ", "+1/2", "١/٢"):
        assert pronounce_fraction(text, "it") == "un mezzo", text
