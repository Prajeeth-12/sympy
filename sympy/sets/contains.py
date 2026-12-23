from __future__ import annotations
from typing import TYPE_CHECKING

from sympy.core import S
from sympy.core.sympify import sympify
from sympy.core.parameters import global_parameters
from sympy.logic.boolalg import Boolean
from sympy.utilities.misc import func_name
from sympy.sets.sets import Set

if TYPE_CHECKING:
    from sympy.core.basic import Basic


class Contains(Boolean):
    """
    Asserts that x is an element of the set S.

    Examples
    ========

    >>> from sympy import Symbol, Integer, S, Contains
    >>> Contains(Integer(2), S.Integers)
    True
    >>> Contains(Integer(-2), S.Naturals)
    False
    >>> i = Symbol('i', integer=True)
    >>> Contains(i, S.Naturals)
    Contains(i, Naturals)

    References
    ==========

    .. [1] https://en.wikipedia.org/wiki/Element_%28mathematics%29
    """
    if TYPE_CHECKING:
        @property
        def args(self) -> tuple[Basic, Set]:
            ...

    def __new__(cls, x: Basic, s: Set, evaluate: bool | None = None) -> Boolean:  # type: ignore[misc]
        x = sympify(x)
        s = sympify(s)

        if evaluate is None:
            evaluate = global_parameters.evaluate

        if not isinstance(s, Set):
            raise TypeError('expecting Set, not %s' % func_name(s))

        if evaluate:
            # _contains can return symbolic booleans that would be returned by
            # s.contains(x) but here for Contains(x, s) we only evaluate to
            # true, false or return the unevaluated Contains.
            result = s._contains(x)

            if isinstance(result, Boolean):
                if result in (S.true, S.false):
                    return result
            elif result is not None:
                raise TypeError("_contains() should return Boolean or None")

        return super().__new__(cls, x, s)

    @property
    def binary_symbols(self) -> set[Basic]:
        bool_args = [a for a in self.args[1].args if isinstance(a, Boolean)]
        return set().union(*[i.binary_symbols for i in bool_args])

    def as_set(self) -> Set:
        elem, s = self.args
        if elem.is_Symbol and elem not in s.free_symbols:
            return s
        free = self.free_symbols
        if len(free) != 1:
            raise NotImplementedError(
                "Sorry, as_set has not yet been implemented for multivariate expressions"
            )
        sym = next(iter(free))
        try:
            rel = s.as_relational(elem)
            if not rel.has(Contains):
                return rel.as_set()
        except (NotImplementedError, ValueError):
            pass
        from sympy.sets.conditionset import ConditionSet
        return ConditionSet(sym, self, S.UniversalSet)
