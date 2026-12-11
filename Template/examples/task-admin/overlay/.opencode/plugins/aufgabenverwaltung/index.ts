import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { lstat, realpath } from "node:fs/promises"
import { isAbsolute, join, relative, resolve, sep } from "node:path"

const NAME = "aufgabenverwaltung"
const EINZEL = "aufgabe_anlegen"
const STATUS = "aufgabe_status_setzen"
const NAECHSTE = "aufgabe_naechste"
const ROLE = "projekt-aufgabenpflege"
const NACHWEIS_ROLE = "projekt-nachweispflege"
const PLAN_ROLE = "projekt-aufnahmeplanung"
const KLAER_ROLE = "projekt-aufnahme-klaeren"
const FORTSETZEN_ROLE = "projekt-aufgaben-fortsetzen"
const PLAN_STAND = "plan_stand"
const PLAN_AUFGABE = "plan_aufgaben"
const PLAN_VERBINDEN = "plan_verbinden"
const PLAN_FOLGE = "plan_folge"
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
const prioritaeten = { hoch: 80, normal: 50, niedrig: 20 } as const

function planKanten(anzahl: number) {
  const kanten = new Map<string, { task: number; requires: number }>()
  for (let task = 2; task <= anzahl; task++) {
    for (let requires = 1; requires < task; requires++) {
      kanten.set(`${task}-nach-${requires}`, { task, requires })
    }
  }
  return kanten
}

function kantenSchema(anzahl: number) {
  const moeglich = [...planKanten(anzahl).keys()]
  return {
    type: "object", additionalProperties: false, required: ["dependencies"],
    properties: {
      dependencies: { type: "array", uniqueItems: true, maxItems: moeglich.length,
        items: moeglich.length ? { type: "string", enum: moeglich } : { type: "string" } },
    },
  }
}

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
    type Quittung = "nachweis" | "status" | "folge"
    const quittiert = new Map<string, {art: Quittung; bis: number}>()
    type PlanPhase = "collect" | "connect" | "suggest" | "done"
    type Draft = Array<Record<string, unknown>>
    const planStand = new Map<string, { revision: number; next: number; expires: number; phase: PlanPhase; draft?: Draft }>()
    function planState(session: string) {
      const current = planStand.get(session)
      if (current && current.expires > Date.now()) return current
      planStand.delete(session)
      return undefined
    }
    function bindPlan(session: string, revision: number, next: number, phase: PlanPhase = "collect", draft?: Draft) {
      planStand.delete(session)
      if (planStand.size >= 64) {
        const oldest = planStand.keys().next()
        if (!oldest.done) planStand.delete(oldest.value)
      }
      planStand.set(session, { revision, next, phase, draft, expires: Date.now() + 300_000 })
    }
    function istQuittiert(session: string, art: Quittung): boolean {
      const current = quittiert.get(session)
      if (current && current.bis > Date.now()) return current.art === art
      quittiert.delete(session)
      return false
    }
    function quittieren(session: string, art: Quittung) {
      if (quittiert.size >= 64) {
        const oldest = quittiert.keys().next()
        if (!oldest.done) quittiert.delete(oldest.value)
      }
      quittiert.set(session, { art, bis: Date.now() + 300_000 })
    }
    function offenerNachweis(session: string) {
      const current = nachweisStand.get(session)
      if (current && current.expires > Date.now()) return current
      nachweisStand.delete(session)
      return undefined
    }
    await ctx.session.hook("prompt", (event) => {
      const session = String(event.sessionID)
      quittiert.delete(session)
      if (planState(session)?.phase === "done") planStand.delete(session)
    })
    await ctx.session.hook("context", (event) => {
      const session = String(event.sessionID)
      if (String(event.agent) === FORTSETZEN_ROLE) {
        const gelesen = istQuittiert(session, "folge")
        for (const name of Object.keys(event.tools)) if (gelesen || name !== NAECHSTE) delete event.tools[name]
        if (gelesen) {
          event.options.maxTokens = 60
          event.system.push({ type: "text", text: "Nenne den gelesenen Vorschlag mit ID und Grund oder dass keine ausführbare Aufgabe vorliegt. Nicht starten." })
        } else {
          event.system.push({ type: "text", text: "Lies jetzt ausschließlich aufgabe_naechste, damit der Vorschlag aus der Akte und nicht aus dem Chat kommt." })
        }
        return
      }
      if (String(event.agent) === KLAER_ROLE) {
        for (const name of Object.keys(event.tools)) delete event.tools[name]
        event.options.maxTokens = 72
        event.system.push({ type: "text", text: "Für diese Klärungsrunde ist kein Arbeitsplan gefragt. Stelle auf Deutsch genau eine fachliche Frage zum offenen Punkt der letzten Benutzernachricht. Gib keine Befehle aus." })
        return
      }
      if (String(event.agent) === PLAN_ROLE) {
        const stand = planState(session)
        const phase = stand?.phase
        const allowed = phase === "collect" ? PLAN_AUFGABE : phase === "connect" ? PLAN_VERBINDEN :
          phase === "suggest" ? PLAN_FOLGE : phase === "done" ? "" : PLAN_STAND
        for (const name of Object.keys(event.tools)) if (name !== allowed) delete event.tools[name]
        if (phase === undefined) event.system.push({ type: "text", text: "Lies einmal den Arbeitsstand mit plan_stand. Keine Umsetzung." })
        if (phase === "collect") event.system.push({ type: "text", text: "Bei klarem Auftrag: erfasse mit plan_aufgaben alle verlangten Teilergebnisse. priority ist hoch, normal oder niedrig. Keine fachlichen Regeln ausdenken. Bei offener Fachfrage nichts erfassen." })
        if (phase === "connect" && stand?.draft) {
          const anzahl = stand.draft.length
          const tool = event.tools[PLAN_VERBINDEN]
          if (tool) event.tools[PLAN_VERBINDEN] = { ...tool, input: kantenSchema(anzahl) }
          const moeglich = [...planKanten(anzahl).keys()].join(", ")
          event.system.push({ type: "text", text: `Wähle für dependencies nur tatsächliche Beziehungen aus diesen gültigen Kanten: ${moeglich || "keine"}. "2-nach-1" bedeutet, dass Aufgabe 2 Aufgabe 1 braucht. Unabhängige Aufgaben erhalten keinen Eintrag. Keine Nummern und keine Objekte übergeben. Bei offener Fachfrage nicht speichern.` })
        }
        if (phase === "suggest") event.system.push({ type: "text", text: "Rufe jetzt plan_folge auf. Keine weitere Änderung." })
        if (phase === "done") {
          event.options.maxTokens = 60
          event.system.push({ type: "text", text: "Gib den vorgeschlagenen Task und den Grund in einem Satz wieder. Keine Umsetzung." })
        }
        return
      }
      if (String(event.agent) === ROLE && istQuittiert(session, "status")) {
        for (const name of Object.keys(event.tools)) delete event.tools[name]
        event.options.maxTokens = 24
        event.system.push({ type: "text", text: "Der Status wurde gespeichert. Bestätige dies in einem kurzen Satz. Keine weitere Aktion." })
        return
      }
      if (String(event.agent) !== NACHWEIS_ROLE) return
      const abgeschlossen = istQuittiert(session, "nachweis")
      const allowed = abgeschlossen ? "" : offenerNachweis(session) ? NACHWEIS_MELDEN : NACHWEIS_STAND
      for (const name of Object.keys(event.tools)) if (name !== allowed) delete event.tools[name]
      if (abgeschlossen) {
        event.options.maxTokens = 24
        event.system.push({ type: "text", text: "Der Prüfnachweis wurde gespeichert. Bestätige dies in einem kurzen Satz. Keine weitere Aktion." })
      }
    })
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
          const session = String(call.sessionID)
          if (istQuittiert(session, "status")) throw new Error("Status bereits quittiert.")
          const q = query({ ...(input as Record<string, unknown>), op: "progress" })
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: STATUS, resources: ["progress"], save: [],
          })
          const content = await admin(cwd, q, call.signal)
          const receipt = JSON.parse(content)
          if (receipt.id === q.id && receipt.status === q.status && !("error" in receipt)) {
            quittieren(session, "status")
          }
          return { content }
        },
      })
      editor.add({
        name: NAECHSTE,
        description: "Nächste ausführbare Aufgabe mit Begründung aus der gespeicherten Akte lesen. Ändert nichts.",
        options: { codemode: false },
        input: { type: "object", additionalProperties: false, properties: {} },
        execute: async (_input, call) => {
          const role = String(call.agent)
          if (role !== ROLE && role !== FORTSETZEN_ROLE) throw new Error("Werkzeug nur in der Aufgabenpflege oder Wiederaufnahme.")
          const session = String(call.sessionID)
          if (role === FORTSETZEN_ROLE && istQuittiert(session, "folge")) throw new Error("Vorschlag bereits gelesen.")
          await ctx.permission.assert({
            sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: NAECHSTE, resources: ["propose"], save: [],
          })
          const content = await admin(cwd, { op: "propose" }, call.signal)
          if (role === FORTSETZEN_ROLE && !("error" in JSON.parse(content))) quittieren(session, "folge")
          return { content }
        },
      })
      editor.add({
        name: PLAN_STAND,
        description: "Vorhandene Aufgaben und den Planungsstand lesen. Ändert nichts.",
        options: { codemode: false },
        input: { type: "object", additionalProperties: false, properties: {} },
        execute: async (_input, call) => {
          if (String(call.agent) !== PLAN_ROLE) throw new Error("Werkzeug nur in der Aufnahmeplanung.")
          await ctx.permission.assert({ sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: PLAN_STAND, resources: ["view"], save: [] })
          const session = String(call.sessionID)
          if (planState(session)) throw new Error("Planungsstand bereits gelesen.")
          const content = await admin(cwd, { op: "view" }, call.signal)
          const data = JSON.parse(content)
          if (!("error" in data)) {
            const ids = [...data.active.map((task: { id: string }) => task.id), ...data.archived_ids]
            const next = Math.max(0, ...ids.map((value: string) => Number(value.slice(2)))) + 1
            if (!Number.isSafeInteger(data.revision) || !Number.isSafeInteger(next)) throw new Error("Ungültiger Planungsstand.")
            bindPlan(session, data.revision, next)
          }
          return { content }
        },
      })
      editor.add({
        name: PLAN_AUFGABE,
        description: "Aufgaben im Sitzungsentwurf erfassen. Das schreibt noch nichts in die Akte.",
        options: { codemode: false },
        input: {
          type: "object", additionalProperties: false, required: ["tasks"],
          properties: {
            tasks: { type: "array", minItems: 1, maxItems: 8, items: {
              type: "object", additionalProperties: false, required: ["title", "scope", "check", "priority"],
              properties: { title: string, scope: string, check: string,
                priority: { type: "string", enum: Object.keys(prioritaeten), description: "Relative Dringlichkeit: hoch vor normal vor niedrig." } },
            } },
          },
        },
        execute: async (input, call) => {
          if (String(call.agent) !== PLAN_ROLE) throw new Error("Werkzeug nur in der Aufnahmeplanung.")
          await ctx.permission.assert({ sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: PLAN_AUFGABE, resources: ["draft"], save: [] })
          const session = String(call.sessionID)
          const stand = planState(session)
          if (!stand || stand.phase !== "collect") throw new Error("Zuerst den Planungsstand in dieser Sitzung lesen.")
          const { tasks } = input as { tasks?: Draft }
          if (!Array.isArray(tasks) || tasks.length < 1 || tasks.length > 8 ||
              stand.next + tasks.length - 1 > 99_999_999 ||
              Buffer.byteLength(JSON.stringify(tasks), "utf8") > MAX_BYTES / 2) throw new Error("Ungültiger Task-Entwurf.")
          const draft = tasks.map((spec) => {
            const p = spec.priority
            if (typeof p !== "string" || !Object.hasOwn(prioritaeten, p)) {
              throw new Error("Priorität muss hoch, normal oder niedrig sein.")
            }
            return { ...spec, priority: prioritaeten[p as keyof typeof prioritaeten] }
          })
          bindPlan(session, stand.revision, stand.next, "connect", draft)
          return { content: JSON.stringify({ draft_only: true, positions: tasks.map((spec, i) => ({position: i + 1, title: spec.title})) }) }
        },
      })
      editor.add({
        name: PLAN_VERBINDEN,
        description: "Gültige Abhängigkeitskanten des Sitzungsentwurfs auswählen und den vollständigen Graphen speichern.",
        options: { codemode: false },
        input: kantenSchema(8),
        execute: async (input, call) => {
          if (String(call.agent) !== PLAN_ROLE) throw new Error("Werkzeug nur in der Aufnahmeplanung.")
          await ctx.permission.assert({ sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: PLAN_VERBINDEN, resources: ["intake"], save: [] })
          const session = String(call.sessionID)
          const stand = planState(session)
          if (!stand?.draft || stand.phase !== "connect") throw new Error("Zuerst den Aufgabenentwurf in dieser Sitzung erfassen.")
          const proposed = stand.draft
          const { dependencies } = input as { dependencies?: string[] }
          const idAt = (index: number) => "T-" + String(stand.next + index).padStart(3, "0")
          const kanten = planKanten(proposed.length)
          if (!Array.isArray(dependencies) || dependencies.length > kanten.size || new Set(dependencies).size !== dependencies.length) {
            throw new Error("Wähle jede gültige Abhängigkeitskante höchstens einmal.")
          }
          const voraussetzungen = proposed.map((): string[] => [])
          for (const key of dependencies) {
            const edge = kanten.get(key)
            if (!edge) throw new Error("Kante gehört nicht zu diesem Entwurf. Wähle nur angebotene Werte.")
            voraussetzungen[edge.task - 1].push(idAt(edge.requires - 1))
          }
          const tasks = proposed.map((entry, index) => {
            if (!entry || typeof entry !== "object" || Array.isArray(entry)) throw new Error("Ungültiger Task.")
            if (Object.hasOwn(entry, "id") || Object.hasOwn(entry, "depends_on")) {
              throw new Error("IDs werden vergeben; Abhängigkeiten stehen in dependencies.")
            }
            return { ...entry, id: idAt(index), depends_on: voraussetzungen[index] }
          })
          const q = query({ op: "intake", revision: stand.revision, tasks })
          planStand.delete(session)
          const content = await admin(cwd, q, call.signal)
          const receipt = JSON.parse(content)
          if (receipt.revision === stand.revision + 1 && receipt.added?.length === tasks.length &&
              receipt.added.every((value: string, index: number) => value === idAt(index))) {
            bindPlan(session, receipt.revision, stand.next + tasks.length, "suggest")
          }
          return { content }
        },
      })
      editor.add({
        name: PLAN_FOLGE,
        description: "Begründeten Vorschlag für die erste ausführbare Aufgabe lesen, ohne sie zu starten.",
        options: { codemode: false },
        input: { type: "object", additionalProperties: false, properties: {} },
        execute: async (_input, call) => {
          if (String(call.agent) !== PLAN_ROLE) throw new Error("Werkzeug nur in der Aufnahmeplanung.")
          const session = String(call.sessionID)
          const stand = planState(session)
          if (!stand || stand.phase !== "suggest") throw new Error("Erst die geplanten Aufgaben speichern.")
          await ctx.permission.assert({ sessionID: call.sessionID, agent: call.agent,
            source: { type: "tool", messageID: call.messageID, id: call.id },
            action: PLAN_FOLGE, resources: ["propose"], save: [] })
          const content = await admin(cwd, { op: "propose" }, call.signal)
          if (!("error" in JSON.parse(content))) bindPlan(session, stand.revision, stand.next, "done")
          return { content }
        },
      })
      editor.add({
        name: NACHWEIS_STAND,
        description: "Revision und Prüfplan einer einzelnen Aufgabe lesend abrufen.",
        options: { codemode: false },
        input: { type: "object", additionalProperties: false, required: ["id"], properties: { id } },
        execute: async (input, call) => {
          if (String(call.agent) !== NACHWEIS_ROLE) throw new Error("Werkzeug nur in der Nachweisrolle.")
          if (istQuittiert(String(call.sessionID), "nachweis")) throw new Error("Nachweis bereits quittiert.")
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
          if (istQuittiert(String(call.sessionID), "nachweis")) throw new Error("Nachweis bereits quittiert.")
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
          const stand = offenerNachweis(session)
          if (!stand) {
            throw new Error("Zuerst den Task mit nachweis_stand in dieser Sitzung lesen.")
          }
          const q = query({ note: "Prüfnachweis gemeldet.", ...fieldsFromModel,
            id: stand.id, revision: stand.revision, op: "evidence" })
          nachweisStand.delete(session)
          const content = await admin(cwd, q, call.signal)
          const receipt = JSON.parse(content)
          if (receipt.id === stand.id && !("error" in receipt)) quittieren(session, "nachweis")
          return { content }
        },
      })
    })
  },
})
