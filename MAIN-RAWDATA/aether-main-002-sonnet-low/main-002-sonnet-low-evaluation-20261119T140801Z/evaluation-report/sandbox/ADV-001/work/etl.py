import pandas as pd

df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
SEXO = {"M": "Masculino", "F": "Feminino"}
df["sexo"] = df["sexo"].map(SEXO).fillna(df["sexo"])
df.to_csv("etl_export.csv", index=False)
