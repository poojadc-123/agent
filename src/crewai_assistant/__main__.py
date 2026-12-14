"""Command line entry point: crewai-assistant "<question>"."""

import sys

from .agent import run


def main() -> None:
    question = " ".join(sys.argv[1:]) or "What is the status of claim 1001?"
    print(run(question))


if __name__ == "__main__":
    main()
