import math
import re
from dataclasses import dataclass


def quote(name, street, city, postcode, country, weight_kg, length_cm, width_cm, height_cm,
          express=False, insured=False):
    if country == "NL" and not re.fullmatch(r"\d{4}[A-Z]{2}", postcode):
        raise ValueError("bad postcode")
    if not postcode:
        raise ValueError("bad postcode")
    if min(weight_kg, length_cm, width_cm, height_cm) <= 0:
        raise ValueError("bad parcel")
    billable = math.ceil(max(weight_kg, length_cm * width_cm * height_cm / 5000))
    cents = 500 + 100 * billable
    if country != "NL":
        cents += 1000
    if express:
        cents *= 2
    if insured:
        cents += 250
    return cents


# TODO: Address, Parcel, ShippingOptions; quote(parcel, to, options) (see lesson.md)
