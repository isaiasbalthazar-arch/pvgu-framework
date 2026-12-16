#!/usr/bin/env python3
"""Testes adversariais R6 v2 — somente descartáveis em diretório temporário."""
import copy, hashlib, json, os, stat, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN = ROOT / "gerar_compromissos_r6_v2.py"
VER = ROOT / "verificar_compromissos_r6_v2.py"
sys.path.insert(0, str(ROOT))
import gerar_compromissos_r6_v2 as g
import verificar_compromissos_r6_v2 as v

def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)

class R6V2(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.cust = self.dir / "CUSTODIA_DESCARTAVEL.json"
        self.pub = self.dir / "publico.json"
        r = run(GEN, "--confirmar", "--adaptador-sig-aprovado",
                "--custodia", self.cust, "--publico", self.pub)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.cust_doc = json.loads(self.cust.read_text())
        self.pub_doc = json.loads(self.pub.read_text())

    def tearDown(self):
        self.tmp.cleanup()

    def verify_docs(self, cust=None, pub=None):
        c = self.dir / "c2.json"; p = self.dir / "p2.json"
        c.write_text(json.dumps(self.cust_doc if cust is None else cust))
        p.write_text(json.dumps(self.pub_doc if pub is None else pub))
        return run(VER, c, p)

    def test_valid_and_permissions(self):
        r = run(VER, self.cust, self.pub)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(stat.S_IMODE(self.cust.stat().st_mode), 0o600)

    def test_simulation_writes_nothing_and_blocked_without_adapter_approval(self):
        d = self.dir / "sim"; d.mkdir()
        r = subprocess.run([sys.executable, str(GEN)], cwd=d, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0); self.assertEqual(list(d.iterdir()), [])
        r = run(GEN, "--confirmar", "--custodia", self.dir / "x.json", "--publico", self.dir / "y.json")
        self.assertNotEqual(r.returncode, 0); self.assertFalse((self.dir / "x.json").exists())

    def test_r601_empty_and_r602_only_s01(self):
        for mutate in (lambda p: p.update(commitments=[]),
                       lambda p: p.update(commitments=p["commitments"][:1])):
            pub = copy.deepcopy(self.pub_doc); mutate(pub)
            self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)

    def test_r603_roles_and_r604_domain_schema_algorithm(self):
        for key, val in (("domain", "OUTRO"), ("schema", "OUTRO"), ("algorithm", "MD5")):
            pub = copy.deepcopy(self.pub_doc); pub[key] = val
            self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0, key)
        pub = copy.deepcopy(self.pub_doc); pub["roles"]["S01"] = "confirmatoria"
        self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)
        pub = copy.deepcopy(self.pub_doc); pub["commitments"][0]["role"] = "confirmatoria"
        self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)
        pub = copy.deepcopy(self.pub_doc); pub["sig_adapter"]["commitments"]["S01"]["role"] = "confirmatory"
        self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)

    def test_r605_no_overwrite_public_or_custody(self):
        before_c, before_p = self.cust.read_bytes(), self.pub.read_bytes()
        r = run(GEN, "--confirmar", "--adaptador-sig-aprovado",
                "--custodia", self.dir / "nova.json", "--publico", self.pub)
        self.assertNotEqual(r.returncode, 0)
        r = run(GEN, "--confirmar", "--adaptador-sig-aprovado",
                "--custodia", self.cust, "--publico", self.dir / "novo.json")
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self.cust.read_bytes(), before_c)
        self.assertEqual(self.pub.read_bytes(), before_p)

    def test_r606_repeated_seed_master_nonce(self):
        for key in ("seed", "master_hex", "nonce_hex", "sig_nonce_hex"):
            cust = copy.deepcopy(self.cust_doc)
            cust["seeds"]["S02"][key] = cust["seeds"]["S01"][key]
            self.assertNotEqual(self.verify_docs(cust=cust).returncode, 0, key)

    def test_r607_same_path_symlink_hardlink(self):
        same = self.dir / "same.json"
        r = run(GEN, "--confirmar", "--adaptador-sig-aprovado", "--custodia", same, "--publico", same)
        self.assertNotEqual(r.returncode, 0); self.assertFalse(same.exists())
        target = self.dir / "target.json"; link = self.dir / "link.json"
        link.symlink_to(target)
        r = run(GEN, "--confirmar", "--adaptador-sig-aprovado", "--custodia", target, "--publico", link)
        self.assertNotEqual(r.returncode, 0); self.assertFalse(target.exists())
        hard = self.dir / "hard.json"; os.link(self.pub, hard)
        r = run(VER, self.pub, hard)
        self.assertNotEqual(r.returncode, 0)

    def test_mutations_extra_missing_duplicate_keys_and_hash(self):
        pub = copy.deepcopy(self.pub_doc); pub["extra"] = 1
        self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)
        pub = copy.deepcopy(self.pub_doc); del pub["domain"]
        self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)
        pub = copy.deepcopy(self.pub_doc); pub["commitments"][0]["sha256"] = "0" * 64
        self.assertNotEqual(self.verify_docs(pub=pub).returncode, 0)
        p = self.dir / "dup.json"; p.write_text('{"schema":"x","schema":"y"}')
        self.assertNotEqual(run(VER, self.cust, p).returncode, 0)
        cust = copy.deepcopy(self.cust_doc); cust["seeds"]["S05"] = cust["seeds"]["S01"]
        self.assertNotEqual(self.verify_docs(cust=cust).returncode, 0)

    def test_sig_adapter_matches_frozen_formulas(self):
        # Fórmulas copiadas de sig_v10_1.py congelado (hash no relatório).
        for sid, s in self.cust_doc["seeds"].items():
            exp_c = hashlib.sha256(json.dumps(["PVGU-SIG-v10-seed", s["master_hex"], s["sig_nonce_hex"]],
                                   sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            exp_t = hashlib.sha256(json.dumps(["PVGU-SIG-v10-seed-uniqueness", s["master_hex"]],
                                   sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            got = self.pub_doc["sig_adapter"]["commitments"][sid]
            self.assertEqual(got["commitment"], exp_c)
            self.assertEqual(got["uniqueness_tag"], exp_t)
            self.assertGreaterEqual(len(s["master_hex"]), 32)  # exigência do Executor SIG
            self.assertEqual(g.derive_numeric_seed(sid, s["master_hex"]), s["seed"])
            self.assertEqual(v.derive_numeric_seed(sid, s["master_hex"]), s["seed"])

    def test_emit_public_recovery_exclusive(self):
        out = self.dir / "recuperado.json"
        r = run(VER, self.cust, out, "--emitir-publico")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(out.read_text()), self.pub_doc)
        r = run(VER, self.cust, out, "--emitir-publico")
        self.assertNotEqual(r.returncode, 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
