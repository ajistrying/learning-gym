export type Value = string | number | Date | string[]
export type Circle = { radius: number }
export type Rect = { width: number; height: number }
export type Shape = Circle | Rect

export function formatValue(value: Value): string {
  if (typeof value === "number") return value.toFixed(2)
  if (Array.isArray(value)) return value.join(", ")
  if (value instanceof Date) return value.toISOString().slice(0, 10)
  return value
}

export function area(shape: Shape): number {
  if ("radius" in shape) return Math.PI * shape.radius ** 2
  return shape.width * shape.height
}

export function lengthOf(input: unknown): number {
  if (typeof input === "string" || Array.isArray(input)) return input.length
  return 0
}
