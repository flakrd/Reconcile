# Reconcile

Skill de Claude Code para armar un flujo de trabajo multi-agente con **ramas/worktrees git** + **carpeta de coordinación en Obsidian** en cualquier proyecto.

Pensada para equipos donde varios agentes IA trabajan en paralelo sin pisarse: cada uno tiene su rama propia, su bitácora compartida y una memoria persistente que recuerda las reglas del juego.

## Qué hace

Corriendo un único comando con un `config.json`, la skill crea (idempotentemente):

1. **Ramas y worktrees** por agente, derivados de una rama base (default `master`).
2. **Carpetas `Estado_<Agente>/`** en un vault Obsidian, con plantilla de bitácora.
3. **`PROTOCOLO.md`** raíz: roster, reglas de no-cruce y convenciones de tono.
4. **Plantillas de memoria persistente** para el Claude Code de cada agente.

Si algo ya existe, lo respeta — podés reejecutar cuantas veces quieras.

## Instalación

### Como skill de Claude Code

Descargá `reconcile.skill` desde [Releases](https://github.com/flakrd/Reconcile/releases) y arrastralo a la carpeta de skills de tu Claude Code:
- Unix/Mac: `~/.claude/skills/`
- Windows: `C:\Users\<vos>\.claude\skills\`

Reiniciá Claude Code.

### Como script standalone

Cloná el repo y corré `scripts/scaffold.py` directamente — no hace falta Claude Code.

```bash
git clone https://github.com/flakrd/Reconcile.git
cd Reconcile
python scripts/scaffold.py --config tu-config.json --assets-dir assets/
```

## Uso

1. Armá un `config.json`:

```json
{
  "project_name": "mi-proyecto",
  "project_root": "/ruta/al/repo",
  "base_branch": "master",
  "obsidian_vault": "/ruta/al/vault/docs",
  "language": "es-AR",
  "agents": [
    {"name": "Claude", "role": "desarrollo de producto", "branch": "master"},
    {"name": "Codex",  "role": "auditor experimental",  "branch": "feature/experimentos"},
    {"name": "Anti",   "role": "mesa de integración",   "branch": "stable/integracion"}
  ]
}
```

2. Si querés worktrees dedicados o memorias en carpeta específica, agregalos al agente:

```json
{
  "name": "Claude",
  "role": "desarrollo de producto",
  "branch": "master",
  "worktree_path": "/ruta/worktree",
  "memory_dir": "C:/Users/vos/.claude/projects/mi-proyecto/memory"
}
```

3. Corré:

```bash
python scripts/scaffold.py --config config.json --assets-dir assets/
```

## Estructura

```
Reconcile/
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
- Cada agente registra avances en su `Estado_<Agente>/Estado_Actual.md`.

## Licencia

MIT.
