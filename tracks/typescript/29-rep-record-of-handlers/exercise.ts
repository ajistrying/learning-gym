// TODO(refactor): cloud billing. Every function switches on `resource.kind`, so adding a resource
// type means finding and editing every switch (and the compiler won't tell you about `label`, which
// silently falls through to a default). Replace the switches with one record of handlers per kind
// (see lesson.md).

export type Resource =
  | { kind: "vm"; id: string; vcpus: number; hours: number }
  | { kind: "bucket"; id: string; gb: number }
  | { kind: "database"; id: string; gb: number; replicas: number }

export function monthlyCost(r: Resource): number {
  switch (r.kind) {
    case "vm":
      return r.vcpus * r.hours * 0.04
    case "bucket":
      return r.gb * 0.02
    case "database":
      return r.gb * 0.1 * (1 + r.replicas)
  }
}

export function describe(r: Resource): string {
  switch (r.kind) {
    case "vm":
      return `VM ${r.id} (${r.vcpus} vCPU, ${r.hours}h)`
    case "bucket":
      return `Bucket ${r.id} (${r.gb} GB)`
    case "database":
      return `Database ${r.id} (${r.gb} GB, ${r.replicas} replicas)`
  }
}

export function label(r: Resource): string {
  if (r.kind === "vm") return "compute"
  if (r.kind === "database") return "data"
  return "storage"
}

export function invoice(resources: readonly Resource[]): string[] {
  return resources.map((r) => `${label(r)}: ${describe(r)} = $${monthlyCost(r).toFixed(2)}`)
}
