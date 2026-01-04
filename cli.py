#!/usr/bin/env python3
"""
Chitra-Katha: Text to diagram generator using local LLMs.

Convert text descriptions into Mermaid diagrams using Ollama.
"""

import argparse
import sys
from pathlib import Path

from src.llm import generate_diagram_spec, generate_article_visuals
from src.renderer import spec_to_mermaid, generate_html_preview
from src.config import DIAGRAM_TYPES, DEFAULT_MODEL


def cmd_diagram(args):
    """Generate a single diagram from text."""
    text = get_input_text(args)
    if not text:
        return 1

    print(f"Generating diagram using {args.model}...", file=sys.stderr)

    try:
        spec = generate_diagram_spec(text, diagram_type=args.type, model=args.model)

        if args.json:
            import json
            output = json.dumps(spec.model_dump(), indent=2)
        else:
            mermaid_code = spec_to_mermaid(spec)
            if args.html:
                output = generate_html_preview(mermaid_code, spec.title)
            else:
                output = mermaid_code

        write_output(output, args.output)
        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_article(args):
    """Generate multiple diagrams for an article."""
    text = get_input_text(args)
    if not text:
        return 1

    print(f"Generating article visuals using {args.model}...", file=sys.stderr)

    try:
        visuals = generate_article_visuals(text, model=args.model)

        if args.json:
            import json
            output = json.dumps(visuals.model_dump(), indent=2)
        else:
            outputs = []
            for spec in visuals.diagrams:
                mermaid_code = spec_to_mermaid(spec)
                if args.html:
                    outputs.append(generate_html_preview(mermaid_code, spec.title))
                else:
                    outputs.append(f"--- {spec.title} ---\n{mermaid_code}")
            output = "\n\n".join(outputs)

        write_output(output, args.output)
        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def get_input_text(args) -> str:
    """Get input text from args or stdin."""
    if hasattr(args, 'file') and args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"Error: File not found: {path}", file=sys.stderr)
            return ""
        return path.read_text()
    elif hasattr(args, 'text') and args.text:
        return args.text
    else:
        print("Enter text (Ctrl+D to finish):", file=sys.stderr)
        return sys.stdin.read()


def write_output(content: str, output_path: Path = None):
    """Write output to file or stdout."""
    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(content)
        print(f"Output written to {output_path}", file=sys.stderr)
    else:
        print(content)


def main():
    parser = argparse.ArgumentParser(
        prog="chitra-katha",
        description="Chitra-Katha: Convert text to Mermaid diagrams using local LLMs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Simple diagram from text
  python cli.py diagram "The water cycle: evaporation, condensation, precipitation"

  # Diagram from file with HTML output
  python cli.py diagram -f notes.txt --html -o diagram.html

  # Multiple diagrams for an article
  python cli.py article -f article.txt --json -o visuals.json

  # Specify diagram type
  python cli.py diagram -t flowchart "Step 1, then Step 2, finally Step 3"
        """
    )

    subparsers = parser.add_subparsers(dest="command", help="Commands")

    # diagram command
    p_diagram = subparsers.add_parser("diagram", help="Generate a single diagram")
    p_diagram.add_argument("text", nargs="?", help="Text to convert to diagram")
    p_diagram.add_argument("-f", "--file", type=Path, help="Read text from file")
    p_diagram.add_argument("-t", "--type", choices=DIAGRAM_TYPES,
                          help="Diagram type (auto-detected if not specified)")
    p_diagram.add_argument("-o", "--output", type=Path, help="Output file")
    p_diagram.add_argument("--html", action="store_true", help="Output as HTML with preview")
    p_diagram.add_argument("--json", action="store_true", help="Output as JSON spec")
    p_diagram.add_argument("-m", "--model", default=DEFAULT_MODEL, help="Ollama model")

    # article command
    p_article = subparsers.add_parser("article", help="Generate multiple diagrams for an article")
    p_article.add_argument("text", nargs="?", help="Article text")
    p_article.add_argument("-f", "--file", type=Path, help="Read article from file")
    p_article.add_argument("-o", "--output", type=Path, help="Output file")
    p_article.add_argument("--html", action="store_true", help="Output as HTML")
    p_article.add_argument("--json", action="store_true", help="Output as JSON spec")
    p_article.add_argument("-m", "--model", default=DEFAULT_MODEL, help="Ollama model")

    # Parse and dispatch
    args = parser.parse_args()

    if args.command == "diagram":
        sys.exit(cmd_diagram(args))
    elif args.command == "article":
        sys.exit(cmd_article(args))
    else:
        # Legacy: if no subcommand but has argument, treat as diagram
        if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
            args.text = sys.argv[1]
            args.file = None
            args.type = None
            args.output = None
            args.html = False
            args.json = False
            args.model = DEFAULT_MODEL
            sys.exit(cmd_diagram(args))
        else:
            parser.print_help()
            sys.exit(0)


if __name__ == "__main__":
    main()
