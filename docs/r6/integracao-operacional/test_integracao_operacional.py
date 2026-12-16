#!/usr/bin/env python3
"""Integração operacional adaptador SIG R6 v2 — cadeia completa descartável.

Usa o SIG v0.10.1 RC congelado real (sig_v10_1.py, sem alteração), a
custódia/público R6 v2 gerados só em memória (descartáveis) e o entrypoint
adapter descartável. Nenhuma semente real, nenhum arquivo de custódia.

Verifica:
1. Executor valida compromisso+etiqueta SIG da unidade autorizada;
   master/nonce errados bloqueiam ANTES do consumo (semente reutilizável
   só no sentido de não consumida; permit segue issued).
2. Compromisso R6 da unidade confere contra a custódia descartável e a
   semente numérica deriva do master pelo algoritmo congelado.
3. A simulação usa efetivamente a semente numérica derivada
   (digest confere com cálculo independente; master diverso => digest diverso).
4. Extração da custódia acessa só a unidade autorizada (mapping rastreado);
   o worker recebe só master da unidade (resultado sem segredos literais).
5. Unidade não autorizada (S02 antes da aprovação da validação) bloqueia.
6. Resultado preservado no ledger/result.json para todos os outcomes
   (positive/negative/null/completed), independente do conteúdo.
"""
import copy
import hashlib
import json
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path

HERE = Path(__file__).resolve().parent
R6 = HERE.parent
FILES = R6.parent
sys.path.insert(0, str(R6))
sys.path.insert(0, str(FILES / "pvgu-sig"))

import gerar_compromissos_r6_v2 as gen  # noqa: E402
import verificar_compromissos_r6_v2 as ver  # noqa: E402
import entrypoint_adapter_descartavel as ep  # noqa: E402
from sig_v10_1 import (  # noqa: E402
    Broker, Ed25519PrivateKey, Executor, ROLES, SigBlocked, Store,
    dependency_classification, digest, environment, public, semantic_digest,
    sha, sign,
)

RESULTS = []


def check(name, cond):
    RESULTS.append((name, bool(cond)))
    print(("PASS" if cond else "FAIL"), name)
    if not cond:
        raise AssertionError(name)


class TrackedSeeds(Mapping):
    """Custódia rastreada: registra quais unidades foram acessadas."""

    def __init__(self, seeds):
        self._seeds = seeds
        self.accessed = []

    def __getitem__(self, sid):
        self.accessed.append(sid)
        return self._seeds[sid]

    def __iter__(self):
        return iter(self._seeds)

    def __len__(self):
        return len(self._seeds)


def extract_authorized(tracked, sid):
    """Único ponto de extração operacional: só a unidade autorizada."""
    entry = tracked[sid]
    return entry["master_hex"], entry["sig_nonce_hex"]


def build(root, data, outcomes):
    """Âncora SIG descartável com compromissos vindos do público R6 v2."""
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    pub = gen.public_doc(data)
    ver.validate_public(pub, {sid: {k: data[sid][k] for k in
                                    ("seed", "nonce_hex", "master_hex", "sig_nonce_hex")}
                              for sid in ROLES})
    commitments = pub["sig_adapter"]["commitments"]
    code_src = HERE / "entrypoint_adapter_descartavel.py"
    gen_file = root / "generator.py"
    gen_file.write_bytes(code_src.read_bytes())
    files, manifests, semantic = {}, {}, {}
    for sid in ROLES:
        p = root / f"{sid}.json"
        p.write_text(json.dumps({"unit": sid, "outcome": outcomes[sid],
                                 "synthetic": True}))
        files[sid] = {"input.json": p}
        manifests[sid] = {"input.json": sha(p.read_bytes())}
        semantic[sid] = {"input.json": semantic_digest(p.read_bytes())}
    auth, issuer = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    anchor = {
        "protocol_id": "CPC-05A.1-R6-ADAPTER-SYNTHETIC", "protocol_version": "r6v2",
        "anchor_version": "0.10.1", "created_at": "synthetic",
        "authority": "synthetic authority", "criteria_hash": sha(b"synthetic criteria"),
        "protocol_doc_hash": sha(b"synthetic protocol"),
        "commitments_hash": digest(commitments), "commitments": commitments,
        "code_hashes": {"generator.py": sha(gen_file.read_bytes())},
        "environment_hash": digest(environment()),
        "observable": {"symbol": "M_L", "frame": "lagrangian", "pairing": "particle_ids",
                       "scales": [8, 16], "epochs": [49, 0], "smoothing": "gaussian",
                       "nyquist": "symmetric-removal"},
        "required_identities": {"MC-15": 1e-12, "MC-16": 1e-12},
        "allowed_phases": ["preregistration", "validation", "confirmatory", "review"],
        "counts": {"validation": 1, "confirmatory": 3},
        "alert_rules": {"max_level": 4, "corroboration_required_from": 3},
        "ledger_id": "synthetic-" + hashlib.sha256(str(root).encode()).hexdigest()[:24],
        "issuer_public_key": public(issuer), "authority_public_key": public(auth),
        "epoch_initial": 1,
        "permit_policy": {"max_validity_seconds": 600, "single_use": True,
                          "revoke_on_incident": True},
        "executor_ids": ["executor-1"],
        "entrypoint": {"artifact": "generator.py", "function": "run"},
        "data_by_seed": manifests, "semantic_hashes_by_seed": semantic,
        "dependency_classification": dependency_classification(manifests, semantic, False),
        "independence_attestation": None, "mode": "SYNTHETIC_ONLY",
    }
    store = Store(anchor, digest(anchor), root / "ledger", root / "witness")
    store.initialize(sign(auth, {"action": "initialize", "root": store.root,
                                 "ledger_id": anchor["ledger_id"],
                                 "ledger_dir": str(store.ld),
                                 "witness_dir": str(store.wd)}))
    broker = Broker(store, issuer)
    executor = Executor(broker, "executor-1", root / "snapshots",
                        pinned_hash=store.root)
    return anchor, store, broker, executor, auth, {"generator.py": gen_file}, files


def admin(broker, auth, action):
    broker.administrative(action, sign(auth, broker.challenge(action, "")), "")


def issue(broker, sid):
    a = broker.anchor
    return broker.issue(sid, "executor-1", commitments_hash=a["commitments_hash"],
                        code_hashes=a["code_hashes"],
                        data_hashes=a["data_by_seed"][sid],
                        generation_authorized=True)


def main():
    data = gen.generate()  # descartável, só em memória
    custody = gen.custody_doc(data)
    seeds = ver.validate_custody(copy.deepcopy(custody))
    pub = gen.public_doc(data)

    # 2. Compromisso R6 + derivação conferem por unidade
    for sid in ROLES:
        r6_pub = next(c["sha256"] for c in pub["commitments"] if c["id"] == sid)
        check(f"{sid} compromisso R6 confere",
              r6_pub == gen.r6_commitment(sid, seeds[sid]["seed"],
                                          seeds[sid]["nonce_hex"]))
        check(f"{sid} derivação numérica congelada",
              ep.derive_numeric_seed(sid, seeds[sid]["master_hex"])
              == seeds[sid]["seed"] == gen.derive_numeric_seed(sid, seeds[sid]["master_hex"]))

    outcomes = {"S01": "completed", "S02": "positive",
                "S03": "negative", "S04": "null"}
    with tempfile.TemporaryDirectory(prefix="r6-adapter-") as td:
        anchor, store, broker, executor, auth, code, files = build(
            Path(td) / "main", data, outcomes)
        admin(broker, auth, "preregister")
        admin(broker, auth, "authorize_validation")

        # 5. S02 não autorizada antes da validação aprovada
        try:
            issue(broker, "S02")
            check("S02 bloqueada antes da validação", False)
        except SigBlocked:
            check("S02 bloqueada antes da validação", True)

        permit = issue(broker, "S01")
        tracked = TrackedSeeds(seeds)
        master, sig_nonce = extract_authorized(tracked, "S01")
        check("extração acessa só S01", tracked.accessed == ["S01"])

        # 1. Master errado / nonce errado bloqueiam antes do consumo
        for label, m, n in (("master errado", "0" * 64, sig_nonce),
                            ("nonce errado", master, "0" * 64),
                            ("master de outra unidade", seeds["S02"]["master_hex"],
                             seeds["S02"]["sig_nonce_hex"])):
            try:
                executor.run(permit, code, files["S01"], seed=m, nonce=n)
                check(f"bloqueio: {label}", False)
            except SigBlocked:
                check(f"bloqueio: {label}", True)
        check("permit não consumido após bloqueios",
              broker.status()["seeds"].get("S01") is None)

        # 3+4. Execução autorizada usa a semente numérica derivada
        result = executor.run(permit, code, files["S01"],
                              seed=master, nonce=sig_nonce)
        expected = ep.simulate(seeds["S01"]["seed"])
        check("simulação usa semente numérica derivada",
              result["simulation_digest"] == expected)
        check("digest difere do master bruto como semente",
              result["simulation_digest"]
              != ep.simulate(int(master[:8], 16) % 4294967295 + 1)
              or seeds["S01"]["seed"] == int(master[:8], 16) % 4294967295 + 1)
        blob = json.dumps(result)
        check("resultado sem master/nonce/semente literal",
              master not in blob and sig_nonce not in blob
              and str(seeds["S01"]["seed"]) not in blob)

        # 6. Fluxo completo: todos outcomes preservados no ledger
        admin(broker, auth, "finish_validation")
        admin(broker, auth, "approve_validation")
        admin(broker, auth, "authorize_confirmatory")
        for sid in ("S02", "S03", "S04"):
            t = TrackedSeeds(seeds)
            m, n = extract_authorized(t, sid)
            check(f"extração acessa só {sid}", t.accessed == [sid])
            r = executor.run(issue(broker, sid), code, files[sid], seed=m, nonce=n)
            check(f"{sid} digest confere",
                  r["simulation_digest"] == ep.simulate(seeds[sid]["seed"]))
        admin(broker, auth, "finish_confirmatory")
        admin(broker, auth, "close")
        events = store.events()
        recorded = {e["payload"]["seed_id"]: e["payload"]["outcome"]
                    for e in events if e["type"] == "result"}
        check("resultados preservados independente do outcome",
              recorded == outcomes)
        snaps = [e["payload"]["snapshot"] for e in events if e["type"] == "result"]
        check("result.json durável em todos snapshots",
              all((Path(s) / "result.json").exists() for s in snaps))
        check("estado final CLOSED", broker.status()["state"] == "CLOSED")

    # 3b. Determinismo e sensibilidade: mesmo master => mesmo digest;
    # master diverso (outra custódia descartável) => digest diverso.
    data2 = gen.generate()
    check("master diverso => digest diverso",
          ep.simulate(ep.derive_numeric_seed("S01", data2["S01"]["master_hex"]))
          != ep.simulate(seeds["S01"]["seed"]))
    check("mesmo master => mesmo digest",
          ep.simulate(ep.derive_numeric_seed("S01", seeds["S01"]["master_hex"]))
          == ep.simulate(seeds["S01"]["seed"]))

    passed = sum(1 for _, ok in RESULTS if ok)
    print(f"\n{passed}/{len(RESULTS)} verificações aprovadas; "
          "nenhuma semente real; R5/SIG congelados intactos")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
