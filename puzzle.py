from logic import And, Or, Not, Implication, Biconditional, Symbol, model_check

# Propositional symbols
AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")
BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")
CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")


# Puzzle 0
# A says: "I am both a knight and a knave."
knowledge0 = And(
    Or(AKnight, AKnave),
    Not(And(AKnight, AKnave)),
    Biconditional(AKnight, And(AKnight, AKnave))
)


# Puzzle 1
# A says: "We are both knaves."
# B says nothing.
knowledge1 = And(
    Or(AKnight, AKnave),
    Not(And(AKnight, AKnave)),
    Or(BKnight, BKnave),
    Not(And(BKnight, BKnave)),
    Biconditional(AKnight, And(AKnave, BKnave))
)


# Puzzle 2
# A says: "We are the same kind."
# B says: "We are of different kinds."
knowledge2 = And(
    Or(AKnight, AKnave),
    Not(And(AKnight, AKnave)),
    Or(BKnight, BKnave),
    Not(And(BKnight, BKnave)),
    Biconditional(AKnight, Or(And(AKnight, BKnight), And(AKnave, BKnave))),
    Biconditional(BKnight, Or(And(AKnight, BKnave), And(AKnave, BKnight)))
)


# Puzzle 3
# A says either "I am a knight" or "I am a knave", but we do not know which.
# B says: "A said 'I am a knave'."
# B then says: "C is a knave."
# C says: "A is a knight."
knowledge3 = And(
    Or(AKnight, AKnave),
    Not(And(AKnight, AKnave)),
    Or(BKnight, BKnave),
    Not(And(BKnight, BKnave)),
    Or(CKnight, CKnave),
    Not(And(CKnight, CKnave)),

    # A's statement is "I am a knight OR I am a knave".
    Biconditional(AKnight, Or(AKnight, AKnave)),

    # B's two statements must both be true if B is a knight,
    # and both false if B is a knave.
    Biconditional(BKnight, AKnave),
    Biconditional(BKnight, CKnave),

    # C says that A is a knight.
    Biconditional(CKnight, AKnight)
)


def solve(knowledge, characters):
    for name, knight, knave in characters:
        if model_check(knowledge, knight):
            print(f"{name} is a Knight")
        elif model_check(knowledge, knave):
            print(f"{name} is a Knave")
        else:
            print(f"{name}: Not sure")


def main():
    puzzles = [
        ("Puzzle 0", knowledge0, [("A", AKnight, AKnave)]),
        ("Puzzle 1", knowledge1, [("A", AKnight, AKnave),
                                  ("B", BKnight, BKnave)]),
        ("Puzzle 2", knowledge2, [("A", AKnight, AKnave),
                                  ("B", BKnight, BKnave)]),
        ("Puzzle 3", knowledge3, [("A", AKnight, AKnave),
                                  ("B", BKnight, BKnave),
                                  ("C", CKnight, CKnave)])
    ]

    for title, knowledge, characters in puzzles:
        print(title)
        solve(knowledge, characters)
        print()


if __name__ == "__main__":
    main()
