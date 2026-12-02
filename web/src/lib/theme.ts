import { useSyncExternalStore } from "react"

/** Subscribe to a CSS media query. */
export function useMedia(query: string) {
  const mq = window.matchMedia(query)
  return useSyncExternalStore((cb) => (mq.addEventListener("change", cb), () => mq.removeEventListener("change", cb)), () => mq.matches)
}

const dark = window.matchMedia("(prefers-color-scheme: dark)")
const apply = () => document.documentElement.classList.toggle("dark", dark.matches)
apply()
dark.addEventListener("change", apply)

/** Follows the OS light/dark setting. */
export const useDark = () => useMedia("(prefers-color-scheme: dark)")
