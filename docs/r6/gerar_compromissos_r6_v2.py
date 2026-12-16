#!/usr/bin/env python3
"""R6 v2: compromissos R5/R6 + adaptador SIG v0.10.1 RC.

Sem --confirmar: simulação descartável, nada é gravado.
Com --confirmar: exige --adaptador-sig-aprovado (aprovação expressa de Isaías
ao adaptador descrito em ADAPTADOR-SIG-R6.md), custódia fora de
workspace/Drive/dev e caminhos novos, distintos e sem alias.
A custódia NUNCA vai para GitHub/Drive/chat/dev.
"""
import argparse, hashlib, json, os, secrets, sys
from pathlib import Path

DOMAIN = "PVGU|46B|CPC-05A.1-R5|seed-commitment-v2"
SCHEMA = "PVGU-CPC05A1-R5-seed-commitment-v2"
ADAPTER_SCHEMA = "PVGU-R6-SIG-v0.10.1RC-adapter-v1"
ROLES = {"S01": "validacao", "S02": "confirmatoria", "S03": "confirmatoria", "S04": "confirmatoria"}
SIG_ROLES = {"S01": "validation", "S02": "confirmatory", "S03": "confirmatory", "S04": "confirmatory"}
CONDITIONS = [
    "S01 validacao fora da alegacao; S02-S04 confirmatorias",
    "codigo/criterios R5 congelados antes de acessar S02-S04",
    "todos resultados confirmatorios preservados",
    "custodia privada fora de GitHub/Drive/dev ate revelacao",
    "caixas como unidades independentes",
]

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def r6_commitment(sid, seed, nonce_hex):
    return sha256_hex(f"{DOMAIN}|{sid}|{seed}|{nonce_hex}".encode("ascii"))

def derive_numeric_seed(sid, master_hex):
    msg = f"PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|{sid}|{master_hex}".encode("ascii")
    return int.from_bytes(hashlib.sha256(msg).digest()[:4], "big") % 4294967295 + 1

def sig_commitment(master_hex, sig_nonce_hex):
    return sha256_hex(canonical(["PVGU-SIG-v10-seed", master_hex, sig_nonce_hex]))

def sig_uniqueness_tag(master_hex):
    return sha256_hex(canonical(["PVGU-SIG-v10-seed-uniqueness", master_hex]))

def generate():
    for _ in range(1000):
        data = {}
        for sid in ROLES:
            master = secrets.token_hex(32)       # 256 bits, segredo-mestre SIG
            nonce = secrets.token_hex(32)        # nonce R6, 256 bits
            sig_nonce = secrets.token_hex(32)    # nonce SIG, 256 bits
            seed = derive_numeric_seed(sid, master)
            data[sid] = {
                "seed": seed, "nonce_hex": nonce, "master_hex": master,
                "sig_nonce_hex": sig_nonce,
                "sha256": r6_commitment(sid, seed, nonce),
                "sig_commitment": sig_commitment(master, sig_nonce),
                "sig_uniqueness_tag": sig_uniqueness_tag(master),
            }
        vals = list(data.values())
        if all(len({v[k] for v in vals}) == 4 for k in
               ("seed", "nonce_hex", "master_hex", "sig_nonce_hex", "sha256", "sig_commitment", "sig_uniqueness_tag")):
            return data
    raise RuntimeError("não foi possível gerar 4 unidades distintas")

def public_doc(data):
    return {
        "schema": SCHEMA, "algorithm": "SHA-256", "domain": DOMAIN,
        "canonicalization": "domain|id|seed_decimal|nonce_lowercase_hex; no newline",
        "encoding": "ASCII", "seed_range": [1, 4294967295], "nonce_bits": 256,
        "roles": dict(ROLES),
        "commitments": [{"id": sid, "role": ROLES[sid], "sha256": data[sid]["sha256"]} for sid in ROLES],
        "conditions": list(CONDITIONS),
        "sig_adapter": {
            "schema": ADAPTER_SCHEMA,
            "sig_version": "v0.10.1 RC",
            "sig_seed_material": "master_hex_256_bits_in_custody_only",
            "numeric_seed_derivation": "sha256(PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|id|master_hex)[0:4] big-endian mod 4294967295 + 1",
            "commitments": {
                sid: {"role": SIG_ROLES[sid], "commitment": data[sid]["sig_commitment"],
                      "uniqueness_tag": data[sid]["sig_uniqueness_tag"]}
                for sid in ROLES
            },
        },
    }

def custody_doc(data):
    return {
        "schema": "PVGU-R6-custody-v2", "domain": DOMAIN, "adapter_schema": ADAPTER_SCHEMA,
        "seeds": {sid: {"seed": v["seed"], "nonce_hex": v["nonce_hex"],
                        "master_hex": v["master_hex"], "sig_nonce_hex": v["sig_nonce_hex"]}
                  for sid, v in data.items()},
    }

def _same_or_alias(a: Path, b: Path) -> bool:
    if os.path.normcase(str(a.resolve(strict=False))) == os.path.normcase(str(b.resolve(strict=False))):
        return True
    try:
        return a.exists() and b.exists() and os.path.samefile(a, b)
    except OSError:
        return False

def preflight(custody: Path, public: Path):
    if _same_or_alias(custody, public):
        sys.exit("ERRO R6-07: custódia e arquivo público são o mesmo caminho/alias")
    for p, label in ((custody, "custódia"), (public, "arquivo público")):
        if p.exists() or p.is_symlink():
            sys.exit(f"ERRO R6-05: {label} já existe; sobrescrita proibida: {p}")
        if not p.parent.is_dir():
            sys.exit(f"ERRO: diretório pai inexistente para {label}: {p.parent}")
    cust = str(custody.resolve(strict=False))
    if "/workspace/" in cust or "drive" in cust.lower():
        sys.exit("ERRO: custódia fora de workspace/Drive/dev")

def write_exclusive(path: Path, doc, mode):
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, mode)
    try:
        os.fchmod(fd, mode)
        payload = (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        view = memoryview(payload)
        while view:
            view = view[os.write(fd, view):]
        os.fsync(fd)
    finally:
        os.close(fd)
    # fsync do diretório para durabilidade da entrada (POSIX)
    try:
        dfd = os.open(path.parent, os.O_RDONLY)
        try: os.fsync(dfd)
        finally: os.close(dfd)
    except OSError:
        pass

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--custodia")
    ap.add_argument("--publico", default="compromissos-publicos-r6.json")
    ap.add_argument("--confirmar", action="store_true", help="gera sementes REAIS do ciclo")
    ap.add_argument("--adaptador-sig-aprovado", action="store_true",
                    help="confirma aprovação expressa de Isaías ao adaptador SIG R6 v2")
    a = ap.parse_args(argv)
    if not a.confirmar:
        data = generate()
        print("SIMULACAO descartavel (nada gravado):")
        print(json.dumps(public_doc(data), indent=2))
        return 0
    if not a.adaptador_sig_aprovado:
        sys.exit("BLOQUEADO: adaptador SIG R6 v2 aguarda aprovação expressa de Isaías")
    if not a.custodia:
        sys.exit("ERRO: --custodia obrigatório com --confirmar")
    custody, public = Path(a.custodia), Path(a.publico)
    preflight(custody, public)
    data = generate()
    write_exclusive(custody, custody_doc(data), 0o600)
    try:
        write_exclusive(public, public_doc(data), 0o644)
    except BaseException:
        print("ERRO: custódia gravada, arquivo público não gravado. NÃO gere de novo; "
              "preserve a custódia e derive o público com verificar_compromissos_r6_v2.py --emitir-publico",
              file=sys.stderr)
        raise
    print("OK compromissos públicos em", public, "| custódia privada gravada 0600 (não compartilhar)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
