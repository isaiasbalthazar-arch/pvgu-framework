"""Entrypoint REAL R7 — caixa de validação S01 (CPC-05A.1-R5).

Diferença para o entrypoint descartável da integração R6: este deriva a
semente numérica R5 do segredo-mestre entregue pelo Executor SIG
(seed = master_hex de 256 bits, adaptador aprovado) e chama o gerador
científico R5 congelado (256^3, 600 Mpc/h, M_L por IDs), sela as saídas
por SHA-256 e só então roda os diagnósticos de validação fechados
(adendo congelado §4 + teste 8'' nas bandas R4 do R5 §7).

Limites duros deste artefato:
- Só a unidade S01. Qualquer outra unidade é recusada antes de derivar.
- Configuração científica deve coincidir campo a campo com a definição
  congelada R5 (sig_guard.check_definition) e com PMConfig() padrão;
  divergência interrompe (SIG BLOCKED), sem gerar.
- O resultado retornado nunca contém master, nonce nem semente numérica
  literal. S01 está fora da alegação: nenhum ΔM_L confirmatório, nenhum
  holdout, nenhum acesso a S02-S04.
- Geração única: save_outputs recusa diretório não vazio.

Perfil de execução: científico (numpy). NÃO roda no worker sintético
congelado do SIG v0.10.1 RC (-I -S -B, sem dependências externas,
timeout curto, resultado <= 4 MB, mode SYNTHETIC_ONLY). A execução real
exige a extensão operacional SIG de perfil científico auditada e
homologada, ou exceção formal registrada — decisão de Isaías no
PACOTE-R7. Este arquivo, por si, não autoriza nada.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

# O snapshot de código ancorado contém pvgu_r5/ ao lado deste artefato.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from pvgu_r5.generator import PMConfig, generate_box, save_outputs  # noqa: E402
from pvgu_r5.observable import test8_r5_report  # noqa: E402
from pvgu_r5.sig_guard import FROZEN_DEFINITION, check_definition  # noqa: E402
from pvgu_r5.validation import (  # noqa: E402
    growth_report,
    pk_ratio_report,
    zeldovich_comparison,
)

UNIT = "S01"
DERIVATION_DOMAIN = "PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1"


def derive_numeric_seed(sid: str, master_hex: str) -> int:
    """Algoritmo congelado do adaptador R6 aprovado por Isaías."""
    msg = f"{DERIVATION_DOMAIN}|{sid}|{master_hex}".encode("ascii")
    return int.from_bytes(hashlib.sha256(msg).digest()[:4], "big") % 4294967295 + 1


def _jsonable(obj):
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if hasattr(obj, "tolist"):
        return obj.tolist()
    if isinstance(obj, (bool, int, float, str)) or obj is None:
        return obj
    return float(obj)


def _validation_summary(result: dict, config: PMConfig) -> dict:
    """Diagnósticos fechados do adendo §4 (itens 1, 2, 3, 5) + teste 8''.

    Critérios numéricos pré-declarados (não ajustar após ver S01):
    - P(k): z=1 ±5% (k<=0,1) e ±10% (0,1<k<=0,2); z=0 ±5% (k<=0,05).
      Estimador primário R5: sem subtração de shot noise, janela CIC
      corrigida, Nyquist excluído.
    - Crescimento: razão de potência vs D(z)^2 dentro da tolerância do
      item 1 nas escalas lineares; f via theta dentro de ±10% do teórico.
    - Conservação: contagem exata, |mean delta| <= 1e-6, posições na caixa.
    - Zel'dovich: correlação PM x Zel'dovich maior em z=1 que em z=0,5.
    - Teste 8'': M_L nas bandas R4 + ordenações (sanidade, fora da alegação).
    """
    outputs = result["outputs"]
    pk = {}
    for z in (1.0, 0.5, 0.0):
        rep = pk_ratio_report(outputs[z]["delta"], z, config)
        pk[str(z)] = {"bands": rep["bands"], "passed": rep["passed"]}
    growth = growth_report(outputs, config)
    growth_ok = all(
        abs(row["power_ratio_over_expected"] - 1.0) <= 0.05
        and abs(row["f_ratio"] - 1.0) <= 0.10
        for row in growth["rows"]
    )
    conservation = {
        str(z): {
            "mean_delta": outputs[z]["mean_delta"],
            "mean_u": outputs[z]["mean_u"],
            "empty_cell_fraction": outputs[z]["empty_cell_fraction"],
        }
        for z in (1.0, 0.5, 0.0)
    }
    conservation_ok = all(
        abs(c["mean_delta"]) <= 1e-6 for c in conservation.values()
    ) and result["diagnostics"]["n_particles"] == config.n_grid ** 3
    zeld = zeldovich_comparison(result, config) \
        if "initial_displacement" in result else {"status": "not_recorded"}
    test8 = test8_r5_report(outputs, config.box_mpc_h)
    gates = {
        "pk_z1": pk["1.0"]["passed"],
        "pk_z0": pk["0.0"]["passed"],
        "growth_and_f": bool(growth_ok),
        "conservation": bool(conservation_ok),
        "test8_bands_and_ordering": bool(test8["passed"]),
    }
    return {
        "pk_ratio": pk,
        "growth": _jsonable(growth),
        "conservation": conservation,
        "zeldovich": _jsonable(zeld),
        "test8_double_prime": _jsonable(test8),
        "gates": gates,
        "validation_passed": bool(all(gates.values())),
        "reading": (
            "S01 fora da alegacao; passar nao reproduz CPC-06 nem e "
            "evidencia pro-PVGU; falhar para o ciclo como inconclusivo "
            "tecnico, proibido ajustar especificacao para entrar na banda"
        ),
    }


def execute(unit: str, master_hex: str, declared_definition: dict,
            outdir: str, *, config: PMConfig = PMConfig(),
            synthetic: bool = False) -> dict:
    """Núcleo testável. No ciclo real: unit=S01, config=PMConfig() padrão,
    synthetic=False. Testes descartáveis usam grade reduzida e
    synthetic=True com master sintético — nunca custódia real."""
    if unit != UNIT:
        raise PermissionError(
            f"R7 autoriza exclusivamente S01; unidade recusada: {unit!r}")
    if not synthetic:
        if config != PMConfig():
            raise PermissionError(
                "configuração divergente da especificação congelada R5 "
                "(600 Mpc/h, 256^3, 100 passos, z=1/0,5/0)")
        check_definition(declared_definition)  # divergência => BLOCKED
    numeric_seed = derive_numeric_seed(unit, master_hex)
    result = generate_box(
        numeric_seed, config,
        label="SYNTHETIC-DISPOSABLE" if synthetic else "S01",
        purpose="synthetic-test" if synthetic else "validation",
        acknowledge_cycle_seed=not synthetic,
        keep_displacement=True,
    )
    # Selagem por hash antes de qualquer leitura analítica (R5 §2).
    manifest = save_outputs(result, outdir, overwrite=False)
    manifest_path = Path(outdir) / "manifesto-selagem-r7.json"
    manifest_bytes = json.dumps(
        _jsonable(manifest), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    with manifest_path.open("xb") as fh:
        fh.write(manifest_bytes)
    summary = _validation_summary(result, config)
    return {
        "outcome": "completed",
        "unit": unit,
        "role": "validation",
        "synthetic": synthetic,
        "sealed_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "output_files": sorted(
            entry[name]["file"]
            for entry in manifest["fields"].values()
            for name in ("delta", "theta", "sampled_positions", "sampled_ids")
        ),
        "validation": summary,
    }


def run(snapshot, seed):
    """Interface do Executor SIG: seed = master_hex da unidade autorizada.
    A unidade e a definição declarada vêm do artefato de dados ancorado
    por hash (data_by_seed), nunca de parâmetro livre."""
    with open(snapshot["data"]["input.json"], encoding="utf-8") as fh:
        cfg = json.load(fh)
    return execute(
        cfg["unit"], seed, cfg["definition"], cfg["outdir"],
        synthetic=False,
    )
