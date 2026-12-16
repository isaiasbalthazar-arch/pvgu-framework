"""Testes descartáveis do entrypoint R7 S01 — só master sintético,
grade reduzida, nenhum acesso a custódia/sementes reais, nenhuma caixa
do ciclo. Executar com o venv pinado a partir da pasta do pacote R7,
com pvgu_r5 disponível no caminho (ver PACOTE-R7)."""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "pvgu-r5-2026-12-15"))

from entrypoint_r7_s01 import derive_numeric_seed, execute  # noqa: E402
from pvgu_r5.generator import PMConfig  # noqa: E402
from pvgu_r5.sig_guard import FROZEN_DEFINITION  # noqa: E402

MASTER_SINTETICO = "ab" * 32  # 256 bits sintéticos, descartável


def test_derivacao_confere_algoritmo_congelado():
    msg = f"PVGU|46B|CPC-05A.1-R5|derive-numeric-seed-v1|S01|{MASTER_SINTETICO}"
    esperado = int.from_bytes(
        hashlib.sha256(msg.encode("ascii")).digest()[:4], "big"
    ) % 4294967295 + 1
    assert derive_numeric_seed("S01", MASTER_SINTETICO) == esperado
    assert 1 <= esperado <= 4294967295


def test_recusa_unidades_confirmatorias():
    for unit in ("S02", "S03", "S04", "s01", ""):
        try:
            execute(unit, MASTER_SINTETICO, FROZEN_DEFINITION,
                    tempfile.mkdtemp(), synthetic=True)
        except PermissionError:
            pass
        else:
            raise AssertionError(f"unidade {unit!r} deveria ser recusada")


def test_recusa_config_divergente_no_modo_real():
    try:
        execute("S01", MASTER_SINTETICO, FROZEN_DEFINITION,
                tempfile.mkdtemp(), config=PMConfig(n_grid=64),
                synthetic=False)
    except PermissionError:
        pass
    else:
        raise AssertionError("grade reduzida no modo real deveria bloquear")


def test_execucao_sintetica_reduzida_sela_e_nao_vaza_segredo():
    with tempfile.TemporaryDirectory() as tmp:
        outdir = str(Path(tmp) / "s01-sintetica")
        result = execute(
            "S01", MASTER_SINTETICO, FROZEN_DEFINITION, outdir,
            config=PMConfig(n_grid=32), synthetic=True)
        assert result["outcome"] == "completed"
        assert result["unit"] == "S01" and result["synthetic"] is True
        assert len(result["output_files"]) == 12  # 4 campos x 3 épocas
        encoded = json.dumps(result, sort_keys=True)
        assert MASTER_SINTETICO not in encoded
        assert str(derive_numeric_seed("S01", MASTER_SINTETICO)) not in encoded
        sealed = Path(outdir) / "manifesto-selagem-r7.json"
        assert hashlib.sha256(sealed.read_bytes()).hexdigest() \
            == result["sealed_manifest_sha256"]
        # Geração única: segunda execução no mesmo diretório é recusada.
        try:
            execute("S01", MASTER_SINTETICO, FROZEN_DEFINITION, outdir,
                    config=PMConfig(n_grid=32), synthetic=True)
        except FileExistsError:
            pass
        else:
            raise AssertionError("sobrescrita deveria ser recusada")


if __name__ == "__main__":
    test_derivacao_confere_algoritmo_congelado()
    test_recusa_unidades_confirmatorias()
    test_recusa_config_divergente_no_modo_real()
    test_execucao_sintetica_reduzida_sela_e_nao_vaza_segredo()
    print("4/4 testes descartáveis do entrypoint R7 OK")
