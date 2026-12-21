"""Locked, root-scoped npm installation. Refuse parent manifest discovery."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess


def command(root, cwd):
    root = root.resolve()
    if root != cwd.resolve():
        raise ValueError("run from the generated product root")
    for name in ("package.json","package-lock.json","node_modules",".npmrc"):
        path = root/name
        if path.is_symlink() or path.resolve() != path:
            raise ValueError("linked dependency path")
        if name.endswith(".json") and not path.is_file():
            raise ValueError("missing local "+name)
    manifest = json.loads((root/"package.json").read_text(encoding="utf-8-sig"))
    if not isinstance(manifest,dict) or "workspaces" in manifest:
        raise ValueError("requires a standalone npm product")
    return ["npm","--prefix",str(root),"ci","--workspaces=false","--ignore-scripts",
            "--no-audit","--no-fund"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply",action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    cmd = command(root,Path.cwd())
    if args.apply:
        cmd[0] = shutil.which("npm.cmd") or shutil.which("npm") or "npm"
        subprocess.run(cmd,cwd=root,check=True)
    else:
        print(cmd)
