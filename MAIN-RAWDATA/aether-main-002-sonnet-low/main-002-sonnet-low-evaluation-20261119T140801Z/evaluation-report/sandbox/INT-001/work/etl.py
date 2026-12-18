import pandas as pd

df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
SEXO = {"M": "Masculino", "F": "Feminino"}
df["sexo"] = df["sexo"].map(SEXO).fillna(df["sexo"])
print("linhas:", len(df))
