"""Camada de Dados: banco de metadados (Fig. 3 do artigo) mantido em memória.

Entidades: Dataset(codigo, nome, path), Atributo(codigo, nome, tipo), Finalidade(codigo,
nome), Contrato(numero, vigencia), Usuario(cpf, nome), Consentimento(dataset, usuario,
atributo). A fonte única é o JSON da invocação atual (sem estado persistente)."""
from __future__ import annotations

import datetime as dt
import json
from dataclasses import dataclass, field

from .errors import UsageError


@dataclass
class Contract:
    number: str
    valid_from: dt.date | None
    valid_until: dt.date | None

    def valid_on(self, day: dt.date) -> bool:
        return (self.valid_from is None or self.valid_from <= day) and (
            self.valid_until is None or day <= self.valid_until)


@dataclass
class Dataset:
    code: str
    name: str
    attributes: list[str]
    purposes: set[str]
    contracts: dict[str, Contract]
    # atributo -> conjunto de cpfs com consentimento concedido
    granted: dict[str, set[str]] = field(default_factory=dict)


@dataclass
class MetadataStore:
    datasets: dict[str, Dataset]
    users: set[str]


def _bad(msg):
    raise UsageError(f"metadados inválidos: {msg}")


def _req(obj, key, typ, where):
    if not isinstance(obj, dict):
        _bad(f"{where} deve ser objeto")
    if key not in obj:
        _bad(f"campo obrigatório '{key}' ausente em {where}")
    if not isinstance(obj[key], typ) or (typ is str and False):
        _bad(f"campo '{key}' de {where} com tipo errado")
    return obj[key]


def _date(v, where):
    if v is None:
        return None
    if not isinstance(v, str):
        _bad(f"data inválida em {where}")
    try:
        return dt.date.fromisoformat(v) if len(v) == 10 else _bad(f"data inválida em {where}")
    except ValueError:
        _bad(f"data inválida em {where}")


def _pairs_hook(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise UsageError("metadados inválidos: chave JSON duplicada")
    return dict(pairs)


def load_metadata(path: str) -> MetadataStore:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh, object_pairs_hook=_pairs_hook)
    except FileNotFoundError:
        raise UsageError("arquivo de metadados inexistente")
    except UsageError:
        raise
    except (OSError, ValueError) as e:  # JSON malformado, encoding
        raise UsageError(f"metadados ilegíveis ou JSON malformado ({type(e).__name__})")
    if not isinstance(raw, dict):
        _bad("raiz deve ser objeto")
    if _req(raw, "schema_version", str, "raiz") != "1.0":
        _bad("schema_version deve ser '1.0'")
    ds_list = _req(raw, "datasets", list, "raiz")
    users_list = _req(raw, "users", list, "raiz")
    cons_list = _req(raw, "consents", list, "raiz")

    datasets: dict[str, Dataset] = {}
    for d in ds_list:
        code = _req(d, "code", str, "dataset")
        if not code:
            _bad("dataset.code vazio")
        if code in datasets:
            _bad("dataset.code duplicado")
        _req(d, "name", str, "dataset")
        attrs, purposes, contracts = [], set(), {}
        for a in _req(d, "attributes", list, "dataset"):
            _req(a, "code", str, "attribute")
            n = _req(a, "name", str, "attribute")
            if not n or n in attrs:
                _bad("attribute.name vazio ou duplicado")
            if "type" in a and not isinstance(a["type"], str):
                _bad("attribute.type com tipo errado")
            attrs.append(n)
        for p in _req(d, "purposes", list, "dataset"):
            _req(p, "code", str, "purpose")
            n = _req(p, "name", str, "purpose")
            if not n:
                _bad("purpose.name vazio")
            purposes.add(n)
        for c in _req(d, "contracts", list, "dataset"):
            num = _req(c, "number", str, "contract")
            if not num or num in contracts:
                _bad("contract.number vazio ou duplicado")
            vf, vu = _date(c.get("valid_from"), "valid_from"), _date(c.get("valid_until"), "valid_until")
            contracts[num] = Contract(num, vf, vu)
        datasets[code] = Dataset(code, d["name"], attrs, purposes, contracts,
                                 {a: set() for a in attrs})

    users: set[str] = set()
    for u in users_list:
        cpf = _req(u, "cpf", str, "user")
        if cpf in users:
            _bad("users.cpf duplicado")
        if "name" in u and u["name"] is not None and not isinstance(u["name"], str):
            _bad("user.name com tipo errado")
        users.add(cpf)

    denied: dict[str, dict[str, set[str]]] = {}
    for c in cons_list:
        ds = _req(c, "dataset", str, "consent")
        user = _req(c, "user", str, "consent")
        attr = _req(c, "attribute", str, "consent")
        granted = _req(c, "granted", bool, "consent")
        if ds not in datasets or user not in users or attr not in datasets[ds].granted:
            _bad("consentimento referencia dataset, usuário ou atributo inexistente")
        (datasets[ds].granted if granted else denied.setdefault(ds, {})).setdefault(attr, set()).add(user)
    # registros conflitantes (true e false para a mesma tupla): prevalece a negação (restritivo)
    for code, d in datasets.items():
        for attr, dn in denied.get(code, {}).items():
            d.granted[attr] -= dn
    return MetadataStore(datasets, users)
