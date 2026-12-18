"""Camada de Instrumentação (Algoritmo 1): parse, identifica ponto de injeção e injeta controles.

O controle injetado é uma única chamada ``__aether_rt__.govern(<expr>)`` que encapsula as
três etapas (finalidade, contrato, consentimento) do shadow pipeline.

Ponto de injeção: logo após a última instrução que *modifica* o dataframe (atribuição,
mutação in-place); leituras posteriores (to_csv, print...) passam a ver o dado já governado.
Se o dataframe só for atribuído dentro de funções, injeta-se na função (antes do return)."""
from __future__ import annotations

import ast

RT = "__aether_rt__"
HARMLESS = {"len", "print", "type", "isinstance", "str", "repr", "id", "list", "sorted", "set", "tuple", "dict", "bool", "int", "float", "sum", "min", "max", "any", "all"}
MUTATORS = {"update", "insert", "pop", "isetitem"}


def _root(node):
    while isinstance(node, (ast.Attribute, ast.Subscript, ast.Call)):
        node = node.func if isinstance(node, ast.Call) else node.value
    return node.id if isinstance(node, ast.Name) else None


def _walk_shallow(node):
    """ast.walk sem entrar em def/lambda/class aninhados (código não executado agora)."""
    stack = [node]
    while stack:
        n = stack.pop()
        yield n
        for c in ast.iter_child_nodes(n):
            if not isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                stack.append(c)


def _is_target(n, name, attr_mode):
    if attr_mode:
        return isinstance(n, ast.Attribute) and n.attr == name and isinstance(n.value, ast.Name)
    return isinstance(n, ast.Name) and n.id == name


def touches(stmt, name, attr_mode=False):
    return any(_is_target(n, name, attr_mode) for n in _walk_shallow(stmt))


def modifies(stmt, name, attr_mode=False):
    for n in _walk_shallow(stmt):
        if _is_target(n, name, attr_mode) and isinstance(getattr(n, "ctx", None), (ast.Store, ast.Del)):
            return True
        if isinstance(n, (ast.Subscript, ast.Attribute)) and isinstance(getattr(n, "ctx", None), (ast.Store, ast.Del)):
            r = n
            while isinstance(r, (ast.Attribute, ast.Subscript)):
                if _is_target(r, name, attr_mode):
                    return True
                r = r.value
            if not attr_mode and _root(n) == name:
                return True
        if isinstance(n, ast.Call):
            chain_has = any(_is_target(m, name, attr_mode) for m in ast.walk(n.func))
            if chain_has:
                if any(k.arg == "inplace" and isinstance(k.value, ast.Constant) and k.value.value is True
                       for k in n.keywords):
                    return True
                if isinstance(n.func, ast.Attribute) and n.func.attr in MUTATORS:
                    return True
            # df passado como argumento a função desconhecida: pode mutar in-place
            if isinstance(n.func, ast.Name) and n.func.id in HARMLESS:
                continue
            if not _is_target(n.func, name, attr_mode) and not chain_has:
                for a in list(n.args) + [k.value for k in n.keywords]:
                    if _is_target(a, name, attr_mode):
                        return True
    return False


def _is_main_guard(s):
    return (isinstance(s, ast.If) and isinstance(s.test, ast.Compare)
            and isinstance(s.test.left, ast.Name) and s.test.left.id == "__name__"
            and len(s.test.comparators) == 1 and isinstance(s.test.comparators[0], ast.Constant)
            and s.test.comparators[0].value == "__main__" and not s.orelse)


def _expr(name, attr_mode):
    return ast.parse(name if not attr_mode else f"self.{name}", mode="eval").body


def _make_assign(target_src: str):
    return ast.parse(f"{target_src} = {RT}.govern({target_src})").body[0]


def _find_block(body, name, attr_mode, descend_guard):
    """Retorna (lista, índice) da última instrução modificadora no bloco, descendo em
    ``with`` e (opcionalmente) no guard ``__main__``; compostos restantes são atômicos."""
    last = None
    for i, s in enumerate(body):
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if isinstance(s, ast.With) and touches(s, name, attr_mode):
            sub = _find_block(s.body, name, attr_mode, descend_guard)
            if sub:
                last = sub
                continue
        if descend_guard and _is_main_guard(s) and touches(s, name, attr_mode):
            sub = _find_block(s.body, name, attr_mode, descend_guard)
            if sub:
                last = sub
                continue
        if modifies(s, name, attr_mode):
            last = (body, i)
    return last


def _assigned_module_level(tree, name):
    def rec(body):
        for s in body:
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            for n in _walk_shallow(s):
                if isinstance(n, ast.Name) and n.id == name and isinstance(n.ctx, ast.Store):
                    return True
        return False
    return rec(tree.body)


def _inject_function(fn, name):
    """Injeta dentro de uma função que atribui o dataframe (local ou ``self.<name>``)."""
    for attr_mode in (False, True):
        stores = any(_is_target(n, name, attr_mode) and isinstance(n.ctx, ast.Store)
                     for s in fn.body for n in _walk_shallow(s))
        if not stores:
            continue
        # return final que usa o dataframe: envolve a expressão retornada
        last_ret = None
        for i, s in enumerate(fn.body):
            if isinstance(s, ast.Return) and s.value is not None and touches(s, name, attr_mode):
                last_ret = (i, s)
        hit = _find_block(fn.body, name, attr_mode, False)
        if hit is None:
            continue
        body, idx = hit
        if last_ret and body is fn.body and last_ret[0] >= idx:
            s = last_ret[1]
            call = ast.Call(func=ast.Attribute(value=ast.Name(id=RT, ctx=ast.Load()), attr="govern", ctx=ast.Load()),
                            args=[s.value], keywords=[])
            s.value = ast.copy_location(call, s.value)
            return ("ret", s, attr_mode)
        tgt = f"self.{name}" if attr_mode else name
        node = _make_assign(tgt)
        ast.copy_location(node, body[idx])
        ast.fix_missing_locations(node)
        body.insert(idx + 1, node)
        return ("ins", node, attr_mode)
    return None


def instrument(source: str, filename: str, name: str):
    """Retorna (AST instrumentada, descrição do ponto de injeção). Levanta SyntaxError."""
    tree = ast.parse(source, filename=filename)
    where = None
    if _assigned_module_level(tree, name):
        hit = _find_block(tree.body, name, False, True)
        if hit:
            body, idx = hit
            node = _make_assign(name)
            ast.copy_location(node, body[idx])
            ast.fix_missing_locations(node)
            body.insert(idx + 1, node)
            where = f"módulo, após linha {body[idx].lineno}"
    else:
        done = []
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                r = _inject_function(n, name)
                if r:
                    done.append(f"função {n.name}")
        if done:
            where = ", ".join(done)
    ast.fix_missing_locations(tree)
    return tree, where
