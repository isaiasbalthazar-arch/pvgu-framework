"""Monta a âncora científica R7 (Rota A) a partir do rascunho R7.

Não gera chaves, não acessa custódia, não emite permit, não executa caixa.
Chaves públicas reais de autoridade/emissor (distintas, custodiadas fora do
ambiente de execução) são pré-condição da homologação: sem elas o resultado
é rascunho explicitamente não-validável; com elas, valida e imprime a raiz.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sig_sci as sci  # noqa: E402

HERE = Path(__file__).resolve().parent
FILES = HERE.parent
VENV_PY = FILES / "pvgu-sre-p01p05" / ".venv-pinned" / "bin" / "python"
OUTDIR = FILES / "pvgu-caixas" / "S01-validacao"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--authority-public-key", default=None)
    ap.add_argument("--issuer-public-key", default=None)
    ap.add_argument("--output", default=str(HERE / "ancora-cientifica-r7-rascunho.json"))
    args = ap.parse_args()
    draft = json.loads((FILES / "pvgu-r7-2026-12-16"
                        / "ancora-r7-rascunho.json").read_text())
    profile = sci.profile_from_environment(VENV_PY, OUTDIR)
    anchor = {k: v for k, v in draft.items() if k in sci.base.FIELDS}
    anchor["mode"] = "SCIENTIFIC"
    anchor["execution_profile"] = profile
    anchor["environment_hash"] = sci.digest(sci.environment_sci(profile))
    anchor["anchor_version"] = "R7-cientifica-rascunho-aguarda-homologacao"
    if args.authority_public_key:
        anchor["authority_public_key"] = args.authority_public_key
    if args.issuer_public_key:
        anchor["issuer_public_key"] = args.issuer_public_key
    (HERE / "perfil-cientifico.json").write_text(
        json.dumps(profile, indent=2, sort_keys=True) + "\n")
    Path(args.output).write_text(
        json.dumps(anchor, indent=2, sort_keys=True) + "\n")
    print("perfil:", HERE / "perfil-cientifico.json")
    print("ancora:", args.output)
    print("environment_hash:", anchor["environment_hash"])
    try:
        validated = sci.validate_anchor_sci(anchor)
    except Exception as exc:
        print("NAO VALIDAVEL ainda (esperado sem chaves reais):", exc)
        return 0
    print("ancora cientifica VALIDA; raiz (root):", sci.digest(validated))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
