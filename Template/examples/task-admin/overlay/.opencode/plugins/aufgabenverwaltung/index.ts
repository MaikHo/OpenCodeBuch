import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { lstat, realpath } from "node:fs/promises"
import { isAbsolute, join, relative, resolve, sep } from "node:path"

const NAME = "aufgabenverwaltung"
const EINZEL = "aufgabe_anlegen"
const STATUS = "aufgabe_status_setzen"
const ROLE = "projekt-aufgabenpflege"
const NACHWEIS_ROLE = "projekt-nachweispflege"
const NACHWEIS_STAND = "nachweis_stand"
const NACHWEIS_MELDEN = "nachweis_melden"
const MAX_BYTES = 64 * 1024
const TIMEOUT_MS = 15_000
const fields = {
  intake: ["op", "revision", "tasks"],
  refine: ["op", "revision", "tasks", "note"],
  view: ["op"],
  propose: ["op"],
  progress: ["op", "revision", "id", "status", "note"],
  evidence: ["op", "revision", "id", "command", "result", "reference", "note"],
  archive: ["op", "revision", "id"],
} as const

type Operation = keyof typeof fields
type Query = Record<string, unknown> & { op: Operation }
const string = { type: "string" } as const
const id = { type: "string", pattern: "^T-[0-9]{3,8}$" } as const
const aufgabe = {
  type: "object", additionalProperties: false,
  required: ["id", "title", "scope", "check", "priority", "depends_on"],
  properties: {
    id, title: string, scope: string, check: string,
    priority: { type: "integer", minimum: 1, maximum: 100 },
    depends_on: { type: "array", maxItems: 40, items: id },
  },
} as const
const revision = { type: "integer", minimum: 0, description: "Frisch gelesene Revision für Änderungen." } as const
const status = { type: "string", enum: ["planned", "in_progress", "blocked"] } as const


function query(input: unknown): Query {
  if (!input || typeof input !== "object" || Array.isArray(input)) throw new Error("Objekt erwartet.")
  const q = input as Query
  if (typeof q.op !== "string" || !Object.hasOwn(fields, q.op)) throw new Error("Diese Aktion ist nicht erlaubt.")
  const required = fields[q.op] as readonly string[]
  const allowed = q.op === "view" ? [...required, "id"] : required
  const missing = required.filter((key) => !Object.hasOwn(q, key))
  if (missing.length) throw new Error("Fehlende Pflichtfelder: " + missing.join(", "))
  if (Object.keys(q).some((key) => !allowed.includes(key))) {
    throw new Error("Zusätzliche Eingabefelder sind für diese Aktion nicht zulässig.")
  }
  return q
}

async function safeEntry(path: string, dir: boolean, missing = false) {
  try {
    const st = await lstat(path)
    if (st.isSymbolicLink() || (dir ? !st.isDirectory() : !st.isFile() || st.nlink !== 1)) {
      throw new Error("Aufgabenverwaltung verweigert symbolische Links, Mehrfachverknüpfungen und falsche Dateitypen.")
    }
  } catch (error) {
    if (missing && (error as NodeJS.ErrnoException).code === "ENOENT") return
    throw error
  }
}

async function paths(directory: string) {
  if (!isAbsolute(directory) || resolve(directory) !== await realpath(directory)) {
    throw new Error("Ein kanonischer lokaler Projektpfad ohne symbolische Links ist erforderlich.")
  }
  const opencode = join(directory, ".opencode")
  const engineDir = join(opencode, "task-admin")
  const project = join(directory, ".project")
  for (const dir of [opencode, engineDir, project]) await safeEntry(dir, true)
  const engine = join(engineDir, "task_admin.py")
  const db = join(project, "tasks.sqlite")
  await safeEntry(engine, false)
  for (const path of [db, db + "-journal", db + "-wal", db + "-shm"]) await safeEntry(path, false, true)
  // Pfade bleiben fest relativ zum vom Server bestimmten Startverzeichnis.
  for (const path of [engine, db]) {
    const rel = relative(directory, path)
    if (!rel || rel === ".." || rel.startsWith(".." + sep) || isAbsolute(rel)) {
      throw new Error("Datei liegt nicht im lokalen Projekt.")
    }
  }
  return { engine, db }
}

async function admin(cwd: string, q: Query, signal: AbortSignal): Promise<string> {
  const { engine, db } = await paths(cwd)
  const input = JSON.stringify(q)
  if (Buffer.byteLength(input, "utf8") > MAX_BYTES) throw new Error("Eingabe zu groß; in kleinere Aufnahmen aufteilen.")
  return new Promise((ok, reject) => {
    const child = spawn("python3", ["-I", "-B", engine, "--db", db, "admin"], {
      cwd, shell: false, signal, stdio: ["pipe", "pipe", "ignore"],
      env: { PATH: process.env.PATH ?? "/usr/bin:/bin" },
    })
    let stdout: Buffer[] = []
    let size = 0
    const limit = setTimeout(() => {
      child.kill("SIGKILL")
      reject(new Error("Zeitgrenze erreicht. Vor einem neuen Versuch den Stand erneut lesen."))
    }, TIMEOUT_MS)
    child.on("error", () => {
      clearTimeout(limit)
      reject(new Error("Lokale Aufgabenverwaltung konnte nicht gestartet oder abgeschlossen werden."))
    })
    child.stdin.on("error", () => {
      // close/error der Kindprozess-Instanz meldet das Ergebnis.
    })
    child.stdout.on("data", (chunk: Buffer) => {
      size += chunk.length
      if (size > MAX_BYTES) {
        child.kill("SIGKILL")
        stdout = []
      } else {
        stdout.push(chunk)
      }
    })
    child.on("close", (code) => {
      clearTimeout(limit)
      if (size > MAX_BYTES) {
        reject(new Error("Ausgabe zu groß; einen einzelnen Auftrag lesen."))
        return
      }
      const result = Buffer.concat(stdout).toString("utf8").trim()
      try {
        const parsed = JSON.parse(result)
        if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new Error()
        if (code !== 0 && typeof parsed.error !== "string") throw new Error()
        ok(JSON.stringify(parsed))
      } catch {
        reject(new Error("Keine gültige Antwort der lokalen Aufgabenverwaltung. Vor einem neuen Versuch Stand prüfen."))
      }
    })
    child.stdin.end(input)
  })
}

export default Plugin.define({
  id: "opencodebuch.aufgabenverwaltung",
  async setup(ctx) {
    const cwd = ctx.location.directory
    // Kein projektübergreifender Zugriff aus einer anderen Server-Location.
    if (ctx.location.workspaceID) return
    // Nur ein zuvor in derselben Sitzung gelesener Stand ist für eine Meldung verwendbar.
    const nachweisStand = new Map<string, { id: string; revision: number; expires: number }>()
    await ctx.tool.transform((editor) => {
      editor.add({
        name: NAME,
        description: "Optionale lokale Aufgabenakte lesen, Aufgaben aufnehmen, vor der Freigabe präzisieren, vorschlagen, Fortschritt melden und bereits menschlich abgenommene Aufgaben archivieren. Beginnt keine Umsetzung und erteilt keine Freigabe.",
        options: { codemode: false },
        input: {
          type: "object",
          additionalProperties: false,
          required: ["op"],
          properties: {
            op: { type: "string", enum: Object.keys(fields).filter((op) => op !== "evidence"), description: "Administrative Aktion." },
            revision,
            id,
            tasks: { type: "array", minItems: 1, maxItems: 40, items: aufgabe },
            status,
            note: string,
          },
        },
        execute: async (input, call) => {
          if (String(call.agent) !== ROLE) throw new Error("Werkzeug nur in der ausdrücklichen Aufgabenpflege-Rolle.")
          const q = query(input)
          if (q.op === "evidence") throw new Error("Nachweise nur in der getrennten Nachweisrolle.")
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: NAME, resources: [q.op], save: [],
          })
          return { content: await admin(cwd, q, call.signal) }
        },
      })
      editor.add({
        name: EINZEL,
        description: "Genau eine neue, noch nicht freigegebene Aufgabe in der lokalen Akte speichern.",
        options: { codemode: false },
        input: {
          type: "object", additionalProperties: false, required: ["revision", ...aufgabe.required],
          properties: { revision, ...aufgabe.properties },
        },
        execute: async (input, call) => {
          if (String(call.agent) !== ROLE) throw new Error("Werkzeug nur in der ausdrücklichen Aufgabenpflege-Rolle.")
          const { revision: stand, ...task } = input as Record<string, unknown>
          const q = query({ op: "intake", revision: stand, tasks: [task] })
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: EINZEL, resources: ["intake"], save: [],
          })
          return { content: await admin(cwd, q, call.signal) }
        },
      })
      editor.add({
        name: STATUS,
        description: "Den gemeldeten Status genau einer Aufgabe speichern. Erteilt keine Freigabe und startet keine Umsetzung.",
        options: { codemode: false },
        input: {
          type: "object", additionalProperties: false, required: ["revision", "id", "status", "note"],
          properties: { revision, id, status, note: string },
        },
        execute: async (input, call) => {
          if (String(call.agent) !== ROLE) throw new Error("Werkzeug nur in der ausdrücklichen Aufgabenpflege-Rolle.")
          const q = query({ ...(input as Record<string, unknown>), op: "progress" })
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: STATUS, resources: ["progress"], save: [],
          })
          return { content: await admin(cwd, q, call.signal) }
        },
      })
      editor.add({
        name: NACHWEIS_STAND,
        description: "Revision und Prüfplan einer einzelnen Aufgabe lesend abrufen.",
        options: { codemode: false },
        input: { type: "object", additionalProperties: false, required: ["id"], properties: { id } },
        execute: async (input, call) => {
          if (String(call.agent) !== NACHWEIS_ROLE) throw new Error("Werkzeug nur in der Nachweisrolle.")
          const q = query({ ...(input as Record<string, unknown>), op: "view" })
          if (typeof q.id !== "string") throw new Error("Task-ID fehlt.")
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: NACHWEIS_STAND, resources: ["view"], save: [],
          })
          const session = String(call.sessionID)
          nachweisStand.delete(session)
          const content = await admin(cwd, q, call.signal)
          const data = JSON.parse(content)
          if ("error" in data) return { content }
          const { task } = data
          if (!Number.isSafeInteger(data.revision) || data.revision < 0 || task.spec.id !== q.id) {
            throw new Error("Der gelesene Task-Stand konnte nicht zugeordnet werden.")
          }
          if (nachweisStand.size >= 64) {
            const oldest = nachweisStand.keys().next()
            if (!oldest.done) nachweisStand.delete(oldest.value)
          }
          nachweisStand.set(session, { id: task.spec.id, revision: data.revision, expires: Date.now() + 300_000 })
          return { content: JSON.stringify({ revision: data.revision, id: task.spec.id, status: task.status,
            check: task.spec.check, implementation_authorized: task.implementation !== null }) }
        },
      })
      editor.add({
        name: NACHWEIS_MELDEN,
        description: "Einen vorhandenen Prüfnachweis melden. Keine Ausführung, kein Statuswechsel, keine Abnahme.",
        options: { codemode: false },
        input: {
          type: "object", additionalProperties: false,
          required: ["command", "result", "reference"],
          properties: { command: { type: "string", description: "Befehl als Text; wird nicht ausgeführt." },
            result: { type: "string", enum: ["pass", "fail", "not_run"], description: "Gemeldetes Ergebnis: pass bei bestandenem Test, fail bei Fehlschlag, not_run ohne Ausführung." },
            reference: { ...string, description: "Referenz des Belegs, niemals die Task-ID." }, note: string },
        },
        execute: async (input, call) => {
          if (String(call.agent) !== NACHWEIS_ROLE) throw new Error("Werkzeug nur in der Nachweisrolle.")
          const fieldsFromModel = input as Record<string, unknown>
          if (Object.hasOwn(fieldsFromModel, "id") || Object.hasOwn(fieldsFromModel, "revision")) {
            throw new Error("Task und Revision werden aus dem gelesenen Nachweisstand übernommen.")
          }
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: NACHWEIS_MELDEN, resources: ["evidence"], save: [],
          })
          const session = String(call.sessionID)
          const stand = nachweisStand.get(session)
          if (!stand || stand.expires <= Date.now()) {
            nachweisStand.delete(session)
            throw new Error("Zuerst den Task mit nachweis_stand in dieser Sitzung lesen.")
          }
          const q = query({ note: "Prüfnachweis gemeldet.", ...fieldsFromModel,
            id: stand.id, revision: stand.revision, op: "evidence" })
          nachweisStand.delete(session)
          return { content: await admin(cwd, q, call.signal) }
        },
      })
    })
  },
})
