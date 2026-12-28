"""Croatian helper for ``nice_number``."""
from ovos_number_parser.util import convert_to_mixed_fraction

_FRACTION_STRING_HR = {
    2: 'polovina',
    3: 'trećina',
    4: 'četvrtina',
    5: 'petina',
    6: 'šestina',
    7: 'sedmina',
    8: 'osmina',
    9: 'devetina',
    10: 'desetina',
    11: 'jedanaestina',
    12: 'dvanaestina',
    13: 'trinaestina',
    14: 'četrnaestina',
    15: 'petnaestina',
    16: 'šesnaestina',
    17: 'sedamnaestina',
    18: 'osamnaestina',
    19: 'devetnaestina',
    20: 'dvadesetina',
    1e2: 'stotinka',
    1e3: 'tisućinka'
}


def plural_hr(num: int, one: str, few: str, many: str):
    """Pick the Croatian noun form that follows the number ``num``."""
    num %= 100
    if num // 10 == 1:
        return many
    if num % 10 == 1:
        return one
    if 2 <= num % 10 <= 4:
        return few
    return many


def nice_number_hr(number, speech=True, denominators=range(1, 21)):
    """Croatian helper for nice_number"""
    result = convert_to_mixed_fraction(number, denominators)
    if not result:
        # Give up, just represent as a 3 decimal number
        return str(round(number, 3))

    whole, num, den = result

    if not speech:
        if num == 0:
            return str(whole)
        else:
            return '{} {}/{}'.format(whole, num, den)

    if num == 0:
        return str(whole)
    den_str = plural_hr(num, _FRACTION_STRING_HR[den],
                        _FRACTION_STRING_HR[den][:-1] + 'e',
                        _FRACTION_STRING_HR[den])
    if whole == 0:
        if num == 1:
            return_string = '{}'.format(den_str)
        else:
            return_string = '{} {}'.format(num, den_str)
    elif num == 1 and den == 2:
        return_string = '{} i pol'.format(whole)
    else:
        return_string = '{} i {} {}'.format(whole, num, den_str)

    return return_string
