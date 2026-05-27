"""
Scaffold idempotente para un flujo multi-agente:
- ramas git + worktrees por agente
- carpetas Estado_<Agente>/ + bitácora en el vault Obsidian
- PROTOCOLO.md en la raíz del vault
- plantilla de memoria persistente por agente
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(cmd, cwd=None, check=True):
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and result.returncode != 0:
        print(f"ERROR ejecutando: {' '.join(cmd)}", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        sys.exit(1)
    return result


def is_git_repo(repo):
    r = run(["git", "-C", repo, "rev-parse", "--is-inside-work-tree"], check=False)
    return r.returncode == 0 and r.stdout.strip() == "true"


def branch_exists(repo, branch):
    r = run(["git", "-C", repo, "rev-parse", "--verify", f"refs/heads/{branch}"], check=False)
    return r.returncode == 0


def worktree_paths(repo):
    r = run(["git", "-C", repo, "worktree", "list", "--porcelain"], check=False)
    paths = []
    for line in r.stdout.splitlines():
        if line.startswith("worktree "):
            paths.append(Path(line[len("worktree "):]).resolve())
    return paths


def ensure_branch(repo, branch, base):
    if branch_exists(repo, branch):
        print(f"  · rama {branch} ya existe")
        return
    if not branch_exists(repo, base):
        print(f"  ! rama base {base} no existe en {repo}", file=sys.stderr)
        sys.exit(1)
    run(["git", "-C", repo, "branch", branch, base])
    print(f"  + rama {branch} (desde {base})")


def ensure_worktree(repo, path, branch):
    path = Path(path).resolve()
    existing = worktree_paths(repo)
    if path in existing:
        print(f"  · worktree {path} ya existe")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    run(["git", "-C", repo, "worktree", "add", str(path), branch])
    print(f"  + worktree {path} -> {branch}")


def render(template_path, **vars):
    txt = Path(template_path).read_text(encoding="utf-8")
    for k, v in vars.items():
        txt = txt.replace("{{" + k + "}}", str(v))
    return txt


def write_if_absent(path, content):
    path = Path(path)
    if path.exists():
        print(f"  · {path} ya existe (respeto el archivo)")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"  + {path}")


def slugify(s):
    return "".join(c.lower() if c.isalnum() else "_" for c in s).strip("_")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="Ruta al config.json")
    ap.add_argument("--assets-dir", required=True, help="Carpeta assets/ de la skill")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    repo = cfg["project_root"]
    base = cfg.get("base_branch", "master")
    vault = Path(cfg["obsidian_vault"])
    agents = cfg["agents"]
    project = cfg["project_name"]
    assets = Path(args.assets_dir)

    print(f"== {project} ==")
    print(f"Repo:  {repo}")
    print(f"Base:  {base}")
    print(f"Vault: {vault}")
    print()

    if not is_git_repo(repo):
        print(f"ERROR: {repo} no es un repo git. Corré 'git init' primero.", file=sys.stderr)
        sys.exit(1)

    print("[1/4] Ramas y worktrees")
    for a in agents:
        ensure_branch(repo, a["branch"], base)
        if a.get("worktree_path"):
            ensure_worktree(repo, a["worktree_path"], a["branch"])

    print("\n[2/4] Carpetas Estado_<Agente> en el vault")
    for a in agents:
        folder = vault / f"Estado_{a['name']}"
        folder.mkdir(parents=True, exist_ok=True)
        write_if_absent(
            folder / "Estado_Actual.md",
            render(
                assets / "estado_bitacora.md.template",
                agente=a["name"],
                rol=a["role"],
                rama=a["branch"],
                proyecto=project,
            ),
        )

    print("\n[3/4] PROTOCOLO.md")
    tabla = "\n".join(
        f"| {a['name']} | {a['role']} | `{a['branch']}` | `{a.get('worktree_path','-')}` | `Estado_{a['name']}/` |"
        for a in agents
    )
    no_cruce = "\n".join(
        f"- **{a['name']}** trabaja únicamente en `{a['branch']}`. No edita las ramas de los demás."
        for a in agents
    )
    write_if_absent(
        vault / "PROTOCOLO.md",
        render(
            assets / "PROTOCOLO.md.template",
            proyecto=project,
            base=base,
            tabla=tabla,
            no_cruce=no_cruce,
        ),
    )

    print("\n[4/4] Memoria persistente por agente")
    slug = slugify(project)
    for a in agents:
        mem_dir = Path(a.get("memory_dir") or (vault / f"Estado_{a['name']}" / "memory"))
        otros = ", ".join(f"{x['name']} ({x['branch']})" for x in agents if x["name"] != a["name"])
        write_if_absent(
            mem_dir / f"project_{slug}_multiagente.md",
            render(
                assets / "memory_agente.md.template",
                agente=a["name"],
                rol=a["role"],
                rama=a["branch"],
                proyecto=project,
                otros_agentes=otros,
            ),
        )

    print("\nScaffold completo.")


if __name__ == "__main__":
    main()
