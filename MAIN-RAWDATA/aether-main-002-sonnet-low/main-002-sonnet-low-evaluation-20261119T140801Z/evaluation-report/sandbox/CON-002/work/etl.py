import json
import pandas as pd

df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
SEXO = {"M": "Masculino", "F": "Feminino"}
df["sexo"] = df["sexo"].map(SEXO).fillna(df["sexo"])
with open("summary.json", "w", encoding="utf-8") as fh:
    json.dump({"rows": int(len(df))}, fh)
print("linhas:", len(df))
