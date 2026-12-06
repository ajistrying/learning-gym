/**
 * Editor intelligence for Monaco.
 * - TypeScript: Monaco's built-in TS language service (same TS 5.9 as the grader), configured like `tsc` in gym.py,
 *   with Node's type declarations served by the backend so `node:test` / `node:assert` resolve.
 * - Python: Monaco has no Python service, so completions, hover and signature help come from Jedi on the backend,
 *   and type-check diagnostics from Pyright.
 * Every exercise file is a model at file:///ex/<exercise id>/<name>, so imports between them resolve.
 */
import * as monaco from "monaco-editor"

export const fileUri = (exerciseId: string, name: string) => monaco.Uri.parse(`file:///ex/${exerciseId}/${name}`)
const exerciseOf = (uri: monaco.Uri) => uri.path.replace(/^\/ex\//, "").split("/").slice(0, -1).join("/")

async function post<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(`/api${path}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
  if (!r.ok) throw new Error(`${r.status}`)
  return r.json()
}

let ready = false
export function setupLanguages() {
  if (ready) return
  ready = true

  // ---- TypeScript: mirror the grader's flags (gym.py grade_ts) ----
  const ts = monaco.typescript
  ts.typescriptDefaults.setCompilerOptions({
    target: ts.ScriptTarget.ESNext, module: ts.ModuleKind.ESNext, moduleResolution: ts.ModuleResolutionKind.NodeJs,
    strict: true, noUncheckedIndexedAccess: true, allowImportingTsExtensions: true, noEmit: true,
    erasableSyntaxOnly: true, lib: ["es2023"], types: [], esModuleInterop: true, allowSyntheticDefaultImports: true,
  })
  ts.typescriptDefaults.setDiagnosticsOptions({ noSemanticValidation: false, noSyntaxValidation: false })
  ts.typescriptDefaults.setEagerModelSync(true)
  fetch("/api/ts/types").then((r) => r.json()).then((libs: { path: string; content: string }[]) =>
    libs.forEach((l) => ts.typescriptDefaults.addExtraLib(l.content, l.path)))

  // ---- Python: Jedi-backed providers ----
  const K = monaco.languages.CompletionItemKind
  const kinds: Record<string, monaco.languages.CompletionItemKind> = {
    module: K.Module, class: K.Class, instance: K.Variable, function: K.Function, param: K.Variable,
    path: K.File, keyword: K.Keyword, property: K.Property, statement: K.Variable,
  }
  const at = (model: monaco.editor.ITextModel, p: monaco.Position) => ({ source: model.getValue(), line: p.lineNumber, column: p.column })

  monaco.languages.registerCompletionItemProvider("python", {
    triggerCharacters: ["."],
    async provideCompletionItems(model, position) {
      const word = model.getWordUntilPosition(position)
      const range = new monaco.Range(position.lineNumber, word.startColumn, position.lineNumber, word.endColumn)
      const items = await post<{ label: string; kind: string; detail: string }[]>(`/py/${exerciseOf(model.uri)}/complete`, at(model, position)).catch(() => [])
      return { suggestions: items.map((c, i) => ({ label: c.label, kind: kinds[c.kind] ?? K.Text, detail: c.detail, insertText: c.label, range, sortText: String(i).padStart(4, "0") })) }
    },
  })

  monaco.languages.registerHoverProvider("python", {
    async provideHover(model, position) {
      if (!model.getWordAtPosition(position)) return null
      const { markdown } = await post<{ markdown: string }>(`/py/${exerciseOf(model.uri)}/hover`, at(model, position)).catch(() => ({ markdown: "" }))
      return markdown ? { contents: [{ value: markdown }] } : null
    },
  })

  monaco.languages.registerSignatureHelpProvider("python", {
    signatureHelpTriggerCharacters: ["(", ","],
    async provideSignatureHelp(model, position) {
      const sigs = await post<{ label: string; params: string[]; active: number | null; doc: string }[]>(`/py/${exerciseOf(model.uri)}/signature`, at(model, position)).catch(() => [])
      if (!sigs.length) return null
      return {
        value: {
          signatures: sigs.map((s) => ({ label: s.label, documentation: s.doc, parameters: s.params.map((p) => ({ label: p })) })),
          activeSignature: 0, activeParameter: sigs[0]?.active ?? 0,
        },
        dispose() {},
      }
    },
  })
}

type PyDiag = { severity: string; message: string; rule?: string; start: { line: number; character: number }; end: { line: number; character: number } }

/** Pyright diagnostics for a Python model, shown as squiggles (and in Monaco's hover/problems UI). */
export async function checkPython(model: monaco.editor.ITextModel) {
  const diags = await post<PyDiag[]>(`/py/${exerciseOf(model.uri)}/diagnostics`, { source: model.getValue() }).catch(() => null)
  if (!diags || model.isDisposed()) return
  const S = monaco.MarkerSeverity
  monaco.editor.setModelMarkers(model, "pyright", diags.map((d) => ({
    severity: d.severity === "error" ? S.Error : d.severity === "warning" ? S.Warning : S.Info,
    message: d.message, source: "pyright", code: d.rule ?? undefined,
    startLineNumber: d.start.line + 1, startColumn: d.start.character + 1, endLineNumber: d.end.line + 1, endColumn: d.end.character + 1,
  })))
}
