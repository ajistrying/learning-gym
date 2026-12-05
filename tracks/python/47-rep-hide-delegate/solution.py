"""Dispatch desk. Callers ask a shipment where it goes; only Order knows how that is decided."""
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
    gift_recipient: Customer | None = None

    def _recipient(self) -> Customer:
        return self.gift_recipient or self.customer

    def destination(self) -> Address:
        return self._recipient().address

    def recipient_name(self) -> str:
        return self._recipient().name


@dataclass
class Shipment:
    order: Order
    carrier: str

    def destination(self) -> Address:
        return self.order.destination()

    def recipient_name(self) -> str:
        return self.order.recipient_name()


def shipping_zone(shipment: Shipment) -> str:
    country = shipment.destination().country
    if country == "GB":
        return "domestic"
    return "eu" if country in EU else "world"


def label(shipment: Shipment) -> str:
    address = shipment.destination()
    return "\n".join([shipment.recipient_name().upper(), address.street,
                      f"{address.city} {address.postcode}", address.country])


def customs_declaration(shipment: Shipment) -> dict | None:
    country = shipment.destination().country
    if country == "GB":
        return None
    return {"order": shipment.order.id, "consignee": shipment.recipient_name(),
            "country": country, "grams": shipment.order.weight_grams}
