---
name: multiagente-setup
description: Scaffoldea un flujo de trabajo multi-agente con ramas git, worktrees y carpeta de coordinación en Obsidian para un proyecto. Usar cuando el usuario quiera organizar varios agentes IA (Claude, Codex, Antigravity, etc.) trabajando en ramas separadas sin pisarse, con bitácoras compartidas y memoria persistente por agente. Aplica también cuando mencione "flujo multiagente", "armar agentes en ramas", "protocolo de no-cruce", "coordinar Claude con Codex", "exportar nuestro sistema multiagente", o pida replicar el patrón dita.ar en otro proyecto.
---

# Multiagente Setup

Esta skill arma de cero (o completa idempotentemente) un protocolo de trabajo multi-agente para un proyecto. Cada agente tiene su rama git, opcionalmente un worktree dedicado, una carpeta de bitácora en un vault Obsidian compartido y una plantilla de memoria persistente para su Claude Code (o equivalente).

## Cuándo usarla

- El usuario menciona "flujo multiagente", "agentes en ramas separadas", "Codex + Claude + Anti", "protocolo de no-cruce", "armar coordinación entre agentes".
- Quiere replicar el patrón usado en dita.ar (3 agentes, 3 ramas, vault Obsidian) en otro proyecto.
- Pide "exportar" o "empaquetar" la forma de trabajo multi-agente para compartirla con otros equipos.

## Inputs necesarios

Antes de correr el scaffold, recolectá estos datos del usuario. Si falta alguno, preguntá; no inventes valores por defecto silenciosamente excepto donde se indica.

1. **`project_name`** — nombre humano del proyecto (ej. "dita.ar").
2. **`project_root`** — ruta absoluta al repo git.
3. **`base_branch`** — rama desde la cual derivar las demás. Default: `master`.
4. **`obsidian_vault`** — ruta absoluta a la carpeta donde viven las bitácoras (subcarpeta de un vault Obsidian o vault dedicado).
5. **`agents`** — lista de agentes. Por cada uno:
   - `name` — corto, sin espacios (`Claude`, `Codex`, `Anti`).
   - `role` — frase breve ("desarrollo de producto", "auditor", "experimentación").
   - `branch` — rama propia (`master`, `auditoria_dita`, `codex/reconcile-master-stable`).
   - `worktree_path` *(opcional)* — ruta donde montar el worktree.
   - `memory_dir` *(opcional)* — carpeta donde dejar la plantilla de memoria persistente. Para Claude Code en Windows suele ser `C:\Users\<user>\.claude\projects\<slug>\memory\`.
6. **`language`** *(opcional)* — idioma de las plantillas. Default: `es-AR` (rioplatense).

Pedile al usuario que confirme estos datos en un único mensaje, o guiá la conversación pregunta por pregunta si es más cómodo. Si el usuario ya está en una conversación con contexto de un proyecto, intentá inferir `project_name`, `project_root` y `base_branch` y solo confirmar.

## Cómo correrla

1. Armá un `config.json` con los inputs en una ruta temporal (ej. `<project_root>/.multiagente-setup.json`).
2. Ejecutá:

   ```
   python <skill_dir>/scripts/scaffold.py --config <path-al-config> --assets-dir <skill_dir>/assets
   ```

3. El script es **idempotente**: si una rama, worktree, carpeta o archivo ya existe, lo respeta y solo loguea. Podés reejecutarlo cuantas veces quieras sin romper nada.

## Qué hace el scaffold

1. **Ramas y worktrees.** Por cada agente:
   - Crea la rama desde `base_branch` si no existe (`git branch <rama> <base>`).
   - Si hay `worktree_path`, monta `git worktree add <path> <rama>`.
2. **Carpetas `Estado_<Agente>/` en el vault Obsidian.** Por cada agente crea la carpeta y un `Estado_Actual.md` con la plantilla de bitácora.
3. **`PROTOCOLO.md`** en la raíz del vault: tabla con el roster, reglas de no-cruce y convenciones de tono.
4. **Memoria persistente por agente:** un archivo en `memory_dir` con frontmatter listo para que el Claude Code de ese agente lo cargue (rol, rama, otros agentes, reglas).

## Verificación post-run

Después de correr el scaffold, mostrale al usuario:

- Resumen de qué se creó vs. qué ya existía (tomado del stdout del script).
- Ruta del `PROTOCOLO.md` para abrirlo en Obsidian.
- Recordatorio: cada agente tiene que cargar su archivo de memoria en su propio Claude Code.

## Ejemplo: caso dita.ar

```json
{
  "project_name": "dita.ar",
  "project_root": "C:/Users/jtruc/CLAUDIACODEA",
  "base_branch": "master",
  "obsidian_vault": "C:/Users/jtruc/CLAUDIACODEA/docs/arquitectura",
  "language": "es-AR",
  "agents": [
    {"name": "Claude", "role": "desarrollo de producto y features core", "branch": "master"},
    {"name": "Codex",  "role": "auditor experimental",                   "branch": "auditoria_dita"},
    {"name": "Anti",   "role": "ingeniero auditor / mesa de integración","branch": "codex/reconcile-master-stable"}
  ]
}
```

## Notas

- La skill no toca ramas ajenas: el script solo crea (nunca borra) ramas/worktrees y respeta archivos existentes.
- Si el repo todavía no es git, el script falla con un mensaje claro: pediles `git init` primero.
- Para idiomas distintos al rioplatense, copiá los templates de `assets/` y reemplazá los textos antes de correr el scaffold. El campo `language` queda en el config para iteraciones futuras.
- La skill no fuerza el cumplimiento del protocolo en vivo — eso queda en disciplina del equipo y en la memoria persistente que carga cada agente.
