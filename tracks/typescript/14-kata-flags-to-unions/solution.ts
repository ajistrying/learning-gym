export type Zone = "domestic" | "eu" | "world"
export type Shipment =
  | { method: "pickup" }
  | { method: "post"; weightKg: number; speed: "standard" | "express"; zone: Zone }
  | { method: "courier"; weightKg: number; zone: "domestic" | "eu" }

const surcharge = { domestic: 0, eu: 8, world: 20 } satisfies Record<Zone, number>
const extraDays = { domestic: 0, eu: 2, world: 7 } satisfies Record<Zone, number>

const roundCents = (n: number) => Math.round(n * 100) / 100

export function shippingCost(shipment: Shipment): number {
  switch (shipment.method) {
    case "pickup":
      return 0
    case "post": {
      const base = 4 + shipment.weightKg * 1.5
      return roundCents((shipment.speed === "express" ? base * 2 : base) + surcharge[shipment.zone])
    }
    case "courier":
      return roundCents(12 + shipment.weightKg * 2 + surcharge[shipment.zone])
  }
}

export function deliveryDays(shipment: Shipment): number {
  switch (shipment.method) {
    case "pickup":
      return 0
    case "post":
      return (shipment.speed === "express" ? 1 : 3) + extraDays[shipment.zone]
    case "courier":
      return shipment.zone === "eu" ? 2 : 1
  }
}
