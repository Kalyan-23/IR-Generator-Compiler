"""Compile expressions to JSON without the Streamlit frontend."""
import argparse
import json
from pathlib import Path
import sys

from Lexer import LexerError
from Parser import parse, ParseError, program_to_text
from Postfix import to_postfix
from Codegen import generate_tac, as_quadruples, as_triples, as_indirect_triples


def compile_report(source, *, cse=True, fold_constants=False):
    stmts, tokens = parse(source)
    gen = generate_tac(stmts, cse=cse, fold_constants=fold_constants)
    triples, pointers = as_indirect_triples(gen.records)
    return {"ast": program_to_text(stmts), "postfix": to_postfix(stmts)[0],
            "tokens": [vars(t) for t in tokens if t.type != "EOF"],
            "quadruples": as_quadruples(gen.records), "triples": triples,
            "indirect_pointers": pointers, "instruction_count": len(gen.records)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", nargs="?", type=Path, help="Read source from this file, or stdin.")
    parser.add_argument("--no-cse", action="store_true")
    parser.add_argument("--fold-constants", action="store_true")
    args = parser.parse_args()
    try:
        source = args.source.read_text(encoding="utf-8") if args.source else sys.stdin.read()
        print(json.dumps(compile_report(source, cse=not args.no_cse,
                                        fold_constants=args.fold_constants), indent=2))
    except (LexerError, ParseError, OSError, RecursionError) as error:
        print(f"Compilation failed: {error}", file=sys.stderr)
        sys.exit(1)
