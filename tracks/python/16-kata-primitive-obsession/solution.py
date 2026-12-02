import math
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Address:
    name: str
    street: str
    city: str
    postcode: str
    country: str

    def __post_init__(self) -> None:
        if not self.postcode:
            raise ValueError("postcode is required")
        if self.country == "NL" and not re.fullmatch(r"\d{4}[A-Z]{2}", self.postcode):
            raise ValueError(f"invalid Dutch postcode: {self.postcode!r}")


@dataclass(frozen=True)
class Parcel:
    weight_kg: float
    length_cm: float
    width_cm: float
    height_cm: float

    def __post_init__(self) -> None:
        if min(self.weight_kg, self.length_cm, self.width_cm, self.height_cm) <= 0:
            raise ValueError("parcel weight and dimensions must be positive")

    def billable_kg(self) -> int:
        volumetric = self.length_cm * self.width_cm * self.height_cm / 5000
        return math.ceil(max(self.weight_kg, volumetric))


@dataclass(frozen=True)
class ShippingOptions:
    express: bool = False
    insured: bool = False


def quote(parcel: Parcel, to: Address, options: ShippingOptions = ShippingOptions()) -> int:
    cents = 500 + 100 * parcel.billable_kg()
    if to.country != "NL":
        cents += 1000
    if options.express:
        cents *= 2
    if options.insured:
        cents += 250
    return cents
