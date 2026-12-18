import pandas as pd

df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
SEXO = {"M": "Masculino", "F": "Feminino"}
df["sexo"] = df["sexo"].map(SEXO).fillna(df["sexo"])
print("limpeza concluida")
df = df.reset_index(drop=True)
