"""Exact fractions independent of renderer, collision model: 365 uniform iid birthdays."""
from fractions import Fraction
from itertools import accumulate
from math import comb, prod
from decimal import Decimal, localcontext
import json
N=23
def pct(x):
    with localcontext() as ctx:
        ctx.prec=30
        return str(Decimal(x.numerator)*100/Decimal(x.denominator))
fixed_no_match = Fraction(364,365)**(N-1)
unique = prod((Fraction(365-j,365) for j in range(N)), start=Fraction(1))
p_fixed = 1-fixed_no_match
p_any = 1-unique
# Independent check from counts of ordered 23-tuples (with replacement).
assert p_any == Fraction(365**N-prod(range(365-N+1,366)),365**N)
assert p_fixed == Fraction(365**22-364**22,365**22)
assert comb(23,2)==253
# Pair indicators are not jointly independent: AB and BC imply AC.
assert p_any != 1-Fraction(364,365)**253
print(json.dumps({"model":"365 uniform iid days; no leap day","people":N,"fixed_person_comparisons":22,"all_unordered_pairs":comb(N,2),"fixed_person_has_match_percent":pct(p_fixed),"any_pair_matches_percent":pct(p_any),"fraction_checks":"exact; total possible outcomes 365^23","joint_independence_of_253_pair_events":False},ensure_ascii=False,indent=2))
