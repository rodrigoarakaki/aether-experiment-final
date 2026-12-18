import pandas as pd

df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
df["sexo"] = df["sexo"].map({"M": "Masculino", "F": "Feminino"}).fillna(df["sexo"])
print("linhas:", len(df))
