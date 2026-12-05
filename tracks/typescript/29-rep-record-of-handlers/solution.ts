export type Resource =
  | { kind: "vm"; id: string; vcpus: number; hours: number }
  | { kind: "bucket"; id: string; gb: number }
  | { kind: "database"; id: string; gb: number; replicas: number }
  | { kind: "cdn"; id: string; gbOut: number }

type Kind = Resource["kind"]

interface Handler<R> {
  cost(r: R): number
  describe(r: R): string
  label: string
}

const handlers: { [K in Kind]: Handler<Extract<Resource, { kind: K }>> } = {
  vm: { label: "compute", cost: (r) => r.vcpus * r.hours * 0.04, describe: (r) => `VM ${r.id} (${r.vcpus} vCPU, ${r.hours}h)` },
  bucket: { label: "storage", cost: (r) => r.gb * 0.02, describe: (r) => `Bucket ${r.id} (${r.gb} GB)` },
  database: {
    label: "data",
    cost: (r) => r.gb * 0.1 * (1 + r.replicas),
    describe: (r) => `Database ${r.id} (${r.gb} GB, ${r.replicas} replicas)`,
  },
  cdn: { label: "network", cost: (r) => r.gbOut * 0.08, describe: (r) => `CDN ${r.id} (${r.gbOut} GB out)` },
}

// TS can't correlate `handlers[r.kind]` with r's variant. Method-style parameters are bivariant, so
// the union of handlers widens to Handler<Resource> without a cast; the record type keeps each entry honest.
const handlerFor = (r: Resource): Handler<Resource> => handlers[r.kind]

export const monthlyCost = (r: Resource): number => handlerFor(r).cost(r)
export const describe = (r: Resource): string => handlerFor(r).describe(r)
export const label = (r: Resource): string => handlerFor(r).label

export function invoice(resources: readonly Resource[]): string[] {
  return resources.map((r) => `${label(r)}: ${describe(r)} = $${monthlyCost(r).toFixed(2)}`)
}
