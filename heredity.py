import csv
import itertools
import sys

PROBS = {
    "gene": {2: 0.01, 1: 0.03, 0: 0.96},
    "trait": {
        2: {True: 0.65, False: 0.35},
        1: {True: 0.56, False: 0.44},
        0: {True: 0.01, False: 0.99},
    },
    "mutation": 0.01,
}


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python heredity.py data.csv")

    people = load_data(sys.argv[1])

    probabilities = {
        person: {
            "gene": {2: 0, 1: 0, 0: 0},
            "trait": {True: 0, False: 0},
        }
        for person in people
    }

    names = set(people)

    for have_trait in powerset(names):
        if any(
            people[person]["trait"] is not None
            and people[person]["trait"] != (person in have_trait)
            for person in names
        ):
            continue

        for one_gene in powerset(names):
            for two_genes in powerset(names - one_gene):
                p = joint_probability(
                    people, one_gene, two_genes, have_trait
                )
                update(
                    probabilities, one_gene, two_genes, have_trait, p
                )

    normalize(probabilities)

    for person in people:
        print(f"{person}:")
        for field in probabilities[person]:
            print(f"  {field.capitalize()}:")
            for value, probability in probabilities[person][field].items():
                print(f"    {value}: {probability:.4f}")


def load_data(filename):
    """Load people and their family information from a CSV file."""
    data = {}

    with open(filename, encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"name", "mother", "father", "trait"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(
                "CSV must contain name, mother, father, and trait columns."
            )

        for row in reader:
            name = row["name"]
            trait_value = row["trait"].strip()
            data[name] = {
                "name": name,
                "mother": row["mother"] or None,
                "father": row["father"] or None,
                "trait": (
                    True if trait_value == "1"
                    else False if trait_value == "0"
                    else None
                ),
            }

    return data


def powerset(s):
    """Return a list containing every subset of set s."""
    s = list(s)
    return [
        set(combo)
        for r in range(len(s) + 1)
        for combo in itertools.combinations(s, r)
    ]


def joint_probability(people, one_gene, two_genes, have_trait):
    """Calculate the joint probability for one possible family scenario."""
    probability = 1

    for person in people:
        genes = (
            2 if person in two_genes
            else 1 if person in one_gene
            else 0
        )
        has_trait = person in have_trait

        mother = people[person]["mother"]
        father = people[person]["father"]

        if mother is None or father is None:
            gene_probability = PROBS["gene"][genes]
        else:
            mother_genes = (
                2 if mother in two_genes
                else 1 if mother in one_gene
                else 0
            )
            father_genes = (
                2 if father in two_genes
                else 1 if father in one_gene
                else 0
            )

            pass_from_mother = gene_pass_probability(mother_genes)
            pass_from_father = gene_pass_probability(father_genes)

            if genes == 2:
                gene_probability = pass_from_mother * pass_from_father
            elif genes == 1:
                gene_probability = (
                    pass_from_mother * (1 - pass_from_father)
                    + (1 - pass_from_mother) * pass_from_father
                )
            else:
                gene_probability = (
                    (1 - pass_from_mother) * (1 - pass_from_father)
                )

        trait_probability = PROBS["trait"][genes][has_trait]
        probability *= gene_probability * trait_probability

    return probability


def gene_pass_probability(parent_genes):
    """Probability that a parent passes the gene to their child."""
    if parent_genes == 2:
        return 1 - PROBS["mutation"]
    if parent_genes == 1:
        return 0.5
    return PROBS["mutation"]


def update(probabilities, one_gene, two_genes, have_trait, p):
    """Add a scenario's probability to each person's distributions."""
    for person in probabilities:
        genes = (
            2 if person in two_genes
            else 1 if person in one_gene
            else 0
        )
        probabilities[person]["gene"][genes] += p
        probabilities[person]["trait"][person in have_trait] += p


def normalize(probabilities):
    """Normalize each probability distribution so its values sum to 1."""
    for person in probabilities:
        for field in probabilities[person]:
            total = sum(probabilities[person][field].values())
            for value in probabilities[person][field]:
                probabilities[person][field][value] /= total


if __name__ == "__main__":
    main()
