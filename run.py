#!/usr/bin/env python3
"""Entry point: python run.py [--text] [--once "command"]"""

from __future__ import annotations

import argparse
import sys

from assistant import Assistant, Config, load_dotenv


def main() -> int:
    parser = argparse.ArgumentParser(description="Raghav ka voice assistant")
    parser.add_argument(
        "--text",
        action="store_true",
        help="Mic ke bina, type karke baat kijiye (mic setup test karne ke liye useful)",
    )
    parser.add_argument(
        "--once",
        metavar="COMMAND",
        action="append",
        help=(
            "Bina kuch type kiye ek command chala kar exit ho jaiye, e.g. "
            "--once 'time kya hua'. Kai baar de sakte hain. Jahan keyboard input "
            "support nahi hota (online compiler, Colab) wahan yahi tarika hai."
        ),
    )
    args = parser.parse_args()

    load_dotenv()
    config = Config()

    if args.once:
        assistant = Assistant(config, text_mode=True)
        for command in args.once:
            assistant.handle(command)
        return 0

    Assistant(config, text_mode=args.text).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
