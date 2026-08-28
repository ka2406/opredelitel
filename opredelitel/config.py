"""Настройки приложения и их хранение / Settings persistence.

Файл лежит рядом с домашней папкой пользователя, чтобы выбор языка, темы и
уровня переживал перезапуск. Любая ошибка чтения молча откатывает к значениям
по умолчанию: настройки не та вещь, из-за которой игра должна падать.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

SETTINGS_PATH = Path.home() / ".opredelitel" / "settings.json"


@dataclass
class Settings:
    language: str = "ru"
    theme: str = "graphite"
    level: str = "strategist"
    mode: str = "ai"  # ai | hotseat
    sign: str = "+"
    first: str = "human"  # human | opponent | coin
    # Режим разбора для автора игры: включает шкалу на панели троек. В интерфейсе
    # переключателя нет намеренно — тактику рядовому игроку подсказывать нечем.
    analysis: bool = False

    @classmethod
    def load(cls, path: Path = SETTINGS_PATH) -> "Settings":
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        known = {field: data[field] for field in cls().__dict__ if field in data}
        return cls(**known)

    def save(self, path: Path = SETTINGS_PATH) -> None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(asdict(self), ensure_ascii=False, indent=2), encoding="utf-8"
            )
        except OSError:
            pass
