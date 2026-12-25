"""Install and run optional DeveloperOS tools outside the product checkout."""
import argparse
import hashlib
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("DEVELOPEROS_TOOLS", Path.home() / ".developeros" / "tools")).resolve()
QMD = "2.9.0"
GRUNTAS = "2026.12.30"
DIGESTS = {
    "darwin_amd64": "b7bf653cb066262c65a6220b8896f722d314ab9eaaa5f860a84bad7cabd33d21",
    "darwin_arm64": "af0e6a83777d8810987ab303ea89a1e0de126d48523c6789da34db0da230b807",
    "linux_amd64": "5517eab71cf8abeafca6942369c0b5ee169cf7b97f7eac4d72e34dd2d5549ef0",
    "linux_arm64": "0d32eb03d81fdf4e5c16d12105c197c87bb253a9502ca8cf000b7cb588cf1211",
    "windows_amd64": "bc8ed32fcfb57ebc5945e636cc0a1b295d4f7b4c219b85cf7de990e3c5dd157e",
}
ARCH = {"x86_64": "amd64", "aarch64": "arm64"}.get(platform.machine().lower(), platform.machine().lower())
TARGET = f"{platform.system().lower()}_{ARCH}"
BINARY = "gruntas.exe" if os.name == "nt" else "gruntas"
QMD_BIN = Path("node_modules/@tobilu/qmd/bin/qmd")


def install_gruntas(folder):
    if TARGET not in DIGESTS:
        raise SystemExit(f"Unsupported Gruntas platform {TARGET}")
    ext = "zip" if os.name == "nt" else "tar.gz"
    name = f"gruntas_{GRUNTAS}_{TARGET}.{ext}"
    url = f"https://github.com/gruntas/gruntas/releases/download/v{GRUNTAS}/{name}"
    archive = folder / name
    with urllib.request.urlopen(url, timeout=90) as response, archive.open("wb") as dest:
        shutil.copyfileobj(response, dest)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGESTS[TARGET]:
        raise SystemExit("Gruntas checksum mismatch")
    binary = folder / BINARY
    if ext == "zip":
        with zipfile.ZipFile(archive) as package:
            binary.write_bytes(package.read(BINARY))
    else:
        with tarfile.open(archive) as package:
            member = package.getmember(BINARY)
            if not member.isfile():
                raise SystemExit("Expected a regular executable")
            with package.extractfile(member) as source, binary.open("wb") as dest:
                shutil.copyfileobj(source, dest)
    binary.chmod(0o755)
    archive.unlink()


def command(tool, folder):
    if tool == "qmd":
        return ["node", str(folder / QMD_BIN)]
    return [str(folder / BINARY)]


def install(tool, folder):
    HOME.mkdir(parents=True, exist_ok=True)
    if folder.exists():
        subprocess.run(command(tool, folder) + ["--version"], cwd=HOME, check=True)
        return
    with tempfile.TemporaryDirectory(dir=HOME) as temp:
        stage = Path(temp) / "stage"
        stage.mkdir()
        if tool == "qmd":
            npm = "npm.cmd" if os.name == "nt" else "npm"
            subprocess.run([npm, "install", "--no-audit", "--no-fund", "--prefix",
                            str(stage), f"@tobilu/qmd@{QMD}"], cwd=stage, check=True)
        else:
            install_gruntas(stage)
        subprocess.run(command(tool, stage) + ["--version"], cwd=stage, check=True)
        stage.rename(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=["qmd", "gruntas"])
    parser.add_argument("action")
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if HOME.is_relative_to(ROOT):
        parser.error("Use a tools directory outside the checkout")
    version = QMD if args.tool == "qmd" else GRUNTAS
    folder = HOME / f"{args.tool}-{version}-{TARGET}"
    if args.action == "install":
        install(args.tool, folder)
        return
    if not folder.exists():
        parser.error(f"Run python factory/worker_tools.py {args.tool} install first")
    env = os.environ.copy()
    cli = command(args.tool, folder)
    if args.tool == "qmd":
        state = HOME / "indexes" / hashlib.sha256(str(ROOT).encode()).hexdigest()
        state.mkdir(parents=True, exist_ok=True)
        env.update(QMD_CONFIG_DIR=str(state), INDEX_PATH=str(state / "index.sqlite"),
                   XDG_CACHE_HOME=str(state))
        if args.action == "index":
            if (state / "index.yml").exists():
                cli += ["update"]
            else:
                cli += ["collection", "add", str(ROOT / "docs"), "--name", "product-docs"]
        elif args.action == "search" and len(args.args) == 1 and not args.args[0].startswith("-"):
            cli += ["search", args.args[0], "-c", "product-docs", "-n", "5"]
        elif args.action == "version":
            cli += ["--version"]
        else:
            parser.error('Use index, version or search "phrase"')
    else:
        if args.action in ("setup", "preview", "status", "run", "machines") and os.name == "nt":
            parser.error("Run this command on Linux or macOS")
        if args.action == "preview":
            cli += ["setup", "--dry-run"]
        elif args.action in ("setup", "status", "machines"):
            cli += [args.action]
        elif args.action == "run" and len(args.args) == 3:
            agent, account, task = args.args
            if agent not in ("claude", "codex", "pi") or account == "auto":
                parser.error("Choose claude, codex or pi and a named account")
            if any(not item.strip() or item.startswith("-") for item in args.args):
                parser.error("Supply an agent, explicit account and approved task")
            cli += ["run", agent, "--account", account, task]
        elif args.action == "version":
            cli += ["--version"]
        else:
            parser.error('Use preview, setup, status, machines, version or run AGENT ACCOUNT "task"')
    subprocess.run(cli, cwd=ROOT, env=env, check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except (OSError, KeyError, tarfile.TarError, zipfile.BadZipFile) as error:
        sys.exit(str(error))
