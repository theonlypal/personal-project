"""Command-line entry point: a small REPL around the Agent."""
from __future__ import annotations

import argparse
import os
import sys

from .agent import Agent
from .prompts import build_system_prompt
from .providers.factory import get_provider

DEFAULT_MODEL = "openai/gpt-5.2"


def _load_dotenv() -> None:
    """Load a .env file if python-dotenv happens to be installed. Optional."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agentcli",
        description="A tool-using LLM agent in your terminal.",
    )
    parser.add_argument(
        "--model",
        default=os.environ.get("AGENT_MODEL", DEFAULT_MODEL),
        help="Model identifier as '<provider>/<model>' "
        "(e.g. openai/gpt-5.2, anthropic/claude-opus-4-6).",
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=5,
        help="Maximum tool calls per turn before forcing a final answer.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Do not print tool-call traces.",
    )
    return parser


def main(argv=None) -> int:
    _load_dotenv()
    args = build_parser().parse_args(argv)

    try:
        provider = get_provider(args.model)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    agent = Agent(
        provider=provider,
        system=build_system_prompt(),
        max_steps=args.max_steps,
        verbose=not args.quiet,
    )

    print(f"agentcli — model: {args.model}. Type 'exit' to quit.")
    while True:
        try:
            user_input = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            return 0
        try:
            answer = agent.send(user_input)
        except RuntimeError as exc:
            print(f"error: {exc}", file=sys.stderr)
            continue
        print(f"\n{answer}\n")


if __name__ == "__main__":
    raise SystemExit(main())
