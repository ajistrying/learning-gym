import Editor, { loader } from "@monaco-editor/react"
import * as monaco from "monaco-editor"
import EditorWorker from "monaco-editor/editor/editor.worker?worker"
import TsWorker from "monaco-editor/language/typescript/ts.worker?worker"
import { Lock } from "lucide-react"
import { useEffect, useRef, useState } from "react"
import type { FileEntry } from "@/lib/api"
import { checkPython, fileUri, setupLanguages } from "@/lib/languages"
import { useDark } from "@/lib/theme"
import { cn } from "@/lib/utils"

// Bundle Monaco locally instead of the default CDN, so the editor works offline.
self.MonacoEnvironment = { getWorker: (_, label) => (label === "typescript" || label === "javascript" ? new TsWorker() : new EditorWorker()) }
loader.config({ monaco })
setupLanguages()

const languageOf = (name: string) => (name.endsWith(".ts") ? "typescript" : name.endsWith(".sql") ? "sql" : "python")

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

  // One model per file so cross-file imports, go-to-definition and type errors work across tabs.
  useEffect(() => {
    for (const f of files) {
      const uri = fileUri(exerciseId, f.name)
      const lang = languageOf(f.name)
      const m = monaco.editor.getModel(uri) ?? monaco.editor.createModel(f.editable ? value : f.content, lang, uri)
      if (!f.editable && m.getValue() !== f.content) m.setValue(f.content)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps -- value is synced by <Editor>; this only seeds models
  }, [exerciseId, files])

  // Pyright squiggles for the Python file you're editing, shortly after you stop typing.
  const editable = files.find((f) => f.editable)
  useEffect(() => {
    if (!editable?.name.endsWith(".py")) return
    const t = setTimeout(() => {
      const m = monaco.editor.getModel(fileUri(exerciseId, editable.name))
      if (m) checkPython(m)
    }, 500)
    return () => clearTimeout(t)
  }, [exerciseId, editable?.name, value])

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
          path={fileUri(exerciseId, file.name).toString()}
          language={languageOf(file.name)}
          theme={dark ? "vs-dark" : "light"}
          value={file.editable ? value : file.content}
          onChange={(v) => file.editable && onChange(v ?? "")}
          options={{
            readOnly: !file.editable, minimap: { enabled: false }, fontSize: 13, tabSize: file.name.endsWith(".ts") ? 2 : 4,
            scrollBeyondLastLine: false, automaticLayout: true, padding: { top: 12 },
            renderLineHighlight: "line", fontLigatures: true, fixedOverflowWidgets: true,
            quickSuggestions: { other: true, comments: false, strings: false }, suggestOnTriggerCharacters: true,
            parameterHints: { enabled: true }, hover: { enabled: "on", delay: 300 },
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
