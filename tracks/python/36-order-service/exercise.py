"""Order pipeline, part 3: a service layer that wires domain, pricing, storage, payments and events.

domain.py and pricing.py are the reference solutions of parts 1 and 2. Build on them.
"""

from collections import defaultdict
from collections.abc import Callable, Iterable
from copy import deepcopy
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol
from uuid import uuid4

from domain import InvalidTransition, Money, Order, OrderError, OrderStatus
from pricing import PricingEngine, Quote


class OrderNotFound(OrderError):
    pass


class PaymentDeclined(Exception):
    pass


# TODO: OrderPlaced, OrderPaid, PaymentFailed, EventBus, OrderRepository, PaymentGateway,
#       InMemoryOrderRepository, Receipt, OrderService (see lesson.md)
