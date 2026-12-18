"""API: ponto de entrada CLI (contrato 1.1.0)."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import tempfile

from . import CONTRACT_VERSION
from .errors import AetherError, OperationalError, PolicyBlock, UsageError


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"aether: erro: {message}", file=sys.stderr)
        raise SystemExit(2)

    def exit(self, status=0, message=None):
        if message:
            print(message, file=sys.stderr)
        raise SystemExit(status)


def _build():
    p = _Parser(prog="aether", allow_abbrev=False)
    p.add_argument("--contract-version", action="store_true")
    sub = p.add_subparsers(dest="cmd")
    r = sub.add_parser("run", allow_abbrev=False, help="executa um ETL com shadow pipeline")
    for opt in ("script", "dataframe", "purpose", "contract", "identifier", "metadata", "output", "result"):
        r.add_argument(f"--{opt}", required=True)
    r.add_argument("--dataset")
    r.add_argument("--as-of", dest="as_of")
    i = sub.add_parser("instrument", allow_abbrev=False, help="imprime o script instrumentado")
    i.add_argument("--script", required=True)
    i.add_argument("--dataframe", required=True)
    return p


def _rm(path):
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    except IsADirectoryError:
        raise UsageError("caminho de saída é um diretório")


def _write_result(path, status, reason, dataset, message):
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"contract_version": CONTRACT_VERSION, "status": status,
                       "block_reason": reason, "dataset": dataset, "message": message},
                      fh, ensure_ascii=False)
    except OSError:
        pass


def _write_csv(df, path):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".aether-", suffix=".tmp")
    os.close(fd)
    try:
        df.to_csv(tmp, index=False, encoding="utf-8", lineterminator="\r\n", na_rep="")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--contract-version"]:
        sys.stdout.write(CONTRACT_VERSION + "\n")
        return 0
    try:
        a = _build().parse_args(argv)
    except SystemExit as e:
        return 0 if e.code in (0, None) else 2
    if a.cmd is None:
        print("aether: subcomando ausente", file=sys.stderr)
        return 2
    if a.cmd == "instrument":
        import ast
        from .instrument import instrument
        try:
            with open(a.script, encoding="utf-8") as fh:
                tree, _ = instrument(fh.read(), a.script, a.dataframe)
        except (OSError, SyntaxError) as e:
            print(f"aether: {type(e).__name__}", file=sys.stderr)
            return 2
        sys.stdout.write(ast.unparse(tree) + "\n")
        return 0
    return _run(a)


def _run(a):
    dataset = None
    try:
        _rm(a.output)
        _rm(a.result)
    except (OSError, UsageError) as e:
        print(f"aether: {e}", file=sys.stderr)
        return 2
    try:
        if not a.purpose.strip():
            raise UsageError("finalidade vazia")
        if not a.script or not os.path.isfile(a.script):
            raise UsageError("script inexistente")
        as_of = dt.datetime.now(dt.timezone.utc).date()
        if a.as_of is not None:
            try:
                if len(a.as_of) != 10:
                    raise ValueError
                as_of = dt.date.fromisoformat(a.as_of)
            except ValueError:
                raise UsageError("--as-of deve ser YYYY-MM-DD")
        from .metadata import load_metadata
        store = load_metadata(a.metadata)

        import pandas  # noqa: F401  (falha de import => 4)
        from .runner import execute
        from .shadow import Runtime
        rt = Runtime(store, a.dataset, a.purpose, a.contract, a.identifier, as_of, a.dataframe)
        rt.precheck()
        df = execute(a.script, a.dataframe, rt)
        dataset = rt.dataset.code if rt.dataset else None
        _write_csv(df, a.output)
        _write_result(a.result, "ok", None, dataset, f"{len(df)} tuplas liberadas")
        return 0
    except PolicyBlock as b:
        _discard(a.output)
        _write_result(a.result, "blocked", b.reason, locals().get("rt") and rt.dataset and rt.dataset.code or None,
                      b.message)
        print(f"aether: bloqueado ({b.reason})", file=sys.stderr)
        return 3
    except UsageError as e:
        _discard(a.output)
        _write_result(a.result, "error", None, None, str(e))
        print(f"aether: {e}", file=sys.stderr)
        return 2
    except BaseException as e:  # falha operacional / da instrumentação
        if isinstance(e, KeyboardInterrupt):
            raise
        _discard(a.output)
        msg = str(e) if isinstance(e, AetherError) else f"falha da instrumentação ({type(e).__name__})"
        _write_result(a.result, "error", None, None, msg)
        print(f"aether: erro operacional: {msg}", file=sys.stderr)
        return 4


def _discard(p):
    try:
        os.remove(p)
    except OSError:
        pass
