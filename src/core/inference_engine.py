"""Generic rule engine: forward chaining (with conflict resolution) and backward chaining.

Facts are tuples: ("completed", "CS.101"). Variables are strings starting with "?".
Conditions: a pattern; ("not", pattern); or ("test", description, function(bindings)).
"""
from dataclasses import dataclass

def is_var(x):
    return isinstance(x, str) and x.startswith("?")

def substitute(pattern, b):
    return tuple(b.get(t, t) if is_var(t) else t for t in pattern)

def unify(pattern, fact, b):
    if len(pattern) != len(fact):
        return None
    b = dict(b)
    for p, f in zip(pattern, fact):
        if is_var(p):
            if b.setdefault(p, f) != f:
                return None
        elif p != f:
            return None
    return b

def show(fact):
    return f"{fact[0]}({', '.join(map(str, fact[1:]))})"

@dataclass(frozen=True)
class Rule:
    name: str
    conditions: tuple
    conclusion: tuple
    description: str
    stratum: int = 1          # negation is only evaluated over lower, completed strata
    salience: int = 0         # conflict resolution: higher wins
    exclusive: bool = False   # only one conclusion per first argument

@dataclass
class Derivation:
    fact: tuple
    rule: Rule
    support: list             # human-readable condition results
    premises: list            # positive premise facts
    overridden: tuple = ()    # competing rules that lost conflict resolution

class InferenceEngine:
    def __init__(self, rules):
        self.rules = list(rules)

    # ---------- forward chaining ----------
    def _match(self, conditions, facts, b, support, premises):
        if not conditions:
            yield b, support, premises
            return
        head, rest = conditions[0], conditions[1:]
        if head[0] == "not":
            goal = substitute(head[1], b)
            if not any(unify(goal, f, {}) is not None for f in facts.get(goal[0], ())):
                yield from self._match(rest, facts, b, support + [f"no fact matches {show(goal)}"], premises)
        elif head[0] == "test":
            if head[2](b):
                yield from self._match(rest, facts, b, support + [head[1].format(**{k[1:]: v for k, v in b.items()})], premises)
        else:
            for fact in list(facts.get(head[0], ())):
                nb = unify(head, fact, b)
                if nb is not None:
                    yield from self._match(rest, facts, nb, support + [show(fact)], premises + [fact])

    def forward(self, initial_facts):
        facts, derivations, trace = {}, {}, []
        for f in initial_facts:
            facts.setdefault(f[0], {})[f] = None
        for stratum in sorted({r.stratum for r in self.rules}):
            layer = [(i, r) for i, r in enumerate(self.rules) if r.stratum == stratum]
            while True:
                agenda = []
                for order, rule in layer:
                    for b, support, premises in self._match(rule.conditions, facts, {}, [], []):
                        fact = substitute(rule.conclusion, b)
                        if fact in facts.get(fact[0], {}):
                            continue
                        if rule.exclusive and any(f[1] == fact[1] for f in facts.get(fact[0], {})):
                            continue
                        # salience, then specificity, then declaration order
                        agenda.append(((-rule.salience, -len(rule.conditions), order, str(fact)),
                                       fact, rule, support, premises))
                if not agenda:
                    break
                agenda.sort(key=lambda a: a[0])
                _, fact, rule, support, premises = agenda[0]
                lost = tuple(sorted({a[2].name for a in agenda[1:]
                                     if rule.exclusive and a[2].exclusive and a[1][1] == fact[1] and a[2].name != rule.name}))
                facts.setdefault(fact[0], {})[fact] = None
                derivations[fact] = Derivation(fact, rule, support, premises, lost)
                trace.append(derivations[fact])
        return facts, derivations, trace

    # ---------- backward chaining ----------
    def prove(self, goal, initial_facts, _depth=0):
        """Yield (bindings, proof) for each way to prove goal. Negation is failure to prove."""
        if _depth > 60:
            raise RecursionError("Backward chaining depth limit reached")
        base = list(initial_facts)
        for fact in base:
            b = unify(goal, fact, {})
            if b is not None:
                yield b, {"goal": show(fact), "by": "given fact", "children": []}
        for n, rule in enumerate(self.rules):
            if rule.conclusion[0] != goal[0] or len(rule.conclusion) != len(goal):
                continue
            # bind rule variables from the goal's constants
            seed = {}
            for head, want in zip(rule.conclusion, goal):
                if not is_var(want):
                    if is_var(head):
                        seed[head] = want
                    elif head != want:
                        break
            else:
                for b, children in self._solve(rule.conditions, base, seed, _depth):
                    fact = substitute(rule.conclusion, b)
                    out = unify(goal, fact, {})
                    if out is not None:
                        yield out, {"goal": show(fact), "by": rule.name, "why": rule.description, "children": children}

    def _solve(self, conditions, base, b, depth):
        if not conditions:
            yield b, []
            return
        head, rest = conditions[0], conditions[1:]
        if head[0] == "not":
            goal = substitute(head[1], b)
            if next(self.prove(goal, base, depth + 1), None) is None:
                node = {"goal": "not " + show(goal), "by": "cannot be proven", "children": []}
                for nb, kids in self._solve(rest, base, b, depth):
                    yield nb, [node] + kids
        elif head[0] == "test":
            if head[2](b):
                node = {"goal": head[1].format(**{k[1:]: v for k, v in b.items()}), "by": "computed check", "children": []}
                for nb, kids in self._solve(rest, base, b, depth):
                    yield nb, [node] + kids
        else:
            for sub, proof in self.prove(substitute(head, b), base, depth + 1):
                nb = dict(b)
                goal = substitute(head, b)
                nb.update({k: v for k, v in sub.items() if k in goal})
                for fb, kids in self._solve(rest, base, nb, depth):
                    yield fb, [proof] + kids
