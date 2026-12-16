"""Testes adversariais descartáveis da extensão SIG científica (Rota A).
Nenhuma semente real, nenhuma custódia, nenhuma caixa S01: chaves, sementes,
código e dados são sintéticos e vivem em diretórios temporários.
A medição de memória disponível é substituída no harness (a VM de teste pode
estar sob carga); o preflight de produção mede /proc/meminfo de verdade.
"""
import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import sig_sci as sci  # noqa: E402

base = sci.base
sci._mem_available_bytes = lambda: 8 << 30  # harness descartável

VENV_PY = (Path(__file__).resolve().parent.parent.parent
           / "pvgu-sre-p01p05" / ".venv-pinned" / "bin" / "python")
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # noqa: E402

GOOD = '''
import hashlib, json, pathlib
import numpy as np
def run(snapshot, seed):
    cfg = json.loads(pathlib.Path(snapshot["data"]["input.json"]).read_text())
    out = pathlib.Path(cfg["outdir"]); out.mkdir(parents=True, exist_ok=True)
    arr = np.arange(1024, dtype=np.float32).reshape(32, 32)
    (out / "delta.bin").write_bytes(arr.tobytes())
    manifest = {"fields": {"z0": {"delta": {"file": "delta.bin"}}},
                "sum": float(arr.sum())}
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    (out / "manifesto-selagem-r7.json").write_bytes(raw)
    return {"outcome": "completed", "unit": cfg["unit"],
            "sealed_manifest_sha256": hashlib.sha256(raw).hexdigest(),
            "output_files": ["delta.bin"], "numpy_sum": float(arr.sum())}
'''

PASSED = []
def check(name, fn):
    fn()
    PASSED.append(name)
    print("OK", name)

def expect_blocked(fn):
    try:
        fn()
    except (sci.SigBlocked, PermissionError, ValueError):
        return
    raise AssertionError("deveria ter bloqueado")

def make_env(tmp, entry_src=GOOD, profile_over=None, attested=False):
    tmp = Path(tmp)
    outdir = tmp / "saidas-S01"
    profile = sci.profile_from_environment(VENV_PY, outdir,
                                           **(profile_over or {}))
    authority = Ed25519PrivateKey.generate()
    issuer = Ed25519PrivateKey.generate()
    seeds = {sid: f"descartavel-{sid}-" + "x" * 40 for sid in base.ROLES}
    nonces = {sid: f"nonce-descartavel-{sid}" for sid in base.ROLES}
    commitments = {sid: {"role": role,
                         "commitment": base.seed_commitment(seeds[sid], nonces[sid]),
                         "uniqueness_tag": base.seed_uniqueness_tag(seeds[sid])}
                   for sid, role in base.ROLES.items()}
    code_dir = tmp / "code"; code_dir.mkdir()
    (code_dir / "entry.py").write_text(entry_src)
    code_hashes = {"entry.py": sci.sha(entry_src.encode())}
    data_by_seed, data_files = {}, {}
    for sid in base.ROLES:
        content = json.dumps({"unit": sid, "outdir": str(outdir)},
                             sort_keys=True).encode()
        f = tmp / f"input-{sid}.json"; f.write_bytes(content)
        data_files[sid] = {"input.json": str(f)}
        data_by_seed[sid] = {"input.json": sci.sha(content)}
    semantic = {sid: {"input.json": base.semantic_digest(
        Path(data_files[sid]["input.json"]).read_bytes())} for sid in base.ROLES}
    anchor = {
        "protocol_id": "PVGU-CPC05A1-R5", "protocol_version": "R5",
        "anchor_version": "sci-teste-descartavel", "created_at": "2026-12-16",
        "authority": "teste descartavel", "ledger_id": "ledger-descartavel",
        "criteria_hash": sci.sha(b"criterios"), "protocol_doc_hash": sci.sha(b"doc"),
        "commitments_hash": sci.digest(commitments), "commitments": commitments,
        "code_hashes": code_hashes,
        "environment_hash": sci.digest(sci.environment_sci(profile)),
        "observable": {"symbol": "M_L", "frame": "lagrangian",
                       "pairing": "particle_ids", "scales": [8.0, 16.0],
                       "epochs": [1.0, 0.5, 0.0], "smoothing": "gaussian",
                       "nyquist": "zeroed"},
        "required_identities": {"MC-15": 1e-6, "MC-16": 1e-6},
        "allowed_phases": ["preregistration", "validation", "confirmatory", "review"],
        "counts": {"validation": 1, "confirmatory": 3},
        "alert_rules": {"max_level": 4, "corroboration_required_from": 3},
        "permit_policy": {"max_validity_seconds": 86400, "single_use": True,
                          "revoke_on_incident": True},
        "epoch_initial": 1, "executor_ids": ["exec-sci-1"],
        "entrypoint": {"artifact": "entry.py", "function": "run"},
        "data_by_seed": data_by_seed, "semantic_hashes_by_seed": semantic,
        "dependency_classification": base.dependency_classification(
            data_by_seed, semantic, attested),
        "independence_attestation": None,
        "issuer_public_key": base.public(issuer),
        "authority_public_key": base.public(authority),
        "mode": "SCIENTIFIC", "execution_profile": profile,
    }
    if attested:
        anchor["independence_attestation"] = {
            "statement_hash": sci.sha(b"atestado-descartavel"), "signature": ""}
        anchor["independence_attestation"]["signature"] = base.sign(
            authority, base.independence_attestation_message(anchor))
    root = sci.digest(sci.validate_anchor_sci(anchor))
    ledger, witness = tmp / "ledger", tmp / "witness"
    store = sci.StoreSci(anchor, root, ledger, witness)
    store.initialize(base.sign(authority, {
        "action": "initialize", "root": root, "ledger_id": anchor["ledger_id"],
        "ledger_dir": str(ledger.resolve()), "witness_dir": str(witness.resolve())}))
    broker = sci.BrokerSci(store, issuer)
    for action in ("preregister", "authorize_validation"):
        msg = broker.challenge(action, "teste descartavel")
        broker.administrative(action, base.sign(authority, msg), "teste descartavel")
    executor = sci.ExecutorSci(broker, "exec-sci-1", tmp / "snapshots",
                               pinned_hash=root)
    return locals()

def issue(env, sid="S01"):
    a = env["broker"].anchor
    return env["broker"].issue(
        sid, "exec-sci-1", commitments_hash=a["commitments_hash"],
        code_hashes=a["code_hashes"], data_hashes=a["data_by_seed"][sid],
        generation_authorized=True, scientific_authorized=True)

def run_s01(env, permit, seed=None, nonce=None):
    return env["executor"].run(
        permit, {"entry.py": str(env["code_dir"] / "entry.py")},
        env["data_files"]["S01"],
        seed=seed or env["seeds"]["S01"], nonce=nonce or env["nonces"]["S01"])

def t_profile_bounds():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp)
        a = copy.deepcopy(env["anchor"])
        for mutate in (
                lambda x: x.update(mode="SYNTHETIC_ONLY"),
                lambda x: x["execution_profile"].update(timeout_seconds=999999),
                lambda x: x["execution_profile"].update(threads=True),
                lambda x: x["execution_profile"].update(rss_limit_bytes=99 << 30),
                lambda x: x["execution_profile"].update(
                    frozen_sig_sha256="0" * 64),
                lambda x: x.update(campo_extra=1),
                lambda x: x["execution_profile"].update(flags=["-I", "-S", "-B"]),
        ):
            bad = copy.deepcopy(a); mutate(bad)
            expect_blocked(lambda bad=bad: sci.validate_anchor_sci(bad))

def t_full_flow_and_single_use():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp)
        # emissão sem autorização científica explícita é recusada
        a = env["broker"].anchor
        expect_blocked(lambda: env["broker"].issue(
            "S01", "exec-sci-1", commitments_hash=a["commitments_hash"],
            code_hashes=a["code_hashes"], data_hashes=a["data_by_seed"]["S01"],
            generation_authorized=True))
        permit = issue(env)
        result = run_s01(env, permit)
        assert result["outcome"] == "completed" and result["numpy_sum"] > 0
        status = env["broker"].status()
        assert status["seeds"]["S01"] == "completed"
        events = env["store"].events()
        record = [e for e in events if e["type"] == "result"][0]["payload"]
        assert record["sealing"]["output_hashes"]["delta.bin"]
        assert record["profile"] == sci.PROFILE_NAME
        # permit de uso único: reuso bloqueado; S02 bloqueada nesta fase
        expect_blocked(lambda: run_s01(env, permit))
        expect_blocked(lambda: issue(env, "S02"))

def t_wrong_seed_no_consumption():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp)
        permit = issue(env)
        expect_blocked(lambda: run_s01(env, permit, seed="errada-" + "y" * 40))
        expect_blocked(lambda: run_s01(env, permit, nonce="nonce-errado"))
        assert env["broker"].status()["seeds"] == {}
        assert run_s01(env, permit)["outcome"] == "completed"

def t_preflight_memory_no_consumption():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp)
        permit = issue(env)
        original = sci._mem_available_bytes
        sci._mem_available_bytes = lambda: 1 << 20
        try:
            expect_blocked(lambda: run_s01(env, permit))
        finally:
            sci._mem_available_bytes = original
        assert env["broker"].status()["seeds"] == {}

def t_worker_isolation():
    evil_variants = [
        "import socket\ndef run(s, seed):\n socket.create_connection(('127.0.0.1', 9))\n",
        "import subprocess\ndef run(s, seed):\n subprocess.run(['true'])\n",
        "import pathlib\ndef run(s, seed):\n pathlib.Path('/tmp/fuga-sig-sci').write_text('x')\n",
        "def run(s, seed):\n return {'outcome': 'completed', 'leak': seed}\n",
    ]
    for src in evil_variants:
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            env = make_env(tmp, entry_src=src)
            permit = issue(env)
            expect_blocked(lambda: run_s01(env, permit))
            assert env["broker"].status()["seeds"]["S01"] == "interrupted"
            expect_blocked(lambda: run_s01(env, permit))  # não reutilizável

def t_sealing_tamper():
    src = GOOD.replace('hashlib.sha256(raw).hexdigest()', '"0" * 64')
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp, entry_src=src)
        permit = issue(env)
        expect_blocked(lambda: run_s01(env, permit))
        assert env["broker"].status()["seeds"]["S01"] == "interrupted"

def t_timeout_and_rss_enforcement():
    sleepy = "import time\ndef run(s, seed):\n time.sleep(30)\n"
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp, entry_src=sleepy)
        # timeout divergente do perfil ancorado: recusado ANTES do consumo
        permit = issue(env)
        expect_blocked(lambda: env["executor"].run(
            permit, {"entry.py": str(env["code_dir"] / "entry.py")},
            env["data_files"]["S01"], seed=env["seeds"]["S01"],
            nonce=env["nonces"]["S01"], timeout=2))
        assert env["broker"].status()["seeds"] == {}
        # mecanismo de timeout do spawn, exercitado diretamente (descartável)
        ex = env["executor"]
        ex.profile = {**ex.profile, "timeout_seconds": 2}
        snap = Path(tmp) / "snap-timeout"; snap.mkdir()
        code = {"entry.py": str(env["code_dir"] / "entry.py")}
        expect_blocked(lambda: ex._spawn_worker(
            snap, code, env["data_files"]["S01"],
            {"code_hashes": {"entry.py": sci.sha(sleepy.encode())},
             "data_hashes": env["anchor"]["data_by_seed"]["S01"],
             "entrypoint": {"artifact": "entry.py", "function": "run"}},
            env["seeds"]["S01"]))

def t_attestation_context():
    with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
        env = make_env(tmp, attested=True)
        sci.validate_anchor_sci(env["anchor"])
        bad = copy.deepcopy(env["anchor"])
        bad["criteria_hash"] = sci.sha(b"outro-criterio")
        expect_blocked(lambda: sci.validate_anchor_sci(bad))

def t_venv_pin_not_resolved():
    profile = sci.profile_from_environment(VENV_PY, "/tmp/saidas-descartavel")
    assert ".venv-pinned" in profile["executable_path"]
    assert profile["numpy_version"] == "2.3.5", profile["numpy_version"]

def t_frozen_pin():
    path = sci.base._frozen_path
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sci.FROZEN_SHA256

if __name__ == "__main__":
    for name, fn in sorted({k: v for k, v in globals().items()
                            if k.startswith("t_")}.items()):
        check(name, fn)
    print(f"\n{len(PASSED)}/{len(PASSED)} testes adversariais descartáveis OK")
