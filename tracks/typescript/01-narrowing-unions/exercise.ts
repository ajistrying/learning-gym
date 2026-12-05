export type Value = string | number | Date | string[]
export type Circle = { radius: number }
export type Rect = { width: number; height: number }
export type Shape = Circle | Rect

export function formatValue(value: Value): string {
  throw new Error("not implemented")
}

export function area(shape: Shape): number {
  throw new Error("not implemented")
}

export function lengthOf(input: unknown): number {
  throw new Error("not implemented")
}
