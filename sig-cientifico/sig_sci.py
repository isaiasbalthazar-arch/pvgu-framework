"""PVGU SIG — extensão operacional de perfil científico (Rota A do R7).

Derivada do SIG v0.10.1 RC congelado SEM alterá-lo: o arquivo congelado é
localizado, seu SHA-256 é conferido contra o pino homologado e só então ele
é importado. Âncora, Broker, permit assinado de uso único, Executor valida
compromisso+etiqueta antes do consumo, ledger/testemunha, máquina de estados
e preservação do resultado independente do conteúdo são os do congelado.

O que muda é apenas o perfil de execução que o sintético veda:
- mode = 'SCIENTIFIC' com campo adicional fechado `execution_profile`;
- worker científico com numpy do venv pinado (hashes conferidos);
- timeout/memória/resultado/saídas compatíveis com a caixa 256^3;
- preflight de memória/disco/ambiente ANTES do consumo do permit;
- isolamento reforçado do worker (processo próprio, grupo próprio,
  rlimits, ambiente mínimo, audit hook de rede/subprocesso/escrita);
- selagem independente das saídas pelo Executor antes do registro.

Limites honestos: NÃO é sandbox de SO (sem namespace/seccomp); o audit hook
é defesa em profundidade dentro do processo, não fronteira contra código
nativo malicioso. A garantia é a do SIG: código/dados ancorados por hash,
permit de uso único consumido antes do worker, resultado registrado pelo
Executor. Gate confirmatório segue BLOCKED até homologação delimitada de
Isaías e autorização R7 exclusiva da S01. Nenhuma custódia neste módulo.
"""
from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import os
import resource
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

FROZEN_SHA256 = "8a4f03c8fafd01fba80fb30339c3cbab5ee5adb60beff46a74a642252ad5288b"
_DEFAULT_FROZEN = (Path(__file__).resolve().parent.parent
                   / "pvgu-sre-operacional" / "integrity" / "PVGU_SIG_v101"
                   / "sig_v10_1.py")
WORKER_SCI = Path(__file__).resolve().with_name("worker_sci.py")


def _load_frozen():
    path = Path(os.environ.get("PVGU_SIG_FROZEN_PATH", _DEFAULT_FROZEN)).resolve()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != FROZEN_SHA256:
        raise RuntimeError(
            f"SIG congelado divergente do pino homologado: {digest} != {FROZEN_SHA256}")
    spec = importlib.util.spec_from_file_location("pvgu_sig_v10_1_frozen", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    module._frozen_path = path
    return module


base = _load_frozen()
SigBlocked = base.SigBlocked
require = base.require
canonical = base.canonical
sha = base.sha
digest = base.digest

PROFILE_NAME = "scientific-numpy-pinned"
PROFILE_FIELDS = {
    "profile", "executable_path", "executable_sha256", "numpy_version",
    "numpy_file_sha256", "worker_sha256", "extension_sha256",
    "frozen_sig_sha256", "flags", "threads",
    "timeout_seconds", "rss_limit_bytes", "address_space_limit_bytes",
    "min_available_memory_bytes", "result_limit_bytes",
    "output_limit_bytes", "output_dir",
}
# Tetos duros da extensão: âncora fora deles é recusada, mesmo assinada.
LIMITS = {
    "timeout_seconds": (60, 21600),                 # até 6 h (caixa+convergência)
    "rss_limit_bytes": (1 << 30, 6 << 30),          # pico estimado 4–4,5 GB
    "address_space_limit_bytes": (2 << 30, 16 << 30),
    "min_available_memory_bytes": (1 << 30, 7 << 30),
    "result_limit_bytes": (1 << 20, 16 << 20),
    "output_limit_bytes": (1 << 28, 2 << 30),       # ~420 MB caixa principal
    "threads": (1, 8),
}
FIELDS_SCI = base.FIELDS | {"execution_profile"}


def _strict_int(v):
    return type(v) is int  # bool é subclasse de int: recusado por construção


def validate_profile(p):
    require(isinstance(p, dict) and set(p) == PROFILE_FIELDS,
            "schema fechado do perfil científico")
    require(p["profile"] == PROFILE_NAME, "perfil científico desconhecido")
    require(p["frozen_sig_sha256"] == FROZEN_SHA256,
            "perfil não vinculado ao SIG congelado homologado")
    for k in ("executable_sha256", "numpy_file_sha256", "worker_sha256",
              "extension_sha256"):
        require(base.ishash(p[k]), "hash inválido no perfil: " + k)
    require(isinstance(p["executable_path"], str)
            and Path(p["executable_path"]).is_absolute(),
            "executável do perfil deve ser caminho absoluto")
    require(isinstance(p["output_dir"], str)
            and Path(p["output_dir"]).is_absolute(),
            "output_dir do perfil deve ser caminho absoluto")
    require(isinstance(p["numpy_version"], str) and bool(p["numpy_version"].strip()),
            "versão numpy vazia")
    require(p["flags"] == ["-I", "-B"], "flags do worker científico divergentes")
    for k, (lo, hi) in LIMITS.items():
        require(_strict_int(p[k]) and lo <= p[k] <= hi,
                f"limite fora do teto da extensão: {k}")
    require(p["min_available_memory_bytes"] <= p["rss_limit_bytes"] + (1 << 30),
            "preflight de memória incoerente com o limite de RSS")
    return copy.deepcopy(p)


def validate_anchor_sci(a):
    """Validação completa: sombra sintética no validador congelado (todas as
    garantias originais) + perfil científico fechado e atestado vinculado ao
    contexto científico integral desta âncora."""
    require(isinstance(a, dict) and set(a) == FIELDS_SCI,
            "schema fechado da âncora científica")
    require(a["mode"] == "SCIENTIFIC",
            "extensão científica exige mode=SCIENTIFIC (sintético é do congelado)")
    profile = validate_profile(a["execution_profile"])
    shadow = {k: copy.deepcopy(v) for k, v in a.items()
              if k != "execution_profile"}
    shadow["mode"] = "SYNTHETIC_ONLY"
    att = a["independence_attestation"]
    if att is not None:
        # Atestado é conferido contra o contexto integral CIENTÍFICO; a
        # sombra valida o restante sem atestado e com a classificação
        # não-atestada correspondente.
        require(isinstance(att, dict)
                and set(att) == {"statement_hash", "signature"}
                and base.ishash(att["statement_hash"]),
                "atestado de independência inválido")
        base.verify(a["authority_public_key"],
                    base.independence_attestation_message(a), att["signature"])
        require(a["dependency_classification"] == base.dependency_classification(
            a["data_by_seed"], a["semantic_hashes_by_seed"], True),
            "AC-26: classificação divergente do atestado")
        shadow["independence_attestation"] = None
        shadow["dependency_classification"] = base.dependency_classification(
            a["data_by_seed"], a["semantic_hashes_by_seed"], False)
    base.validate_anchor(shadow)
    out = copy.deepcopy(a)
    out["execution_profile"] = profile
    return out


def environment_sci(profile):
    """Ambiente científico ancorável: qualquer troca de executável, numpy,
    worker, extensão ou limite muda o environment_hash e exige nova âncora."""
    return {
        "profile": PROFILE_NAME,
        "python_executable": profile["executable_path"],
        "executable_sha256": profile["executable_sha256"],
        "numpy_version": profile["numpy_version"],
        "numpy_file_sha256": profile["numpy_file_sha256"],
        "worker_sha256": profile["worker_sha256"],
        "extension_sha256": profile["extension_sha256"],
        "frozen_sig_sha256": FROZEN_SHA256,
        "flags": ["-I", "-B"],
        "threads": profile["threads"],
        "limits": {k: profile[k] for k in LIMITS if k != "threads"},
        "output_dir": profile["output_dir"],
    }


def profile_from_environment(executable_path, output_dir, **overrides):
    """Monta o perfil a partir do venv pinado real (hashes medidos, nunca
    declarados de memória). Overrides só dentro dos tetos de LIMITS."""
    # NÃO resolver symlink: o executável do venv pinado é symlink para o
    # python do sistema e resolvê-lo perde o pyvenv.cfg (numpy errado).
    exe = Path(executable_path).absolute()
    probe = subprocess.run(
        [str(exe), "-I", "-B", "-c",
         "import numpy,sys;print(numpy.__version__);print(numpy.__file__)"],
        capture_output=True, text=True, timeout=120, check=True)
    numpy_version, numpy_file = probe.stdout.strip().splitlines()
    profile = {
        "profile": PROFILE_NAME,
        "executable_path": str(exe),
        "executable_sha256": sha(exe.read_bytes()),
        "numpy_version": numpy_version,
        "numpy_file_sha256": sha(Path(numpy_file).read_bytes()),
        "worker_sha256": sha(WORKER_SCI.read_bytes()),
        "extension_sha256": sha(Path(__file__).resolve().read_bytes()),
        "frozen_sig_sha256": FROZEN_SHA256,
        "flags": ["-I", "-B"],
        "threads": 4,
        "timeout_seconds": 21600,
        "rss_limit_bytes": 6 << 30,
        "address_space_limit_bytes": 16 << 30,
        "min_available_memory_bytes": 5 << 30,
        "result_limit_bytes": 16 << 20,
        "output_limit_bytes": 2 << 30,
        "output_dir": str(Path(output_dir).resolve()),
    }
    profile.update(overrides)
    return validate_profile(profile)


class StoreSci(base.Store):
    """Store do congelado com validação de âncora científica. Ledger,
    testemunha, intenções bloqueantes e recuperação: herdados intactos."""

    def __init__(self, anchor, pinned_hash, ledger_dir, witness_dir):
        self.anchor = validate_anchor_sci(anchor)
        self.root = pinned_hash
        require(digest(self.anchor) == pinned_hash,
                "âncora divergente da raiz fixada")
        self.ld = Path(ledger_dir).resolve()
        self.wd = Path(witness_dir).resolve()
        require(self.ld != self.wd and self.ld not in self.wd.parents
                and self.wd not in self.ld.parents,
                "ledger e testemunha devem ser separados")
        self.lp = self.ld / "events.json"
        self.wp = self.wd / "witness.json"
        self.lock = self.wd / "lock"
        self.fail_stage = None
        key = (str(self.ld), str(self.wd), self.root)
        with base.Store._REGISTRY_LOCK:
            self._latch = base.Store._SHARED_LATCHES.setdefault(key, {"intents": []})


class BrokerSci(base.Broker):
    """Broker do congelado. O permit assinado já vincula root (âncora com
    perfil), environment_hash científico, código, dados e compromissos."""

    def issue(self, *args, scientific_authorized=False, **kwargs):
        require(scientific_authorized is True,
                "geração científica não solicitada explicitamente")
        return super().issue(*args, **kwargs)


def _mem_available_bytes():
    for line in Path("/proc/meminfo").read_text().splitlines():
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) * 1024
    return 0


def _rss_bytes(pid):
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) * 1024
    except OSError:
        return 0
    return 0


class ExecutorSci:
    def __init__(self, broker, executor_id, snapshot_root, *, pinned_hash):
        self.broker = broker
        self.id = executor_id
        self.base = Path(snapshot_root).resolve()
        self.root = pinned_hash
        require(self.root == broker.store.root
                and self.id in broker.anchor["executor_ids"],
                "raiz/executor divergente")
        self.profile = validate_profile(broker.anchor["execution_profile"])

    # -- preflight: falha aqui NÃO consome o permit -------------------------
    def preflight(self, data_artifacts):
        p = self.profile
        exe = Path(p["executable_path"])
        require(exe.is_file() and sha(exe.read_bytes()) == p["executable_sha256"],
                "executável divergente do perfil ancorado")
        require(sha(WORKER_SCI.read_bytes()) == p["worker_sha256"],
                "worker científico divergente do perfil ancorado")
        require(sha(Path(__file__).resolve().read_bytes()) == p["extension_sha256"],
                "extensão divergente do perfil ancorado")
        probe = subprocess.run(
            [str(exe), "-I", "-B", "-c",
             "import numpy;print(numpy.__version__);print(numpy.__file__)"],
            capture_output=True, text=True, timeout=120)
        require(probe.returncode == 0, "numpy do venv pinado não importa")
        version, numpy_file = probe.stdout.strip().splitlines()
        require(version == p["numpy_version"]
                and sha(Path(numpy_file).read_bytes()) == p["numpy_file_sha256"],
                "numpy divergente do perfil ancorado")
        require(_mem_available_bytes() >= p["min_available_memory_bytes"],
                "preflight: memória disponível insuficiente para a caixa "
                "(permit não consumido; aguardar janela sem trabalho pesado)")
        outdir = Path(p["output_dir"])
        require(not outdir.exists() or (outdir.is_dir() and not any(outdir.iterdir())),
                "preflight: output_dir já contém arquivos (geração única)")
        anchor_dir = outdir if outdir.exists() else outdir.parent
        require(anchor_dir.is_dir(), "preflight: diretório pai das saídas ausente")
        free = shutil.disk_usage(anchor_dir).free
        require(free >= p["output_limit_bytes"] + (1 << 30),
                "preflight: disco livre insuficiente para as saídas seladas")
        # outdir declarado no artefato de dados deve ser exatamente o do perfil
        cfg = json.loads(Path(data_artifacts["input.json"]).read_bytes())
        require(cfg.get("outdir") == p["output_dir"],
                "outdir do artefato de dados divergente do perfil ancorado")
        return {"mem_available_bytes": _mem_available_bytes(),
                "disk_free_bytes": free, "numpy_version": version}

    def _copy(self, root, files, manifest):
        base.names(manifest)
        require(set(files) == set(manifest), "arquivos divergentes")
        result = {}
        for n, h in manifest.items():
            data = Path(files[n]).read_bytes()
            require(sha(data) == h, "bytes divergentes: " + n)
            dest = root / n
            dest.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            with dest.open("xb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            dest.chmod(0o400)
            result[n] = str(dest)
        return result

    def _seal_outputs(self, result):
        """Selagem independente pelo Executor: manifesto do entrypoint e
        cada arquivo de saída conferidos por hash e somados contra o teto."""
        p = self.profile
        outdir = Path(p["output_dir"])
        manifest_hash = result.get("sealed_manifest_sha256")
        files = result.get("output_files")
        require(base.ishash(manifest_hash) and isinstance(files, list) and files,
                "resultado sem manifesto de selagem/arquivos de saída")
        manifest_path = outdir / "manifesto-selagem-r7.json"
        require(manifest_path.is_file()
                and sha(manifest_path.read_bytes()) == manifest_hash,
                "manifesto de selagem divergente do resultado")
        sealed = {}
        total = manifest_path.stat().st_size
        for name in files:
            require(isinstance(name, str) and "/" not in name
                    and name not in (".", ".."),
                    "nome de saída não canônico")
            path = outdir / name
            require(path.is_file() and not path.is_symlink(),
                    "saída ausente ou symlink: " + name)
            total += path.stat().st_size
            sealed[name] = sha(path.read_bytes())
        require(total <= p["output_limit_bytes"],
                "saídas seladas excedem o teto do perfil")
        return {"sealed_manifest_sha256": manifest_hash,
                "output_hashes": sealed, "output_total_bytes": total}

    def run(self, permit, artifacts, data_artifacts, *, seed, nonce, timeout=None):
        b = self.broker
        a = b.anchor
        st = b.store
        p = self.profile
        require(timeout is None or timeout == p["timeout_seconds"],
                "timeout divergente do perfil ancorado")
        require(digest(a) == self.root
                and digest(environment_sci(p)) == a["environment_hash"],
                "raiz/ambiente científico divergente")
        require(isinstance(seed, str) and isinstance(nonce, str)
                and len(seed) >= 32 and nonce,
                "semente/nonce inválidos")
        with st.locked():
            e, w = st.load()
            b._check(e, permit, self.id)
            sid = permit["seed_id"]
            require(base.seed_commitment(seed, nonce)
                    == a["commitments"][sid]["commitment"],
                    "compromisso divergente")
            require(base.seed_uniqueness_tag(seed)
                    == a["commitments"][sid]["uniqueness_tag"],
                    "C01: etiqueta de unicidade divergente")
            pre = self.preflight(data_artifacts)  # antes do consumo
            self.base.mkdir(parents=True, exist_ok=True, mode=0o700)
            snap = Path(tempfile.mkdtemp(prefix=permit["permit_id"] + "-",
                                         dir=self.base))
            snap.chmod(0o700)
            code = self._copy(snap / "code", artifacts, permit["code_hashes"])
            data = self._copy(snap / "data", data_artifacts, permit["data_hashes"])
            for n, path in data.items():
                require(base.semantic_digest(Path(path).read_bytes())
                        == a["semantic_hashes_by_seed"][sid][n],
                        "AC-26: digest semântico divergente: " + n)
            for paths, manifest in ((code, permit["code_hashes"]),
                                    (data, permit["data_hashes"])):
                require(all(sha(Path(paths[k]).read_bytes()) == v
                            for k, v in manifest.items()),
                        "snapshot divergente")
            try:
                tree = ast.parse(Path(code[permit["entrypoint"]["artifact"]]).read_bytes())
                require(any(isinstance(n, ast.FunctionDef)
                            and n.name == permit["entrypoint"]["function"]
                            for n in tree.body), "entrypoint ausente")
            except SyntaxError:
                raise SigBlocked("entrypoint sintaticamente inválido") from None
            b._check(e, permit, self.id)
            e = st.commit(e, w, "consumed",
                          {"permit_id": permit["permit_id"], "seed_id": sid,
                           "to": "VALIDATION_RUNNING" if sid == "S01"
                           else "CONFIRMATORY_RUNNING",
                           "snapshot": str(snap),
                           "profile": PROFILE_NAME,
                           "environment_hash": a["environment_hash"],
                           "preflight": pre})
            e, w = st.load()
            started = time.monotonic()
            try:
                result, peak_rss = self._spawn_worker(
                    snap, code, data, permit, seed)
                encoded = canonical(result)
                require(len(encoded) <= p["result_limit_bytes"],
                        "resultado excede limite científico")
                require(isinstance(result, dict)
                        and result.get("outcome") in base.OUTCOMES,
                        "resultado sem classe válida")
                require(seed.encode() not in encoded
                        and nonce.encode() not in encoded,
                        "resultado contém segredo literal")
                for paths, manifest in ((code, permit["code_hashes"]),
                                        (data, permit["data_hashes"])):
                    require(all(sha(Path(paths[k]).read_bytes()) == v
                                for k, v in manifest.items()),
                            "snapshot alterado durante execução")
                sealing = self._seal_outputs(result)
            except BaseException:
                st.commit(e, w, "interrupted",
                          {"seed_id": sid, "permit_id": permit["permit_id"],
                           "reason": "worker científico interrompido ou "
                                     "resultado/selagem inválidos",
                           "snapshot": str(snap)})
                raise SigBlocked(
                    "execução interrompida; semente não reutilizável") from None
            record = {"seed_id": sid, "permit_id": permit["permit_id"],
                      "outcome": result["outcome"], "result": result,
                      "result_hash": sha(encoded), "snapshot": str(snap),
                      "dependency": copy.deepcopy(permit.get("dependency")),
                      "replication_claim": permit.get("replication_claim"),
                      "independent_units_declared":
                          permit.get("independent_units_declared"),
                      "profile": PROFILE_NAME,
                      "environment_hash": a["environment_hash"],
                      "sealing": sealing,
                      "duration_seconds": round(time.monotonic() - started, 3),
                      "peak_rss_bytes": peak_rss}
            try:
                base.atomic(snap / "result.json", record)
            except OSError:
                raise SigBlocked(
                    "resultado não persistido; consumo permanece irreversível"
                ) from None
            st.commit(e, w, "result", record)
            return result

    def _spawn_worker(self, snap, code, data, permit, seed):
        p = self.profile
        tmp = snap / "tmp"
        tmp.mkdir(mode=0o700)
        inp = {"code": code, "data": data,
               "code_hashes": permit["code_hashes"],
               "data_hashes": permit["data_hashes"],
               "entrypoint": permit["entrypoint"], "seed": seed,
               "output_dir": p["output_dir"],
               "snapshot_dir": str(snap),
               "executable_path": p["executable_path"]}
        env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8",
               "HOME": str(snap), "TMPDIR": str(tmp),
               "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1",
               "OMP_NUM_THREADS": str(p["threads"]),
               "OPENBLAS_NUM_THREADS": str(p["threads"]),
               "MKL_NUM_THREADS": str(p["threads"]),
               "NUMEXPR_NUM_THREADS": str(p["threads"])}
        stderr_path = snap / "worker-stderr.log"

        def limits():
            os.setsid()
            os.umask(0o077)
            resource.setrlimit(resource.RLIMIT_AS,
                               (p["address_space_limit_bytes"],) * 2)
            resource.setrlimit(resource.RLIMIT_CPU,
                               (p["timeout_seconds"] + 600,) * 2)
            resource.setrlimit(resource.RLIMIT_FSIZE,
                               (p["output_limit_bytes"],) * 2)
            resource.setrlimit(resource.RLIMIT_NOFILE, (1024, 1024))
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

        with stderr_path.open("xb") as stderr:
            proc = subprocess.Popen(
                [p["executable_path"], "-I", "-B", str(WORKER_SCI)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=stderr, cwd=snap, env=env, preexec_fn=limits)
            peak = 0
            deadline = time.monotonic() + p["timeout_seconds"]
            try:
                proc.stdin.write(canonical(inp))
                proc.stdin.close()
                chunks = []
                os.set_blocking(proc.stdout.fileno(), False)
                while True:
                    chunk = proc.stdout.read()
                    if chunk:
                        chunks.append(chunk)
                        if sum(len(c) for c in chunks) > p["result_limit_bytes"]:
                            raise SigBlocked("stdout do worker excede o teto")
                    peak = max(peak, _rss_bytes(proc.pid))
                    if peak > p["rss_limit_bytes"]:
                        raise SigBlocked("RSS do worker excedeu o teto do perfil")
                    if proc.poll() is not None:
                        rest = proc.stdout.read()
                        if rest:
                            chunks.append(rest)
                        break
                    if time.monotonic() > deadline:
                        raise SigBlocked("timeout científico excedido")
                    time.sleep(0.2)
            except BaseException:
                try:
                    os.killpg(proc.pid, signal.SIGTERM)
                    proc.wait(timeout=30)
                except Exception:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except Exception:
                        pass
                    proc.wait()
                raise
            require(proc.returncode == 0,
                    f"worker científico falhou (rc={proc.returncode}); "
                    f"stderr em {stderr_path}")
            return json.loads(b"".join(chunks)), peak
