// utils.js from 2017, "migrated" to TypeScript by renaming it and adding `any` until tsc went quiet.
// It works at runtime. But every caller gets `any` back, so typos and wrong shapes sail through.
// Your job: give every function a precise type, with no `any` left anywhere in this file.

export function groupBy(items: any, keyFn: any): any {
  const out: any = {}
  for (const item of items) {
    const key = keyFn(item)
    if (out[key]) out[key].push(item)
    else out[key] = [item]
  }
  return out
}

export function pick(obj: any, keys: any): any {
  const out: any = {}
  for (const key of keys) out[key] = obj[key]
  return out
}

export function mapValues(obj: any, fn: any): any {
  const out: any = {}
  for (const key of Object.keys(obj)) out[key] = fn(obj[key], key)
  return out
}

export function parseUser(json: any): any {
  const data = JSON.parse(json)
  return { id: data.id, name: data.name, email: data.email ?? null, tags: data.tags ?? [] }
}
