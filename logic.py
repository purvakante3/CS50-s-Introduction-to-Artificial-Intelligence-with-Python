class Sentence:
    def evaluate(self, model):
        raise Exception("nothing to evaluate")

    def formula(self):
        return ""

    def symbols(self):
        return set()

    def __eq__(self, other):
        return isinstance(other, Sentence) and self.formula() == other.formula()

    def __hash__(self):
        return hash(self.formula())

    def __repr__(self):
        return self.formula()


class Symbol(Sentence):
    def __init__(self, name):
        self.name = name

    def evaluate(self, model):
        try:
            return bool(model[self.name])
        except KeyError:
            raise KeyError(f"Variable {self.name} not in model")

    def formula(self):
        return self.name

    def symbols(self):
        return {self.name}


class Not(Sentence):
    def __init__(self, operand):
        self.operand = operand

    def evaluate(self, model):
        return not self.operand.evaluate(model)

    def formula(self):
        return f"¬{self.operand.formula()}"

    def symbols(self):
        return self.operand.symbols()


class And(Sentence):
    def __init__(self, *conjuncts):
        self.conjuncts = list(conjuncts)

    def evaluate(self, model):
        return all(c.evaluate(model) for c in self.conjuncts)

    def formula(self):
        if len(self.conjuncts) == 1:
            return self.conjuncts[0].formula()
        return "(" + " ∧ ".join(c.formula() for c in self.conjuncts) + ")"

    def symbols(self):
        return set().union(*(c.symbols() for c in self.conjuncts))


class Or(Sentence):
    def __init__(self, *disjuncts):
        self.disjuncts = list(disjuncts)

    def evaluate(self, model):
        return any(d.evaluate(model) for d in self.disjuncts)

    def formula(self):
        if len(self.disjuncts) == 1:
            return self.disjuncts[0].formula()
        return "(" + " ∨ ".join(d.formula() for d in self.disjuncts) + ")"

    def symbols(self):
        return set().union(*(d.symbols() for d in self.disjuncts))


class Implication(Sentence):
    def __init__(self, antecedent, consequent):
        self.antecedent = antecedent
        self.consequent = consequent

    def evaluate(self, model):
        return (not self.antecedent.evaluate(model)) or self.consequent.evaluate(model)

    def formula(self):
        return f"({self.antecedent.formula()} → {self.consequent.formula()})"

    def symbols(self):
        return self.antecedent.symbols().union(self.consequent.symbols())


class Biconditional(Sentence):
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def evaluate(self, model):
        return self.left.evaluate(model) == self.right.evaluate(model)

    def formula(self):
        return f"({self.left.formula()} ↔ {self.right.formula()})"

    def symbols(self):
        return self.left.symbols().union(self.right.symbols())


def model_check(knowledge, query):
    """Return True if knowledge logically entails query."""
    symbols = sorted(knowledge.symbols().union(query.symbols()))

    def check_all(remaining, model):
        if not remaining:
            if knowledge.evaluate(model):
                return query.evaluate(model)
            return True

        symbol = remaining[0]
        rest = remaining[1:]

        model_true = dict(model)
        model_true[symbol] = True

        model_false = dict(model)
        model_false[symbol] = False

        return (check_all(rest, model_true)
                and check_all(rest, model_false))

    return check_all(symbols, {})
