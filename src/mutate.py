"""Semantics-preserving SMT-LIB2 mutations: assertion shuffling, symbol renaming, and their composition.

Reimplemented in Python from the behaviour of mariposa src/smt2action/src/query_mutate.rs (MIT, commit 8646e7b).
Shuffling permutes asserts inside each contiguous run of top-level assert commands, as the upstream default does.
Renaming applies one bijection over every symbol introduced by a top-level declaration; the same token is
replaced everywhere (including bound occurrences that reuse the name), so the result is an alpha-variant.
Datatype constructors and selectors are not renamed; upstream renames them too.
"""
import random
import re

DECL_HEADS = ("declare-fun", "declare-const", "define-fun", "define-fun-rec", "declare-sort", "define-sort")
TOKEN = re.compile(r'\s+|;[^\n]*|"(?:[^"]|"")*"|\|[^|]*\||[()]|[^\s()";|]+')


def tokenize(text):
    pos, out = 0, []
    while pos < len(text):
        m = TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"cannot tokenize at offset {pos}")
        out.append(m.group(0))
        pos = m.end()
    return out


def split_commands(text):
    """Return top-level commands as strings, dropping whitespace and comments between them."""
    commands, depth, current = [], 0, []
    for tok in tokenize(text):
        if depth == 0 and (tok.isspace() or tok.startswith(";")):
            continue
        current.append(tok)
        if tok == "(":
            depth += 1
        elif tok == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("unbalanced parentheses")
            if depth == 0:
                commands.append("".join(current))
                current = []
    if depth != 0 or current:
        raise ValueError("unterminated command")
    return commands


def _head(command):
    toks = [t for t in tokenize(command) if not t.isspace() and not t.startswith(";")]
    return toks[1] if len(toks) > 1 else ""


def shuffle(commands, seed):
    rng = random.Random(seed)
    out, run = [], []
    for cmd in commands + [None]:
        if cmd is not None and _head(cmd) == "assert":
            run.append(cmd)
            continue
        rng.shuffle(run)
        out.extend(run)
        run = []
        if cmd is not None:
            out.append(cmd)
    return out


def _key(tok):
    """|abc| and abc are the same SMT-LIB symbol."""
    return tok[1:-1] if len(tok) > 1 and tok[0] == "|" and tok[-1] == "|" else tok


def declared_symbols(commands):
    names = []
    for cmd in commands:
        toks = [t for t in tokenize(cmd) if not t.isspace() and not t.startswith(";")]
        if len(toks) > 2 and toks[1] in DECL_HEADS and toks[2] not in ("(", ")"):
            names.append(_key(toks[2]))
    return list(dict.fromkeys(names))


def rename(commands, seed):
    names = declared_symbols(commands)
    rng = random.Random(seed)
    order = list(range(len(names)))
    rng.shuffle(order)
    existing = set()
    for cmd in commands:
        existing.update(_key(t) for t in tokenize(cmd))
    mapping, i = {}, 0
    for name, k in zip(names, order):
        while True:
            fresh = f"mp{seed % 997}_{k}_{i}"
            i += 1
            if fresh not in existing:
                break
        mapping[name] = fresh
    return ["".join(mapping.get(_key(t), t) for t in tokenize(cmd)) for cmd in commands]


def mutate(text, method, seed):
    commands = split_commands(text)
    if method == "shuffle":
        commands = shuffle(commands, seed)
    elif method == "rename":
        commands = rename(commands, seed)
    elif method == "combined":
        commands = rename(shuffle(commands, seed), seed + 1_000_003)
    elif method not in ("reseed", "original"):
        raise ValueError(method)
    return "\n".join(commands) + "\n"
