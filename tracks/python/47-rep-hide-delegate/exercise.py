"""Dispatch desk for a UK warehouse: zones, address labels and customs forms for each shipment.

Every function walks `shipment.order.customer.address...` to find where a parcel goes. Now
gift orders are coming: a parcel can go to someone other than the customer who paid. With these
chains, that's an edit in every function that ships anything (and those you can't see).

TODO (see lesson.md): hide the delegates behind `destination()` / `recipient_name()` on Order and
Shipment, so no chain is longer than two hops. Then add gift recipients.
"""
from dataclasses import dataclass

EU = {"FR", "DE", "IE", "NL", "ES", "IT"}


@dataclass
class Address:
    street: str
    city: str
    postcode: str
    country: str


@dataclass
class Customer:
    name: str
    address: Address


@dataclass
class Order:
    id: str
    customer: Customer
    weight_grams: int


@dataclass
class Shipment:
    order: Order
    carrier: str


def shipping_zone(shipment: Shipment) -> str:
    country = shipment.order.customer.address.country
    if country == "GB":
        return "domestic"
    return "eu" if country in EU else "world"


def label(shipment: Shipment) -> str:
    address = shipment.order.customer.address
    return "\n".join([shipment.order.customer.name.upper(), address.street,
                      f"{address.city} {address.postcode}", address.country])


def customs_declaration(shipment: Shipment) -> dict | None:
    if shipment.order.customer.address.country == "GB":
        return None
    return {"order": shipment.order.id, "consignee": shipment.order.customer.name,
            "country": shipment.order.customer.address.country, "grams": shipment.order.weight_grams}
