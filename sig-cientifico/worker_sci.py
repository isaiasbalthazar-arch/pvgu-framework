"""Worker científico PVGU SIG (Rota A) — subprocesso com numpy pinado.

NÃO é sandbox de SO. Defesa em profundidade dentro do processo:
- snapshot de código/dados conferido por hash antes de importar;
- audit hook bloqueia rede (socket), subprocesso/exec/spawn e escrita fora
  do output_dir ancorado e do tmp do snapshot; leitura restrita ao snapshot,
  ao venv pinado e a caminhos de sistema somente-leitura;
- stdout do entrypoint desviado para arquivo no snapshot (stdout do worker
  carrega só o resultado JSON).
A fronteira de garantia continua sendo a do SIG: artefatos ancorados por
hash + permit de uso único consumido antes deste processo existir.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import sys

_READ_ROOTS = []
_WRITE_ROOTS = []


def _under(path, roots):
    try:
        p = pathlib.Path(path).resolve()
    except Exception:
        return False
    return any(p == r or r in p.parents for r in roots)


def _audit(event, args):
    if event.startswith(("socket.", "subprocess.", "os.exec", "os.spawn",
                         "os.system", "os.fork", "pty.")):
        raise PermissionError(f"worker científico: evento vedado {event}")
    if event == "open":
        path, mode, flags = args[0], args[1], args[2]
        if path is None:
            return
        writing = (mode and any(c in mode for c in "wax+")) or (
            flags is not None and flags & 0o3)  # O_WRONLY/O_RDWR
        if writing:
            if not _under(path, _WRITE_ROOTS):
                raise PermissionError(
                    f"worker científico: escrita fora do output ancorado: {path}")
        elif not _under(path, _READ_ROOTS + _WRITE_ROOTS):
            raise PermissionError(
                f"worker científico: leitura fora do snapshot/venv: {path}")


def main():
    p = json.load(sys.stdin)
    snap = pathlib.Path(p["snapshot_dir"]).resolve()
    outdir = pathlib.Path(p["output_dir"]).resolve()
    exe = pathlib.Path(p["executable_path"]).absolute()  # venv: não resolver symlink
    venv_root = exe.parent.parent
    _WRITE_ROOTS.extend([outdir, snap / "tmp", snap / "worker-stdout.log"])
    _READ_ROOTS.extend([snap, venv_root, pathlib.Path("/usr"),
                        pathlib.Path("/etc"), pathlib.Path("/proc"),
                        pathlib.Path("/sys"), pathlib.Path("/dev")])
    for group in ("code", "data"):
        for name, path in p[group].items():
            if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() \
                    != p[group + "_hashes"][name]:
                raise ValueError("snapshot divergente: " + name)
    ep = p["entrypoint"]
    artifact = pathlib.Path(p["code"][ep["artifact"]])
    if hashlib.sha256(artifact.read_bytes()).hexdigest() \
            != p["code_hashes"][ep["artifact"]]:
        raise ValueError("entrypoint divergente")
    sys.addaudithook(_audit)
    code_dir = str(artifact.parent)
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)
    spec = importlib.util.spec_from_file_location("pvgu_frozen_scientific",
                                                  artifact)
    module = importlib.util.module_from_spec(spec)
    log_path = snap / "worker-stdout.log"
    with log_path.open("w", encoding="utf-8") as log:
        with contextlib.redirect_stdout(log):
            spec.loader.exec_module(module)
            result = getattr(module, ep["function"])(
                {"code": p["code"], "data": p["data"]}, p["seed"])
    sys.stdout.write(json.dumps(result, sort_keys=True, allow_nan=False,
                                separators=(",", ":")))


if __name__ == "__main__":
    main()
