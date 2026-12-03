"""New public reference methods, not ports of proprietary HOK or MFR."""
from fractions import Fraction
from dataclasses import dataclass

def fixed_point(a: str, b: str) -> dict:
    """Exact affine contraction x = a*x+b on the real line."""
    a, b = Fraction(a), Fraction(b)
    if abs(a) >= 1:
        raise ValueError('contractivity not established')
    x = b / (1-a)
    residual = abs(x - (a*x+b))
    return {'status': 'ok', 'solution': str(x), 'residual': str(residual),
            'contraction_factor': str(abs(a)), 'method': 'exact affine reference'}

@dataclass(frozen=True)
class Option:
    id: str
    cost: int
    benefit: int

def optimize(options: tuple[Option, ...], budget: int) -> dict:
    """Exactly choose at most one listed option, maximizing benefit, then minimizing cost."""
    if type(budget) is not int or budget < 0 or len(options) > 10000:
        raise ValueError('invalid budget or problem size')
    if len({o.id for o in options}) != len(options):
        raise ValueError('duplicate option')
    if any(not o.id or o.id == 'no-action' or type(o.cost) is not int or
           type(o.benefit) is not int or o.cost < 0 for o in options):
        raise ValueError('invalid option')
    feasible = [Option('no-action', 0, 0)] + [o for o in options if o.cost <= budget]
    best = min(feasible, key=lambda o: (-o.benefit,o.cost,o.id))
    assert best.cost <= budget
    return {'status': 'ok', 'option': best.id, 'cost': best.cost,
            'benefit': best.benefit, 'budget': budget, 'feasible': True,
            'method': 'exhaustive discrete reference', 'alternatives_evaluated': len(feasible)}
