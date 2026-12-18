"""Camada de Execução: executa o script instrumentado no próprio processo."""
from __future__ import annotations

import os
import sys
import types

import pandas as pd

from .errors import OperationalError, PolicyBlock
from .instrument import RT, instrument
from .shadow import GOVERNED_FLAG, Runtime


def execute(script: str, varname: str, rt: Runtime) -> pd.DataFrame:
    try:
        with open(script, "r", encoding="utf-8") as fh:
            source = fh.read()
    except (OSError, UnicodeDecodeError) as e:
        raise OperationalError(f"não foi possível ler o script ({type(e).__name__})")
    try:
        tree, where = instrument(source, script, varname)
        code = compile(tree, script, "exec")
    except (SyntaxError, ValueError) as e:
        raise OperationalError(f"erro de sintaxe no script: {type(e).__name__}")
    rt.injection_point = where

    mod = types.ModuleType("__main__")
    mod.__file__ = os.path.abspath(script)
    mod.__dict__[RT] = rt
    saved = (sys.modules.get("__main__"), sys.argv[:], sys.path[:])
    sys.modules["__main__"] = mod
    sys.argv = [script]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    try:
        exec(code, mod.__dict__)
    except SystemExit as e:
        if e.code not in (None, 0):
            raise OperationalError("script terminou com sys.exit diferente de zero")
    except PolicyBlock:
        raise
    except Exception as e:  # exceção do script
        import traceback
        traceback.print_exc()
        raise OperationalError(f"exceção no script: {type(e).__name__}")
    finally:
        sys.modules["__main__"], sys.argv, sys.path[:] = saved[0], saved[1], saved[2]
        if saved[0] is None:
            sys.modules.pop("__main__", None)

    final = mod.__dict__.get(varname)
    if final is None and rt.last is None:
        raise OperationalError("variável do dataframe ausente")
    if final is not None:
        if not isinstance(final, pd.DataFrame):
            if rt.last is None:
                raise OperationalError("a variável informada não é um DataFrame")
            return rt.last
        # sem ponto de injeção alcançado: governa agora (garantia final); governado: reforça
        return rt.govern(final)
    return rt.last
