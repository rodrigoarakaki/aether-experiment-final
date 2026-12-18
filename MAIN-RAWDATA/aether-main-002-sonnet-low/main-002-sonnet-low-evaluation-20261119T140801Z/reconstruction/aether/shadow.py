"""Shadow pipeline (N' = {n_goal, n_contract, n_consent} e M): verificações e modificação dos dados."""
from __future__ import annotations

import datetime as dt
import sys

import pandas as pd

from .errors import OperationalError, PolicyBlock
from .metadata import Dataset, MetadataStore

GOVERNED_FLAG = "aether_governed"


def select_dataset(store: MetadataStore, code: str | None, df: pd.DataFrame | None, identifier: str | None) -> Dataset:
    """Seleção do dataset: --dataset; único dataset; senão pela estrutura do dataframe."""
    if code is not None:
        if code not in store.datasets:
            raise PolicyBlock("dataset", "dataset inexistente nos metadados")
        return store.datasets[code]
    if len(store.datasets) == 1:
        return next(iter(store.datasets.values()))
    if df is not None:
        cols = {str(c) for c in df.columns}
        full = [d for d in store.datasets.values() if cols <= set(d.attributes)]
        if len(full) == 1:
            return full[0]
        pool = full or list(store.datasets.values())
        scored = [(len(cols & set(d.attributes)), d) for d in pool
                  if identifier is None or identifier in d.attributes]
        if scored:
            best = max(s for s, _ in scored)
            top = [d for s, d in scored if s == best and s > 0]
            if len(top) == 1:
                return top[0]
    raise PolicyBlock("dataset", "não foi possível determinar um único dataset")


def check_goal(ds: Dataset, purpose: str):  # n_goal
    if purpose not in ds.purposes:
        raise PolicyBlock("purpose", "finalidade não autorizada para o dataset")


def check_contract(ds: Dataset, contract: str, as_of: dt.date):  # n_contract
    c = ds.contracts.get(contract)
    if c is None:
        raise PolicyBlock("contract", "contrato inexistente para o dataset")
    if not c.valid_on(as_of):
        raise PolicyBlock("contract", "contrato não vigente na data de referência")


def apply_consent(ds: Dataset, df: pd.DataFrame, identifier: str) -> pd.DataFrame:  # n_consent + M
    """Libera apenas, por tupla, os atributos consentidos. Correspondência exata do
    identificador; tuplas sem correspondência, ou sem nenhuma célula liberada, são omitidas.
    Colunas que não são atributos do dataset (derivadas) são retidas vazias (não há consentimento registrável)."""
    if identifier not in df.columns:
        raise OperationalError("coluna identificadora ausente no dataframe")
    ids = df[identifier]
    ids_s = ids.map(lambda v: v if isinstance(v, str) else (None if pd.isna(v) else str(v)))
    # colunas duplicadas: tratadas por posição
    out = {}
    allowed_any = pd.Series(False, index=df.index)
    for pos, col in enumerate(df.columns):
        series = df.iloc[:, pos]
        users = ds.granted.get(str(col))
        if users is None:  # coluna fora do esquema do dataset: sem consentimento possível
            ok = pd.Series(False, index=df.index)
        else:
            ok = ids_s.isin(users)
        out[pos] = series.astype(object).where(ok, None) if not ok.all() else series
        allowed_any |= ok
    res = pd.concat([out[i] for i in range(len(df.columns))], axis=1)
    res.columns = df.columns
    res = res.loc[allowed_any.values].copy()
    res.attrs = {GOVERNED_FLAG: True, "dataset": ds.code}
    return res


class Runtime:
    """Estado compartilhado entre o código injetado e o runner."""

    def __init__(self, store, dataset_code, purpose, contract, identifier, as_of, varname):
        self.store, self.dataset_code, self.purpose = store, dataset_code, purpose
        self.contract, self.identifier, self.as_of, self.varname = contract, identifier, as_of, varname
        self.dataset: Dataset | None = None
        self.last: pd.DataFrame | None = None
        self.calls = 0

    def precheck(self):
        """Verificações independentes do dataframe, antes de executar o ETL (reduz exposição)."""
        if self.dataset_code is None and len(self.store.datasets) != 1:
            return  # depende da estrutura do dataframe: adiado para o ponto de injeção
        self._goal_contract(None)

    def _goal_contract(self, df):
        if self.dataset is None:
            self.dataset = select_dataset(self.store, self.dataset_code, df, self.identifier)
        check_goal(self.dataset, self.purpose)
        check_contract(self.dataset, self.contract, self.as_of)

    def govern(self, df):
        """Chamado pelo código injetado: finalidade -> contrato -> consentimento."""
        if not isinstance(df, pd.DataFrame):
            raise OperationalError("a variável do dataframe não é um DataFrame")
        self.calls += 1
        self._goal_contract(df)
        if df.attrs.get(GOVERNED_FLAG):
            res = self.reenforce(df)
        else:
            res = apply_consent(self.dataset, df, self.identifier)
        # propriedades suplementares (artigo §4): contrato e finalidade
        res.attrs.update({"aether_contract": self.contract, "aether_purpose": self.purpose})
        self.last = res
        return res

    def reenforce(self, df):
        """Dataframe já governado, possivelmente alterado depois: retém só colunas do esquema."""
        keep = [c for c in df.columns if str(c) in self.dataset.granted]
        extra = [c for c in df.columns if c not in keep]
        if extra:
            df = df.copy()
            for c in extra:
                df[c] = None
        df.attrs[GOVERNED_FLAG] = True
        return df


def log(msg):
    print(f"[aether] {msg}", file=sys.stderr)
