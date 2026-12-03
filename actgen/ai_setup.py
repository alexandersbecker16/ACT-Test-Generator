"""Download, start and connect the free local AI model used for AI-written passages.

    python -m actgen --setup-ai          # one-time setup (also runs automatically the first time AI passages are chosen)

Steps (each skipped if already done):

1. Find Ollama (the free program that runs open models locally).  If it is not
   installed, download it from GitHub releases into ``<project>/models/ollama``
   (Linux and macOS; on Windows, install it from https://ollama.com).
2. Start the Ollama server if it is not running.
3. Download the model (default ``qwen2.5:7b``, about 4.7 GB) with
   ``ollama pull``; if the Ollama registry is unreachable, fetch the same model
   file from Hugging Face instead.

Nothing here needs an account, an API key or usage tokens.  Only the standard
library is used; the downloads come from github.com and ollama.com (or
huggingface.co).
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
import tarfile
import time
import urllib.request
import zipfile
from pathlib import Path

DEFAULT_MODEL = "qwen2.5:7b"
DEFAULT_URL = "http://localhost:11434"
# The model lives next to the generator, in <project>/models/ (excluded from git: it is ~6 GB).
PROJECT_DIR = Path(__file__).resolve().parents[1]
HOME_DIR = Path(os.environ.get("ACTGEN_OLLAMA_DIR", PROJECT_DIR / "models" / "ollama"))
MODELS_DIR = HOME_DIR / "models"


def _env() -> dict:
    """Environment for every ollama command: keep downloaded models inside the project folder."""
    return {**os.environ, "OLLAMA_MODELS": str(MODELS_DIR)}
GGUF = {"qwen2.5:7b": "https://huggingface.co/bartowski/Qwen2.5-7B-Instruct-GGUF/resolve/main/"
                      "Qwen2.5-7B-Instruct-Q4_K_M.gguf"}
RELEASE = "https://github.com/ollama/ollama/releases/latest/download/"


def _say(msg: str) -> None:
    print(msg, flush=True)


def find_ollama() -> str | None:
    cands = [HOME_DIR / "bin" / "ollama", HOME_DIR / "ollama",
             HOME_DIR / "ollama.exe", Path("/Applications/Ollama.app/Contents/Resources/ollama"),
             Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe",
             shutil.which("ollama")]
    for c in cands:
        if c and Path(c).is_file() and os.access(c, os.X_OK):
            return str(c)
    return None


def server_up(url: str = DEFAULT_URL) -> bool:
    try:
        with urllib.request.urlopen(url.rstrip("/") + "/api/tags", timeout=2):
            return True
    except OSError:
        return False


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url, timeout=60) as r, open(tmp, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done, last = 0, 0.0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if time.time() - last > 2:
                pct = f" ({100 * done // total}%)" if total else ""
                _say(f"    {done / 1e9:.2f} GB{pct}")
                last = time.time()
    tmp.replace(dest)


def _unzstd(src: Path, dest_dir: Path) -> None:
    if shutil.which("zstd"):
        p = subprocess.Popen(["zstd", "-dc", str(src)], stdout=subprocess.PIPE)
        with tarfile.open(fileobj=p.stdout, mode="r|") as t:
            t.extractall(dest_dir)
        p.wait()
        return
    try:
        import zstandard  # type: ignore
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "zstandard"], check=True)
        import zstandard  # type: ignore
    with open(src, "rb") as fh:
        reader = zstandard.ZstdDecompressor().stream_reader(fh)
        with tarfile.open(fileobj=reader, mode="r|") as t:
            t.extractall(dest_dir)


def install_ollama() -> str | None:
    system, machine = platform.system(), platform.machine().lower()
    arch = "arm64" if machine in ("arm64", "aarch64") else "amd64"
    HOME_DIR.mkdir(parents=True, exist_ok=True)
    try:
        if system == "Linux":
            _say("Downloading Ollama for Linux from GitHub (about 1.6 GB)...")
            archive = HOME_DIR / "ollama.tar.zst"
            _download(RELEASE + f"ollama-linux-{arch}.tar.zst", archive)
            _say("Unpacking...")
            _unzstd(archive, HOME_DIR)
            archive.unlink()
            for gpu in ("cuda_v12", "cuda_v13", "rocm"):          # keep only what CPU/Apple machines need when no GPU
                d = HOME_DIR / "lib" / "ollama" / gpu
                if d.exists() and not shutil.which("nvidia-smi") and not shutil.which("rocm-smi"):
                    shutil.rmtree(d, ignore_errors=True)
        elif system == "Darwin":
            _say("Downloading Ollama for macOS from GitHub...")
            archive = HOME_DIR / "ollama-darwin.tgz"
            _download(RELEASE + "ollama-darwin.tgz", archive)
            with tarfile.open(archive) as t:
                t.extractall(HOME_DIR)
            archive.unlink()
        elif system == "Windows":
            _say("Downloading Ollama for Windows from GitHub...")
            archive = HOME_DIR / "ollama-windows.zip"
            _download(RELEASE + f"ollama-windows-{arch}.zip", archive)
            with zipfile.ZipFile(archive) as z:
                z.extractall(HOME_DIR)
            archive.unlink()
        else:
            _say(f"Automatic install is not available for {system}; install Ollama from https://ollama.com.")
            return None
    except (OSError, subprocess.CalledProcessError, tarfile.TarError, zipfile.BadZipFile) as e:
        _say(f"Could not download Ollama automatically ({e}). Install it from https://ollama.com and run again.")
        return None
    for p in HOME_DIR.rglob("ollama*"):
        if p.is_file() and p.name in ("ollama", "ollama.exe"):
            p.chmod(p.stat().st_mode | 0o111)
            return str(p)
    return None


def start_server(exe: str, url: str = DEFAULT_URL) -> bool:
    if server_up(url):
        return True
    _say("Starting the Ollama server...")
    log = open(HOME_DIR / "serve.log", "ab") if HOME_DIR.exists() else subprocess.DEVNULL
    kw = {"start_new_session": True} if os.name != "nt" else {"creationflags": 0x00000008}   # detached
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.Popen([exe, "serve"], stdout=log, stderr=log, stdin=subprocess.DEVNULL, env=_env(), **kw)
    for _ in range(40):
        if server_up(url):
            return True
        time.sleep(0.5)
    return False


def has_model(exe: str, model: str) -> bool:
    out = subprocess.run([exe, "list"], capture_output=True, text=True, env=_env()).stdout
    name = model if ":" in model else model + ":latest"
    return any(line.split()[0] == name for line in out.splitlines()[1:] if line.strip())


def pull_model(exe: str, model: str) -> bool:
    _say(f"Downloading the AI model {model} (one time; about 4.7 GB for the default model)...")
    if subprocess.run([exe, "pull", model], env=_env()).returncode == 0:
        return True
    url = GGUF.get(model)
    if not url:
        return False
    _say("The Ollama registry is unreachable; downloading the same model from Hugging Face instead...")
    try:
        gguf = HOME_DIR / "downloads" / (model.replace(":", "-") + ".gguf")
        if not gguf.exists():
            _download(url, gguf)
        mf = gguf.with_suffix(".Modelfile")
        mf.write_text(f"FROM {gguf}\nPARAMETER num_ctx 8192\n")
        ok = subprocess.run([exe, "create", model, "-f", str(mf)], env=_env()).returncode == 0
        if ok:
            gguf.unlink(missing_ok=True)          # ollama has copied it into its model store
        return ok
    except OSError as e:
        _say(f"Download failed: {e}")
        return False


def ensure(model: str = DEFAULT_MODEL, url: str = DEFAULT_URL, install: bool = True) -> bool:
    """Make the local model ready; return True when it can be used."""
    if server_up(url) and (not find_ollama() or has_model(find_ollama(), model)):
        return True
    if url.rstrip("/") != DEFAULT_URL:
        return False                     # a custom server address is the user's to run; never start one there
    exe = find_ollama()
    if not exe:
        if not install:
            return False
        exe = install_ollama()
        if not exe:
            return False
    if not start_server(exe, url):
        _say(f"The Ollama server did not start; see {HOME_DIR / 'serve.log'}.")
        return False
    if not has_model(exe, model) and not pull_model(exe, model):
        return False
    _say(f"AI model ready: {model}")
    return True


def status(model: str = DEFAULT_MODEL, url: str = DEFAULT_URL) -> str:
    exe = find_ollama()
    if not exe:
        return "AI model: not installed (run: python -m actgen --setup-ai)"
    if not server_up(url):
        return f"AI model: Ollama installed at {exe}, server not running (it starts automatically when needed)"
    return (f"AI model: ready ({model})" if has_model(exe, model)
            else f"AI model: Ollama running, model {model} not downloaded yet (run: python -m actgen --setup-ai)")
