import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react"
import { api, type Track } from "./api"

type Store = { tracks: Track[]; error: string | null; reload: () => Promise<void> }
const Ctx = createContext<Store>({ tracks: [], error: null, reload: async () => {} })

/** One shared copy of the progress tree, so the sidebar and dashboard update right after a check. */
export function ProgressProvider({ children }: { children: ReactNode }) {
  const [tracks, setTracks] = useState<Track[]>([])
  const [error, setError] = useState<string | null>(null)
  const reload = useCallback(async () => {
    try {
      setTracks((await api.tracks()).tracks)
      setError(null)
    } catch (e) {
      setError(String(e))
    }
  }, [])
  useEffect(() => void reload(), [reload])
  return <Ctx.Provider value={{ tracks, error, reload }}>{children}</Ctx.Provider>
}

export const useProgress = () => useContext(Ctx)
