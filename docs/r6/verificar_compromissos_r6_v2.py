#!/usr/bin/env python3
"""Verifica custódia R6 v2 contra compromissos públicos, fail-closed.

Uso: verificar_compromissos_r6_v2.py CUSTODIA.json compromissos-publicos-r6.json
Recuperação do público (sem gerar novas sementes):
  verificar_compromissos_r6_v2.py CUSTODIA.json NOVO_PUBLICO.json --emitir-publico
"""
import hashlib, json, os, re, sys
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
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
PUBLIC_KEYS = {"schema", "algorithm", "domain", "canonicalization", "encoding", "seed_range",
               "nonce_bits", "roles", "commitments", "conditions", "sig_adapter"}
ADAPTER_KEYS = {"schema", "sig_version", "sig_seed_material", "numeric_seed_derivation", "commitments"}
CUSTODY_KEYS = {"schema", "domain", "adapter_schema", "seeds"}
SEED_KEYS = {"seed", "nonce_hex", "master_hex", "sig_nonce_hex"}

class Invalid(Exception):
    pass

def require(cond, msg):
    if not cond:
        raise Invalid(msg)

def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def load_strict(path):
    def no_dupes(pairs):
        keys = [k for k, _ in pairs]
        if len(set(keys)) != len(keys):
            raise Invalid(f"chaves duplicadas em {path}")
        return dict(pairs)
    def reject_const(x):
        raise Invalid(f"constante não-finita em {path}: {x}")
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"),
                          object_pairs_hook=no_dupes, parse_constant=reject_const)
    except Invalid:
        raise
    except Exception as e:
        raise Invalid(f"JSON inválido em {path}: {e}") from None

def derive_numeric_seed(sid, master_hex):
    msg = f"PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|{sid}|{master_hex}".encode("ascii")
    return int.from_bytes(hashlib.sha256(msg).digest()[:4], "big") % 4294967295 + 1

def validate_custody(cust):
    require(isinstance(cust, dict) and set(cust) == CUSTODY_KEYS, "schema fechado da custódia")
    require(cust["schema"] == "PVGU-R6-custody-v2", "schema da custódia divergente")
    require(cust["domain"] == DOMAIN, "domínio da custódia divergente")
    require(cust["adapter_schema"] == ADAPTER_SCHEMA, "adaptador da custódia divergente")
    seeds = cust["seeds"]
    require(isinstance(seeds, dict) and list(seeds) == list(ROLES),
            "custódia deve conter exatamente S01,S02,S03,S04 nesta ordem")
    for sid, s in seeds.items():
        require(isinstance(s, dict) and set(s) == SEED_KEYS, f"{sid}: campos da custódia divergentes")
        require(type(s["seed"]) is int and 1 <= s["seed"] <= 4294967295, f"{sid}: seed fora do intervalo R5")
        for k in ("nonce_hex", "master_hex", "sig_nonce_hex"):
            require(isinstance(s[k], str) and HEX64.fullmatch(s[k]), f"{sid}: {k} não é hex de 256 bits")
        require(derive_numeric_seed(sid, s["master_hex"]) == s["seed"],
                f"{sid}: seed numérica não deriva do segredo-mestre")
    for k in SEED_KEYS:
        require(len({s[k] for s in seeds.values()}) == 4, f"R6-06: {k} repetido entre unidades")
    return seeds

def expected_public(seeds):
    commitments, sig = [], {}
    for sid in ROLES:
        s = seeds[sid]
        commitments.append({"id": sid, "role": ROLES[sid],
                            "sha256": sha256_hex(f"{DOMAIN}|{sid}|{s['seed']}|{s['nonce_hex']}".encode("ascii"))})
        sig[sid] = {"role": SIG_ROLES[sid],
                    "commitment": sha256_hex(canonical(["PVGU-SIG-v10-seed", s["master_hex"], s["sig_nonce_hex"]])),
                    "uniqueness_tag": sha256_hex(canonical(["PVGU-SIG-v10-seed-uniqueness", s["master_hex"]]))}
    return {
        "schema": SCHEMA, "algorithm": "SHA-256", "domain": DOMAIN,
        "canonicalization": "domain|id|seed_decimal|nonce_lowercase_hex; no newline",
        "encoding": "ASCII", "seed_range": [1, 4294967295], "nonce_bits": 256,
        "roles": dict(ROLES), "commitments": commitments, "conditions": list(CONDITIONS),
        "sig_adapter": {
            "schema": ADAPTER_SCHEMA, "sig_version": "v0.10.1 RC",
            "sig_seed_material": "master_hex_256_bits_in_custody_only",
            "numeric_seed_derivation": "sha256(PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|id|master_hex)[0:4] big-endian mod 4294967295 + 1",
            "commitments": sig,
        },
    }

def validate_public(pub, seeds):
    require(isinstance(pub, dict) and set(pub) == PUBLIC_KEYS, "schema fechado do arquivo público")
    require(pub["schema"] == SCHEMA, "schema público divergente")
    require(pub["algorithm"] == "SHA-256", "algoritmo divergente")
    require(pub["domain"] == DOMAIN, "R6-04: domínio divergente")
    require(pub["canonicalization"] == "domain|id|seed_decimal|nonce_lowercase_hex; no newline",
            "canonicalização divergente")
    require(pub["encoding"] == "ASCII", "encoding divergente")
    require(pub["seed_range"] == [1, 4294967295] and all(type(x) is int for x in pub["seed_range"]),
            "seed_range divergente")
    require(type(pub["nonce_bits"]) is int and pub["nonce_bits"] == 256, "nonce_bits divergente")
    require(pub["roles"] == ROLES, "R6-03: papéis divergentes")
    require(pub["conditions"] == CONDITIONS, "condições divergentes")
    com = pub["commitments"]
    require(isinstance(com, list) and len(com) == 4, "R6-01/02: exatamente 4 compromissos")
    require([c.get("id") if isinstance(c, dict) else None for c in com] == list(ROLES),
            "R6-01/02: IDs exatamente S01,S02,S03,S04 nesta ordem")
    for c in com:
        require(set(c) == {"id", "role", "sha256"}, f"{c['id']}: campos do compromisso divergentes")
        require(c["role"] == ROLES[c["id"]], f"{c['id']}: papel divergente")
        require(isinstance(c["sha256"], str) and HEX64.fullmatch(c["sha256"]), f"{c['id']}: hash inválido")
    require(len({c["sha256"] for c in com}) == 4, "compromissos R6 repetidos")
    ad = pub["sig_adapter"]
    require(isinstance(ad, dict) and set(ad) == ADAPTER_KEYS, "schema fechado do adaptador SIG")
    require(ad["schema"] == ADAPTER_SCHEMA and ad["sig_version"] == "v0.10.1 RC", "adaptador SIG divergente")
    require(ad["sig_seed_material"] == "master_hex_256_bits_in_custody_only", "material SIG divergente")
    require(isinstance(ad["numeric_seed_derivation"], str) and "derive-numeric-seed-v1" in ad["numeric_seed_derivation"],
            "derivação numérica divergente")
    sc = ad["commitments"]
    require(isinstance(sc, dict) and list(sc) == list(ROLES), "compromissos SIG exatamente S01-S04")
    for sid, c in sc.items():
        require(isinstance(c, dict) and set(c) == {"role", "commitment", "uniqueness_tag"},
                f"{sid}: campos SIG divergentes")
        require(c["role"] == SIG_ROLES[sid], f"{sid}: papel SIG divergente")
        require(HEX64.fullmatch(c["commitment"] or "") and HEX64.fullmatch(c["uniqueness_tag"] or ""),
                f"{sid}: hash SIG inválido")
    require(len({c["commitment"] for c in sc.values()}) == 4, "compromissos SIG repetidos")
    require(len({c["uniqueness_tag"] for c in sc.values()}) == 4, "etiquetas de unicidade repetidas")
    require(pub == expected_public(seeds), "arquivo público não corresponde exatamente à custódia")

def write_exclusive(path, doc, mode=0o644):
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

def main(argv):
    emit = "--emitir-publico" in argv
    args = [a for a in argv if a != "--emitir-publico"]
    if len(args) != 2:
        print(__doc__, file=sys.stderr); return 2
    custody_path, public_path = Path(args[0]), Path(args[1])
    try:
        if os.path.normcase(str(custody_path.resolve(strict=False))) == os.path.normcase(str(public_path.resolve(strict=False))):
            raise Invalid("R6-07: custódia e público são o mesmo caminho/alias")
        if custody_path.exists() and public_path.exists() and os.path.samefile(custody_path, public_path):
            raise Invalid("R6-07: custódia e público são o mesmo arquivo")
        seeds = validate_custody(load_strict(custody_path))
        if emit:
            if public_path.exists() or public_path.is_symlink():
                raise Invalid("R6-05: arquivo público já existe; sobrescrita proibida")
            write_exclusive(public_path, expected_public(seeds))
            print("OK público derivado da custódia em", public_path)
            return 0
        validate_public(load_strict(public_path), seeds)
    except Invalid as e:
        print("FALHA:", e, file=sys.stderr); return 1
    for sid in ROLES:
        print(sid, "OK")
    print("VERIFICACAO R6 v2 OK: S01-S04, dominio, papeis, unicidade e adaptador SIG")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
