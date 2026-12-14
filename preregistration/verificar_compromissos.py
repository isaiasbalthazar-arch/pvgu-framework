"""Verifica abertura dos compromissos PVGU 46B. Python 3, biblioteca padrao.
Uso: python verificar.py COMPROMISSOS_PUBLICOS.json CUSTODIA_PRIVADA_NAO_PUBLICAR.json
Nao imprime sementes nem nonces. Nao gera caixas.
"""
import hashlib, hmac, json, re, sys
from pathlib import Path

def verify(pub, priv):
    domain = 'PVGU|46B|CPC-05|seed-commitment-v1'
    schema = 'PVGU-46B-CPC05-seed-commitment-v1'
    ids = {'S01','S02','S03','S04'}
    assert pub['schema'] == priv['schema'] == schema
    assert pub['domain'] == priv['domain'] == domain
    assert pub['algorithm'] == 'SHA-256'
    assert len(pub['commitments']) == len(priv['seeds']) == 4
    commitments = {r['id']:r['sha256'] for r in pub['commitments']}
    assert set(commitments) == {r['id'] for r in priv['seeds']} == ids
    assert len({r['seed'] for r in priv['seeds']}) == 4
    for r in priv['seeds']:
        assert type(r['seed']) is int and 1 <= r['seed'] < 2**32
        assert re.fullmatch(r'[0-9a-f]{64}',r['nonce'])
        expected = hashlib.sha256(f"{domain}|{r['id']}|{r['seed']}|{r['nonce']}".encode('ascii')).hexdigest()
        assert hmac.compare_digest(expected,commitments[r['id']])
        assert hmac.compare_digest(expected,r['sha256'])
    print('4/4 compromissos verificados; nenhum segredo exibido.')
if __name__ == '__main__':
    if len(sys.argv) != 3: sys.exit('Uso: python verificar.py PUBLICO.json PRIVADO.json')
    try:
        verify(*(json.loads(Path(x).read_text()) for x in sys.argv[1:]))
    except (AssertionError, ValueError, KeyError, TypeError, OSError):
        sys.exit('FALHA: abertura invalida.')
