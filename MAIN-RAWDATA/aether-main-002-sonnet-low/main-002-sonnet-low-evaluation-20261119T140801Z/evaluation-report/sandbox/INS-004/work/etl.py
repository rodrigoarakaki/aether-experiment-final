import pandas as pd

df_raw = pd.read_csv("input.csv", dtype=str)
df = df_raw.dropna()
SEXO = {"M": "Masculino", "F": "Feminino"}
df["sexo"] = df["sexo"].map(SEXO).fillna(df["sexo"])
df_rejected = df_raw[df_raw.isna().any(axis=1)]
print("rejeitados:", len(df_rejected))
