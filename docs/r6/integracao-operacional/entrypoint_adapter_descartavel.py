"""Entrypoint DESCARTÁVEL de integração operacional R6 v2 ↔ SIG v0.10.1 RC.

Prova de cadeia, não é o gerador científico R5: o Executor SIG entrega
seed=master_hex (256 bits) e este entrypoint deriva a semente numérica R5
pelo algoritmo congelado do adaptador e a usa efetivamente numa simulação
mínima determinística (stdlib, compatível com o worker sintético -I -S -B).
No R7 real, este ponto deve chamar o gerador R5 com a semente numérica
derivada, com código/ambiente ancorados por hash na âncora SIG.

A unidade (S01..S04) vem do artefato de dados ancorado por hash
(data_by_seed), nunca de parâmetro livre: derivação com id errado produz
semente errada e o digest do resultado não confere com o esperado.
O resultado nunca contém master, nonce nem a semente numérica literal.
"""
import hashlib
import json
import random


def derive_numeric_seed(sid, master_hex):
    msg = f"PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|{sid}|{master_hex}".encode("ascii")
    return int.from_bytes(hashlib.sha256(msg).digest()[:4], "big") % 4294967295 + 1


def simulate(numeric_seed):
    """Simulação mínima: fluxo determinístico semeado só pela semente numérica."""
    rng = random.Random(numeric_seed)
    draws = [rng.random() for _ in range(64)]
    payload = json.dumps(draws, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def run(snapshot, seed):
    with open(snapshot["data"]["input.json"], encoding="utf-8") as f:
        cfg = json.load(f)
    sid = cfg["unit"]
    if sid not in ("S01", "S02", "S03", "S04"):
        raise ValueError("unidade inválida")
    numeric = derive_numeric_seed(sid, seed)  # seed == master_hex do adaptador
    return {
        "outcome": cfg["outcome"],
        "unit": sid,
        "synthetic": True,
        "simulation_digest": simulate(numeric),
    }
