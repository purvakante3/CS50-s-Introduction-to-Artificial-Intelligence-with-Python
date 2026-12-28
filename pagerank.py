import os
import random
import re
import sys

DAMPING = 0.85
SAMPLES = 10000


def crawl(directory):
    """Parse a directory of HTML pages and check for links between them."""
    pages = {}

    for filename in os.listdir(directory):
        if not filename.endswith(".html"):
            continue

        with open(os.path.join(directory, filename), encoding="utf-8") as f:
            contents = f.read()

        links = set(re.findall(r"<a\s+(?:[^>]*?)href=\"([^\"]*)\"", contents))
        pages[filename] = links - {filename}

    for filename in pages:
        pages[filename] = {
            link for link in pages[filename]
            if link in pages
        }

    return pages


def transition_model(corpus, page, damping_factor):
    """Return the probability distribution for the next page."""
    n = len(corpus)
    probabilities = {
        p: (1 - damping_factor) / n
        for p in corpus
    }

    links = corpus[page]
    if not links:
        return {p: 1 / n for p in corpus}

    for link in links:
        probabilities[link] += damping_factor / len(links)

    return probabilities


def sample_pagerank(corpus, damping_factor, n):
    """Estimate PageRank by sampling a random walk."""
    if n <= 0:
        raise ValueError("Number of samples must be positive.")

    page = random.choice(list(corpus))
    counts = {p: 0 for p in corpus}

    for _ in range(n):
        counts[page] += 1
        distribution = transition_model(corpus, page, damping_factor)
        pages = list(distribution)
        weights = [distribution[p] for p in pages]
        page = random.choices(pages, weights=weights, k=1)[0]

    return {p: counts[p] / n for p in corpus}


def iterate_pagerank(corpus, damping_factor):
    """Calculate PageRank values iteratively until they converge."""
    n = len(corpus)
    ranks = {p: 1 / n for p in corpus}

    while True:
        new_ranks = {}

        for page in corpus:
            total = 0

            for other_page in corpus:
                links = corpus[other_page]

                if not links:
                    total += ranks[other_page] / n
                elif page in links:
                    total += ranks[other_page] / len(links)

            new_ranks[page] = (
                (1 - damping_factor) / n
                + damping_factor * total
            )

        if all(abs(new_ranks[p] - ranks[p]) < 0.001 for p in corpus):
            return new_ranks

        ranks = new_ranks


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python pagerank.py corpus")

    corpus = crawl(sys.argv[1])
    if not corpus:
        sys.exit("Error: no HTML pages found in the specified directory.")

    print(f"PageRank Results from Sampling (n = {SAMPLES})")
    for page, rank in sorted(
        sample_pagerank(corpus, DAMPING, SAMPLES).items()
    ):
        print(f"  {page}: {rank:.4f}")

    print("PageRank Results from Iteration")
    for page, rank in sorted(
        iterate_pagerank(corpus, DAMPING).items()
    ):
        print(f"  {page}: {rank:.4f}")


if __name__ == "__main__":
    main()
