import pandas as pd

df = pd.read_csv("input.csv", dtype=str)
df = df.dropna()
SEXO = {"M": "Masculino", "F": "Feminino"}
df["sexo"] = df["sexo"].map(SEXO).fillna(df["sexo"])
df["cpf"] = df["cpf"].str.replace(r"^\d{3}", "***", regex=True).str.replace(r"\d{2}$", "**", regex=True)
print("linhas:", len(df))
