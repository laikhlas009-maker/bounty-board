"""Minimal CLI for lateralus validators."""

import argparse
import sys

from lateralus.validators import validate_isbn13, validate_issn


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate ISBN-13 and ISSN check digits.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    isbn_parser = subparsers.add_parser("isbn13", help="Validate an ISBN-13")
    isbn_parser.add_argument("number", help="The ISBN-13 number")

    issn_parser = subparsers.add_parser("issn", help="Validate an ISSN")
    issn_parser.add_argument("number", help="The ISSN number")

    args = parser.parse_args()

    if args.command == "isbn13":
        valid = validate_isbn13(args.number)
    elif args.command == "issn":
        valid = validate_issn(args.number)
    else:
        parser.print_help()
        sys.exit(1)

    if valid:
        print(f"{args.number} is valid.")
        sys.exit(0)
    else:
        print(f"{args.number} is invalid.")
        sys.exit(1)


if __name__ == "__main__":
    main()
