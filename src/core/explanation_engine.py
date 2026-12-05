"""Turns derivations and proofs into explanations."""
from .inference_engine import show

def chain(derivations, fact, seen=None):
    """Ordered list of reasoning steps that lead to a derived fact."""
    seen = set() if seen is None else seen
    d = derivations.get(fact)
    if d is None or fact in seen:
        return []
    seen.add(fact)
    steps = [s for p in d.premises for s in chain(derivations, p, seen)]
    steps.append({"rule": d.rule.name, "description": d.rule.description, "facts": d.support,
                  "conclusion": show(fact), "overridden": list(d.overridden)})
    return steps

def proof_text(node, indent=0):
    lines = [f"{'  ' * indent}{node['goal']}   [{node['by']}]"]
    for child in node["children"]:
        lines += proof_text(child, indent + 1).split("\n")
    return "\n".join(lines)
