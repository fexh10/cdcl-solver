"""Define the command-line arguments for the entailment checker."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    """Create the parser for the command-line interface."""
    parser = argparse.ArgumentParser(description="Analyze a propositional entailment problem")
    parser.add_argument("-i", "--input", required=True, help="Path to the input JSON file")
    parser.add_argument("-H", "--heuristic", choices=("vsids", "first"), default="vsids")
    parser.add_argument("-t", "--trace", action="store_true", help="Trace CDCL execution to stderr")
    return parser
