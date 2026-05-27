# multiagente-setup

Skill de Claude Code para armar un flujo de trabajo multi-agente con **ramas/worktrees git** + **carpeta de coordinación en Obsidian** en cualquier proyecto.

Pensada para equipos donde varios agentes IA (Claude, Codex, Antigravity, etc.) trabajan en paralelo sin pisarse: cada uno tiene su rama propia, su bitácora compartida y una memoria persistente que recuerda las reglas del juego.

## Qué hace

Corriendo un único comando con un `config.json`, la skill crea (idempotentemente):

1. **Ramas y worktrees** por agente, derivados de una rama base (default `master`).
2. **Carpetas `Estado_<Agente>/`** en un vault Obsidian, con plantilla de bitácora.
3. **`PROTOCOLO.md`** raíz: roster, reglas de no-cruce y convenciones de tono.
4. **Plantillas de memoria persistente** para el Claude Code de cada agente.

Si algo ya existe, lo respeta — podés reejecutar cuantas veces quieras.

## Instalación

### Como skill de Claude Code

Descargá `multiagente-setup.skill` desde [Releases](https://github.com/flakrd/Reconcile/releases) y arrastralo a la carpeta de skills de tu Claude Code (`~/.claude/skills/` en Unix, `C:\Users\<vos>\.claude\skills\` en Windows). Reiniciá Claude Code.

### Como script standalone

Cloná el repo y corré `scripts/scaffold.py` directamente — no hace falta Claude Code.

```bash
git clone https://github.com/flakrd/Reconcile.git
cd Reconcile
python scripts/scaffold.py --config tu-config.json --assets-dir assets/
```

## Uso

1. Armá un `config.json` así (ejemplo del proyecto dita.ar):

```json
{
  "project_name": "dita.ar",
  "project_root": "C:/Users/jtruc/CLAUDIACODEA",
  "base_branch": "master",
  "obsidian_vault": "C:/Users/jtruc/CLAUDIACODEA/docs/arquitectura",
  "language": "es-AR",
  "agents": [
    {"name": "Claude", "role": "desarrollo de producto y features core", "branch": "master"},
    {"name": "Codex",  "role": "auditor experimental",                    "branch": "auditoria_dita"},
    {"name": "Anti",   "role": "ingeniero auditor / mesa de integración", "branch": "codex/reconcile-master-stable"}
  ]
}
```

2. Si querés worktrees dedicados o ubicar las memorias persistentes en una carpeta específica, agregalos al agente:

```json
{
  "name": "Claude",
  "role": "desarrollo de producto",
  "branch": "master",
  "worktree_path": "C:/Users/jtruc/CLAUDIACODEA",
  "memory_dir": "C:/Users/jtruc/.claude/projects/dita/memory"
}
```

3. Corré:

```bash
python scripts/scaffold.py --config config.json --assets-dir assets/
```

## Estructura

```
multiagente-setup/
├── SKILL.md                              # metadata + instrucciones para Claude
├── scripts/
│   └── scaffold.py                       # script idempotente
└── assets/
    ├── PROTOCOLO.md.template
    ├── estado_bitacora.md.template
    └── memory_agente.md.template
```

## Reglas que codifica el protocolo

- Cada agente trabaja únicamente en su rama. No edita ramas ajenas.
- Cambios cross-rama se anuncian en la bitácora antes de mergear.
- Convenciones de UI: español rioplatense (vos), sin signos de exclamación, colores vía tokens centralizados.

## Caso de uso original

Nació en [dita.ar](https://github.com/flakrd/DITA) — generador de demandas judiciales argentinas con IA — donde coexisten tres agentes:

- **Claude** desarrolla el producto en `master`.
- **Codex** experimenta en `auditoria_dita`.
- **Antigravity (Anti)** mantiene la mesa de integración en `codex/reconcile-master-stable`.

## Licencia

MIT.
