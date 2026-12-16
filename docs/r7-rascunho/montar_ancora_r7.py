#!/usr/bin/env python3
"""Monta o RASCUNHO de âncora R7 (S01) a partir dos compromissos públicos
reais do R6. Não acessa custódia/sementes, não executa caixa, não emite
permit. A âncora só vira operacional após decisão de Isaías sobre:
(1) perfil científico SIG (o congelado v0.10.1 RC exige SYNTHETIC_ONLY,
    worker -I -S -B sem numpy, timeout curto, resultado <= 4 MB);
(2) chaves Ed25519 de autoridade/emissor (distintas);
(3) janela do permit e teto de custo/tempo.
"""
import hashlib
import json
import platform
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = HERE.parent
sys.path.insert(0, str(FILES / "pvgu-sig"))
sys.path.insert(0, str(FILES / "pvgu-r5-2026-12-15"))

from sig_v10_1 import dependency_classification, digest, semantic_digest, sha  # noqa: E402
from pvgu_r5.sig_guard import FROZEN_DEFINITION  # noqa: E402

PUBLICO = FILES / "pvgu-r6-v2-2026-12-16" / "compromissos-publicos-r6.json"
PUBLICO_SHA256_ESPERADO = (
    "f051aa468065322296ff8d2db0e20e9b52aeeb4981a30689c86027bec7d2852a")
SIG_SHA256 = "8a4f03c8fafd01fba80fb30339c3cbab5ee5adb60beff46a74a642252ad5288b"
OUTDIR_S01 = str(FILES / "pvgu-caixas" / "S01-validacao")


def main():
    raw = PUBLICO.read_bytes()
    assert sha(raw) == PUBLICO_SHA256_ESPERADO, "hash do público R6 divergente"
    pub = json.loads(raw)
    commitments = pub["sig_adapter"]["commitments"]
    assert set(commitments) == {"S01", "S02", "S03", "S04"}
    assert commitments["S01"]["role"] == "validation"
    assert len({c["commitment"] for c in commitments.values()}) == 4
    assert len({c["uniqueness_tag"] for c in commitments.values()}) == 4
    assert sha((FILES / "pvgu-sig" / "sig_v10_1.py").read_bytes()) == SIG_SHA256

    # Artefatos de dados por unidade (conteúdo distinto, C04). Só S01 é
    # objeto da autorização R7; S02-S04 ancoradas mas NÃO autorizadas
    # (elegibilidade do Broker bloqueia antes da aprovação da validação).
    dados_dir = HERE / "dados"
    dados_dir.mkdir(exist_ok=True)
    manifests, semantic = {}, {}
    for sid in ("S01", "S02", "S03", "S04"):
        doc = {
            "unit": sid,
            "role": commitments[sid]["role"],
            "definition": FROZEN_DEFINITION,
            "outdir": OUTDIR_S01 if sid == "S01"
                      else f"NAO-AUTORIZADO-{sid}-aguarda-aprovacao-validacao",
            "r7_authorization_scope": "S01-only" if sid == "S01" else "none",
        }
        path = dados_dir / f"input-{sid}.json"
        path.write_text(json.dumps(doc, sort_keys=True, indent=2) + "\n",
                        encoding="utf-8")
        manifests[sid] = {"input.json": sha(path.read_bytes())}
        semantic[sid] = {"input.json": semantic_digest(path.read_bytes())}

    code_files = {
        "entrypoint_r7_s01.py": HERE / "entrypoint_r7_s01.py",
        "pvgu_r5/__init__.py": FILES / "pvgu-r5-2026-12-15/pvgu_r5/__init__.py",
        "pvgu_r5/cosmology.py": FILES / "pvgu-r5-2026-12-15/pvgu_r5/cosmology.py",
        "pvgu_r5/generator.py": FILES / "pvgu-r5-2026-12-15/pvgu_r5/generator.py",
        "pvgu_r5/observable.py": FILES / "pvgu-r5-2026-12-15/pvgu_r5/observable.py",
        "pvgu_r5/sig_guard.py": FILES / "pvgu-r5-2026-12-15/pvgu_r5/sig_guard.py",
        "pvgu_r5/validation.py": FILES / "pvgu-r5-2026-12-15/pvgu_r5/validation.py",
    }
    code_hashes = {name: sha(p.read_bytes()) for name, p in code_files.items()}

    import numpy
    ambiente = {
        "profile": "scientific-numpy (PROPOSTO - exige extensao SIG homologada)",
        "python": sys.version,
        "platform": platform.platform(),
        "executable": sys.executable,
        "executable_sha256": sha(Path(sys.executable).resolve().read_bytes()),
        "numpy_version": numpy.__version__,
        "numpy_file_sha256": sha(Path(numpy.__file__).read_bytes()),
        "sig_sha256": SIG_SHA256,
        "entrypoint_sha256": code_hashes["entrypoint_r7_s01.py"],
        "code_hashes": code_hashes,
        "worker_flags_proposed": ["-I", "-B"],
        "timeout_seconds_proposed": 21600,
        "result_limit_bytes_proposed": 16 * 1024 * 1024,
    }
    (HERE / "ambiente-cientifico.json").write_text(
        json.dumps(ambiente, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    criteria = {
        "pk_bands": "z1 +-5% k<=0.1, +-10% 0.1<k<=0.2; z0 +-5% k<=0.05",
        "growth_f": "potencia vs D(z)^2 tolerancia item1; f via theta +-10%",
        "conservation": "contagem exata; |mean delta|<=1e-6; periodicidade",
        "zeldovich": "corr PM x ZA maior em z=1 que z=0.5",
        "convergence": "M_L 100 vs 200 passos < 0.01 por celula (adendo 4.4)",
        "test8_double_prime_bands_R4": json.loads(
            (FILES / "pvgu-r5-2026-12-15/bands-r4.json").read_text()),
        "definition": FROZEN_DEFINITION,
    }
    anchor = {
        "protocol_id": "CPC-05A.1-R7-S01-VALIDATION",
        "protocol_version": "R5-recongelado+R6v2-adaptador-aprovado",
        "anchor_version": "RASCUNHO-0.1-aguarda-decisao-Isaias",
        "created_at": "2026-12-16",
        "authority": "Isaias Balthazar da Silva (decisao R7 pendente)",
        "criteria_hash": digest(criteria),
        "protocol_doc_hash": sha(
            (FILES / "pvgu-r5-2026-12-15/PROTOCOLO-R5-RECONGELAMENTO.md")
            .read_bytes()),
        "commitments_hash": digest(commitments),
        "commitments": commitments,
        "r6_public_file_sha256": PUBLICO_SHA256_ESPERADO,
        "r6_commitments": pub["commitments"],
        "code_hashes": code_hashes,
        "environment_hash": digest(ambiente),
        "observable": {"symbol": "M_L", "frame": "lagrangian",
                       "pairing": "particle_ids", "scales": [8, 16],
                       "epochs": [1.0, 0.5, 0.0],
                       "smoothing": "gaussian_sigma_R_mpc_h",
                       "nyquist": "zeroed_in_tidal_operator_and_spectral_derivative"},
        "required_identities": {"MC-15": 1e-12, "MC-16": 1e-12},
        "allowed_phases": ["preregistration", "validation",
                           "confirmatory", "review"],
        "counts": {"validation": 1, "confirmatory": 3},
        "alert_rules": {"max_level": 4, "corroboration_required_from": 3},
        "ledger_id": "PENDENTE-definir-na-homologacao-do-perfil-cientifico",
        "issuer_public_key": "PENDENTE-chave-emissor-distinta",
        "authority_public_key": "PENDENTE-chave-autoridade-distinta",
        "epoch_initial": 1,
        "permit_policy": {"max_validity_seconds": 86400, "single_use": True,
                          "revoke_on_incident": True},
        "executor_ids": ["executor-cientifico-1"],
        "entrypoint": {"artifact": "entrypoint_r7_s01.py", "function": "run"},
        "data_by_seed": manifests,
        "semantic_hashes_by_seed": semantic,
        "dependency_classification": dependency_classification(
            manifests, semantic, False),
        "independence_attestation": None,
        "mode": "PENDENTE-SYNTHETIC_ONLY-congelado-nao-executa-caixa-real",
        "authorization_scope": "S01 exclusiva; S02-S04 bloqueadas",
    }
    out = HERE / "ancora-r7-rascunho.json"
    out.write_text(json.dumps(anchor, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    print("ancora rascunho:", out)
    print("environment_hash:", anchor["environment_hash"])
    print("commitments_hash:", anchor["commitments_hash"])
    print("criteria_hash:", anchor["criteria_hash"])
    print("code_hashes:", len(code_hashes), "artefatos")


if __name__ == "__main__":
    main()
