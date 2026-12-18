import csv, json, os, subprocess, sys, tempfile, textwrap, unittest

META = {
    "schema_version": "1.0",
    "datasets": [{"code": "D", "name": "d",
                  "attributes": [{"code": "1", "name": n} for n in ("cpf", "nome", "sexo")],
                  "purposes": [{"code": "P", "name": "pesquisa"}],
                  "contracts": [{"number": "1", "valid_from": "2025-01-01", "valid_until": "2025-12-31"}]}],
    "users": [{"cpf": "111"}, {"cpf": "222"}],
    "consents": [
        {"dataset": "D", "user": "111", "attribute": "cpf", "granted": True},
        {"dataset": "D", "user": "111", "attribute": "nome", "granted": True},
        {"dataset": "D", "user": "222", "attribute": "cpf", "granted": True},
        {"dataset": "D", "user": "222", "attribute": "nome", "granted": False},
    ],
}
CSV = "cpf,nome,sexo\n111,Ana,F\n222,Bia,F\n333,Cid,M\n"


class Case:
    def __init__(self, script, meta=META, extra=()):
        self.d = tempfile.mkdtemp()
        w = lambda n, t: open(os.path.join(self.d, n), "w").write(t)
        w("input.csv", CSV)
        w("etl.py", textwrap.dedent(script))
        w("meta.json", meta if isinstance(meta, str) else json.dumps(meta))
        self.extra = list(extra)

    def run(self, purpose="pesquisa", contract="1", **kw):
        args = [sys.executable, "-m", "aether", "run", "--script", "etl.py", "--dataframe", "df",
                "--purpose", purpose, "--contract", contract, "--identifier", "cpf",
                "--metadata", "meta.json", "--output", "o/r.csv", "--result", "o/r.json",
                "--as-of", "2025-06-30"] + self.extra
        env = dict(os.environ, AETHER_STATE_DIR=self.d)
        self.p = subprocess.run(args, cwd=self.d, capture_output=True, text=True, env=env)
        return self.p.returncode

    def rows(self):
        with open(os.path.join(self.d, "o/r.csv"), newline="") as f:
            return list(csv.DictReader(f))

    def result(self):
        return json.load(open(os.path.join(self.d, "o/r.json")))

    def exists(self, p):
        return os.path.exists(os.path.join(self.d, p))


BASIC = """
import pandas as pd
df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
"""


class T(unittest.TestCase):
    def test_consent_filtering(self):
        c = Case(BASIC); self.assertEqual(c.run(), 0)
        r = {x["cpf"]: x for x in c.rows()}
        self.assertEqual(set(r), {"111", "222"})           # 333 sem consentimento: omitido
        self.assertEqual(r["111"]["nome"], "Ana"); self.assertEqual(r["222"]["nome"], "")
        self.assertEqual(r["111"]["sexo"], "")             # sexo nunca consentido
        self.assertEqual(c.result()["status"], "ok")

    def test_purpose_block(self):
        c = Case(BASIC); self.assertEqual(c.run(purpose="x"), 3)
        self.assertFalse(c.exists("o/r.csv")); self.assertEqual(c.result()["block_reason"], "purpose")

    def test_contract_block_and_order(self):
        c = Case(BASIC); self.assertEqual(c.run(contract="9"), 3)
        self.assertEqual(c.result()["block_reason"], "contract")
        self.assertEqual(c.run(purpose="x", contract="9"), 3)
        self.assertEqual(c.result()["block_reason"], "purpose")

    def test_contract_expired_inclusive(self):
        c = Case(BASIC, extra=["--as-of", "2026-01-01"]); self.assertEqual(c.run(), 3)
        c = Case(BASIC, extra=["--as-of", "2025-12-31"]); self.assertEqual(c.run(), 0)

    def test_dataset_unknown(self):
        c = Case(BASIC, extra=["--dataset", "ZZ"]); self.assertEqual(c.run(), 3)
        self.assertEqual(c.result()["block_reason"], "dataset")

    def test_invalid_metadata(self):
        for m in ("{", json.dumps({"schema_version": "1.0"}),
                  json.dumps(dict(META, consents=[{"dataset": "D", "user": "999", "attribute": "cpf", "granted": True}]))):
            c = Case(BASIC, meta=m); self.assertEqual(c.run(), 2); self.assertFalse(c.exists("o/r.csv"))

    def test_preexisting_output_removed(self):
        c = Case("raise SystemExit(1)\n"); os.makedirs(os.path.join(c.d, "o"))
        open(os.path.join(c.d, "o/r.csv"), "w").write("old")
        self.assertEqual(c.run(), 4); self.assertFalse(c.exists("o/r.csv"))
        self.assertEqual(c.result()["status"], "error")

    def test_errors_exit4(self):
        for s in ("def (:\n", "import pandas as pd\nx = 1\n", "raise ValueError('x')\n", "df = 5\n"):
            self.assertEqual(Case(s).run(), 4, s)

    def test_function_scope_and_main_guard(self):
        c = Case("""
            import pandas as pd
            def main():
                df = pd.read_csv("input.csv", dtype=str)
                df.to_csv("side.csv", index=False)
                return df
            if __name__ == "__main__":
                df = main()
        """); self.assertEqual(c.run(), 0); self.assertEqual(len(c.rows()), 2)
        c = Case("""
            import pandas as pd
            def main():
                df = pd.read_csv("input.csv", dtype=str)
                df["sexo"] = df["sexo"].str.lower()
                df.to_csv("side.csv", index=False)
                print(df.shape)
            if __name__ == "__main__":
                main()
        """); self.assertEqual(c.run(), 0); self.assertEqual(len(c.rows()), 2)
        # leitura após a última modificação vê dado já governado (efeito colateral limpo)
        side = open(os.path.join(c.d, "side.csv")).read()
        self.assertNotIn("333", side); self.assertNotIn("Cid", side)

    def test_oop_attribute(self):
        c = Case("""
            import pandas as pd
            class E:
                def run(self):
                    self.df = pd.read_csv("input.csv", dtype=str)
                    self.df = self.df.dropna()
                    return self.df
            df = E().run()
        """); self.assertEqual(c.run(), 0); self.assertEqual(len(c.rows()), 2)

    def test_multi_dataset_by_structure(self):
        m = json.loads(json.dumps(META))
        m["datasets"].append({"code": "E", "name": "e", "attributes": [{"code": "1", "name": "foo"}],
                              "purposes": [], "contracts": []})
        c = Case(BASIC, meta=m); self.assertEqual(c.run(), 0); self.assertEqual(c.result()["dataset"], "D")

    def test_zero_tuples_header_only(self):
        m = json.loads(json.dumps(META)); m["consents"] = []
        c = Case(BASIC, meta=m); self.assertEqual(c.run(), 0)
        self.assertEqual(open(os.path.join(c.d, "o/r.csv")).read().strip(), "cpf,nome,sexo")

    def test_masked_ids_not_released(self):
        c = Case("import pandas as pd\ndf = pd.DataFrame({'cpf': ['***.1', '2**'], 'nome': ['a', 'b']})\n")
        self.assertEqual(c.run(), 0); self.assertEqual(c.rows(), [])

    def test_contract_version(self):
        p = subprocess.run([sys.executable, "-m", "aether", "--contract-version"], capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (0, "1.1.0\n"))
        p = subprocess.run([sys.executable, "-m", "aether", "run", "--help"], capture_output=True)
        self.assertEqual(p.returncode, 0)
        p = subprocess.run([sys.executable, "-m", "aether", "run", "--bogus"], capture_output=True)
        self.assertEqual(p.returncode, 2)


if __name__ == "__main__":
    unittest.main()
