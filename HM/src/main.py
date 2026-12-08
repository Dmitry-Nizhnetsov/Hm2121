"""CLI tool for the configuration language."""

import sys
import yaml
from src.parser import parse_text


def parse_arguments(argv):
    """Parse command line arguments."""
    if len(argv) < 3:
        return None, None
    input_path = argv[1]
    output_path = argv[2]
    return input_path, output_path


def main(argv):
    """Entry point of the program."""
    input_path, output_path = parse_arguments(argv)

    if input_path is None:
        print("Usage: python src/main.py <input_file> <output_file>")
        return

    try:
        with open(input_path, "r", encoding="utf-8") as file:
            text = file.read()

        result = parse_text(text)

        with open(output_path, "w", encoding="utf-8") as file:
            yaml.dump(result, file, default_flow_style=False, allow_unicode=True)

        print(f"Success: {input_path} -> {output_path}")

    except Exception as e:
        print(f"Syntax error: {e}")


if __name__ == "__main__":
    main(sys.argv)