import { FitAddon } from "@xterm/addon-fit"
import { Terminal as XTerm } from "@xterm/xterm"
import "@xterm/xterm/css/xterm.css"
import { useEffect, useRef } from "react"

/** A real shell in the Linux sandbox (docker exec over a WebSocket PTY). */
export function Terminal() {
  const el = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const term = new XTerm({
      fontFamily: "ui-monospace, SFMono-Regular, Menlo, monospace", fontSize: 13, cursorBlink: true,
      theme: { background: "#0a0a0a", foreground: "#e5e5e5" },
    })
    const fit = new FitAddon()
    term.loadAddon(fit)
    term.open(el.current!)
    const ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/api/terminal`)
    ws.binaryType = "arraybuffer"
    const resize = () => {
      fit.fit()
      if (ws.readyState === WebSocket.OPEN) ws.send(`\x00resize:${term.cols}x${term.rows}`)
    }
    ws.onopen = () => (resize(), term.focus())
    ws.onmessage = (e) => term.write(typeof e.data === "string" ? e.data : new Uint8Array(e.data))
    ws.onclose = () => term.write("\r\n\x1b[2m[session closed — reopen the exercise to reconnect]\x1b[0m\r\n")
    const sub = term.onData((d) => ws.readyState === WebSocket.OPEN && ws.send(d))
    const ro = new ResizeObserver(resize)
    ro.observe(el.current!)
    return () => (ro.disconnect(), sub.dispose(), ws.close(), term.dispose())
  }, [])

  return <div ref={el} className="h-full w-full bg-[#0a0a0a] p-2" />
}
