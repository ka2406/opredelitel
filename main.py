#!/usr/bin/env python3
"""Точка входа / Entry point.

    python main.py

Ничего, кроме стандартной библиотеки, не требуется.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def main() -> int:
    try:
        from opredelitel.ui.app import run
    except ImportError as error:  # чаще всего это отсутствующий tkinter
        print(f"Не удалось запустить интерфейс: {error}", file=sys.stderr)
        print(
            "В Linux поставьте пакет tkinter: sudo apt install python3-tk\n"
            "On Linux install tkinter: sudo apt install python3-tk",
            file=sys.stderr,
        )
        return 1
    run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
