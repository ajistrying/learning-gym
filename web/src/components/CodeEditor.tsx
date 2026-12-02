import Editor, { loader } from "@monaco-editor/react"
import * as monaco from "monaco-editor"
import EditorWorker from "monaco-editor/editor/editor.worker?worker"
import { Lock } from "lucide-react"
import { useEffect, useRef, useState } from "react"
import type { FileEntry } from "@/lib/api"
import { useDark } from "@/lib/theme"
import { cn } from "@/lib/utils"

// Bundle Monaco locally instead of the default CDN, so the editor works offline.
self.MonacoEnvironment = { getWorker: () => new EditorWorker() }
loader.config({ monaco })

type Props = {
  exerciseId: string
  files: FileEntry[]
  value: string
  onChange: (v: string) => void
  onRun: () => void
  onSave: () => void
}

/** VS Code's editor: your exercise file is editable; tests and support files are read-only tabs. */
export function CodeEditor({ exerciseId, files, value, onChange, onRun, onSave }: Props) {
  const dark = useDark()
  const [active, setActive] = useState(files[0]?.name)
  const keys = useRef({ onRun, onSave })
  keys.current = { onRun, onSave }
  useEffect(() => setActive(files[0]?.name), [exerciseId, files])
  const file = files.find((f) => f.name === active) ?? files[0]
  if (!file) return null

  return (
    <div className="flex h-full flex-col">
      <div className="flex shrink-0 gap-0.5 overflow-x-auto border-b bg-muted/40 px-2">
        {files.map((f) => (
          <button
            key={f.name}
            onClick={() => setActive(f.name)}
            className={cn("flex shrink-0 items-center gap-1.5 border-b-2 border-transparent px-3 py-1.5 font-mono text-xs text-muted-foreground hover:text-foreground",
              f.name === file.name && "border-primary text-foreground")}
          >
            {!f.editable && <Lock className="size-3" />}
            {f.name}
          </button>
        ))}
        <span className="ml-auto hidden self-center whitespace-nowrap text-[11px] text-muted-foreground xl:inline">⌘S save · ⌘↵ run tests</span>
      </div>
      <div className="min-h-0 flex-1">
        <Editor
          path={`${exerciseId}/${file.name}`}
          language="python"
          theme={dark ? "vs-dark" : "light"}
          value={file.editable ? value : file.content}
          onChange={(v) => file.editable && onChange(v ?? "")}
          options={{
            readOnly: !file.editable, minimap: { enabled: false }, fontSize: 13, tabSize: 4,
            scrollBeyondLastLine: false, automaticLayout: true, padding: { top: 12 },
            renderLineHighlight: "line", fontLigatures: true,
          }}
          onMount={(ed) => {
            ed.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, () => keys.current.onRun())
            ed.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.KeyS, () => keys.current.onSave())
          }}
        />
      </div>
    </div>
  )
}
