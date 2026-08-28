"""Русский и английский интерфейс / Russian and English UI strings."""

from __future__ import annotations

LANGUAGES: tuple[str, ...] = ("ru", "en")
LANGUAGE_TITLES = {"ru": "Русский", "en": "English"}

STRINGS: dict[str, dict[str, str]] = {
    # ------------------------------------------------------------ приложение
    "app.title": {"ru": "ОПРЕДЕЛИТЕЛЬ", "en": "DETERMINANT"},
    "app.tagline": {
        "ru": "Дуэль за знак определителя 3×3",
        "en": "A duel for the sign of a 3×3 determinant",
    },
    # ----------------------------------------------------------------- меню
    "menu.setup": {"ru": "Партия", "en": "Match"},
    "menu.mode": {"ru": "Соперник", "en": "Opponent"},
    "mode.ai": {"ru": "Компьютер", "en": "Computer"},
    "mode.hotseat": {"ru": "Человек рядом", "en": "Human next to you"},
    "menu.level": {"ru": "Уровень", "en": "Level"},
    "menu.sign": {"ru": "Ваш знак", "en": "Your sign"},
    "menu.sign.note": {
        "ru": "Сопернику достаётся противоположный знак.",
        "en": "The opponent gets the other sign.",
    },
    "menu.first": {"ru": "Первый ход", "en": "First move"},
    "first.human": {"ru": "Мой", "en": "Mine"},
    "first.opponent": {"ru": "Соперника", "en": "Opponent's"},
    "first.coin": {"ru": "Жребий", "en": "Coin toss"},
    "menu.start": {"ru": "Начать партию", "en": "Start match"},
    "menu.rules": {"ru": "Правила и стратегия", "en": "Rules and strategy"},
    "menu.settings": {"ru": "Оформление", "en": "Appearance"},
    "menu.language": {"ru": "Язык", "en": "Language"},
    "menu.theme": {"ru": "Тема", "en": "Theme"},
    "menu.quit": {"ru": "Выход", "en": "Quit"},
    # -------------------------------------------------------------- уровни
    "level.novice": {"ru": "Новичок", "en": "Novice"},
    "level.novice.about": {
        "ru": "Ставит цифры наугад. Годится, чтобы освоить правила.",
        "en": "Plays at random. Good for learning the rules.",
    },
    "level.amateur": {"ru": "Любитель", "en": "Amateur"},
    "level.amateur.about": {
        "ru": "Тянет определитель в свою сторону, но дальше одного хода не смотрит.",
        "en": "Drags the determinant its way, but never looks past one move.",
    },
    "level.strategist": {"ru": "Стратег", "en": "Strategist"},
    "level.strategist.about": {
        "ru": "Играет по авторской тактике. Разгадать её — часть игры.",
        "en": "Plays the author's own tactic. Working it out is part of the game.",
    },
    "level.master": {"ru": "Мастер", "en": "Master"},
    "level.master.about": {
        "ru": "Та же тактика, доведённая до предела. Ошибок не прощает.",
        "en": "The same tactic pushed to its limit. It does not forgive mistakes.",
    },
    # --------------------------------------------------------------- партия
    "game.you": {"ru": "Вы", "en": "You"},
    "game.opponent": {"ru": "Соперник", "en": "Opponent"},
    "game.player1": {"ru": "Игрок 1", "en": "Player 1"},
    "game.player2": {"ru": "Игрок 2", "en": "Player 2"},
    "game.turn": {"ru": "Ходит: {who} ({sign})", "en": "To move: {who} ({sign})"},
    "game.thinking": {"ru": "Соперник думает…", "en": "Opponent is thinking…"},
    "game.pick_digit": {
        "ru": "Возьмите цифру, затем клетку.",
        "en": "Pick a digit, then a cell.",
    },
    "game.pick_cell": {
        "ru": "Цифра {digit} — выберите клетку.",
        "en": "Digit {digit} — choose a cell.",
    },
    "game.tray": {"ru": "Свободные цифры", "en": "Digits left"},
    "game.log": {"ru": "Ходы", "en": "Moves"},
    "game.hint": {"ru": "Подсказка", "en": "Hint"},
    "game.undo": {"ru": "Отменить ход", "en": "Undo move"},
    "game.restart": {"ru": "Заново", "en": "Restart"},
    "game.menu": {"ru": "В меню", "en": "Menu"},
    "game.coin": {
        "ru": "Жребий: первым ходит {who}.",
        "en": "Coin toss: {who} moves first.",
    },
    "game.move": {"ru": "{who}: {digit} → {cell}", "en": "{who}: {digit} → {cell}"},
    "game.hint.result": {
        "ru": "Подсказка: {digit} в {cell}",
        "en": "Hint: play {digit} at {cell}",
    },
    "game.hint.exact": {
        "ru": "Подсказка: {digit} в {cell}. При верной игре дальше: {value:+.0f}.",
        "en": "Hint: play {digit} at {cell}. Correct play from here gives {value:+.0f}.",
    },
    "game.nothing_to_undo": {"ru": "Отменять нечего.", "en": "Nothing to undo."},
    # -------------------------------------------------------------- анализ
    "panel.forecast": {"ru": "Прогноз", "en": "Forecast"},
    "panel.det": {"ru": "Определитель", "en": "Determinant"},
    "panel.det.final": {"ru": "Определитель = {det:+d}", "en": "Determinant = {det:+d}"},
    "panel.sums": {"ru": "A ≈ {a:.0f}   B ≈ {b:.0f}", "en": "A ≈ {a:.0f}   B ≈ {b:.0f}"},
    "panel.triples": {"ru": "Тройки", "en": "Triples"},
    "panel.barometer": {"ru": "Барометр", "en": "Barometer"},
    "panel.barometer.about": {
        "ru": "Режим анализа: центр шкалы — ∛9!.",
        "en": "Analysis mode: the centre of the scale is ∛9!.",
    },
    "panel.mine": {"ru": "моя", "en": "mine"},
    "panel.theirs": {"ru": "чужая", "en": "theirs"},
    "panel.open": {"ru": "не закрыта", "en": "open"},
    # ------------------------------------------------------------- итог
    "result.win": {"ru": "Вы выиграли", "en": "You win"},
    "result.loss": {"ru": "Вы проиграли", "en": "You lose"},
    "result.draw": {"ru": "Ничья", "en": "Draw"},
    "result.draw.note": {
        "ru": "Определитель равен нулю — знака нет, победителя тоже.",
        "en": "The determinant is zero — no sign, no winner.",
    },
    "result.player_wins": {"ru": "Победил {who}", "en": "{who} wins"},
    "result.again": {"ru": "Ещё партию", "en": "Play again"},
    # ------------------------------------------------------------- правила
    "rules.title": {"ru": "Правила и стратегия", "en": "Rules and strategy"},
    "rules.close": {"ru": "Закрыть", "en": "Close"},
    "rules.body": {
        "ru": """ПРАВИЛА

Поле — пустая матрица 3×3. На двоих есть девять цифр: от 1 до 9, каждая
используется ровно один раз.

Перед началом первый игрок выбирает себе знак: «+» или «−». Второму достаётся
оставшийся. Игроки по очереди ставят любую свободную цифру в любую свободную
клетку. Когда матрица заполнена, считается определитель. Выигрывает тот, чей
знак совпал со знаком определителя. Определитель, равный нулю, — ничья.

КАК СЧИТАЕТСЯ ОПРЕДЕЛИТЕЛЬ

Правило Саррюса: шесть произведений по три числа.

  A = a11·a22·a33 + a12·a23·a31 + a13·a21·a32   (плюсовые тройки)
  B = a13·a22·a31 + a11·a23·a32 + a12·a21·a33   (минусовые тройки)
  det = A − B

Игроку со знаком «+» нужно, чтобы A было больше B, игроку со знаком «−» —
наоборот.

ЧТО ПОКАЗЫВАЕТ ПАНЕЛЬ СПРАВА

Сверху — прогноз определителя: во что превратится позиция, если оставшиеся
клетки заполнить «средними» цифрами. Ниже — шесть троек Саррюса и их
произведения; у незакрытых троек стоит прогноз, а не готовое число.

О СТРАТЕГИИ

Её здесь не будет. Правил и шести произведений достаточно, чтобы начать, а
дальше выигрывает тот, кто раньше поймёт, чем одна расстановка лучше другой.
Компьютер на уровнях «Стратег» и «Мастер» играет по тактике автора игры —
разобрать её по ходам и есть самое интересное.""",
        "en": """RULES

The board is an empty 3×3 matrix. The two players share nine digits, 1 to 9,
each used exactly once.

Before the first move, player one picks a sign: '+' or '−'. Player two gets the
other one. Players alternate placing any free digit into any free cell. When the
matrix is full, the determinant is computed. Whoever's sign matches the sign of
the determinant wins. A determinant of zero is a draw.

HOW THE DETERMINANT IS BUILT

Sarrus' rule: six products of three numbers each.

  A = a11·a22·a33 + a12·a23·a31 + a13·a21·a32   (positive triples)
  B = a13·a22·a31 + a11·a23·a32 + a12·a21·a33   (negative triples)
  det = A − B

The '+' player needs A to beat B; the '−' player needs the opposite.

WHAT THE SIDE PANEL SHOWS

At the top, a forecast of the determinant: what the position turns into if the
empty cells are filled with 'average' digits. Below it, the six Sarrus triples
and their products; an unfinished triple shows a forecast rather than a final
number.

ON STRATEGY

You will not find it here. The rules and the six products are enough to start,
and from there the win goes to whoever first works out why one arrangement beats
another. On Strategist and Master the computer plays the tactic of the game's
author — taking it apart move by move is the interesting part.""",
    },
    # -------------------------------------------------------------- темы
    "theme.graphite": {"ru": "Графит", "en": "Graphite"},
    "theme.paper": {"ru": "Бумага", "en": "Paper"},
    "theme.blueprint": {"ru": "Чертёж", "en": "Blueprint"},
    "theme.system": {"ru": "Системная", "en": "System"},
}


class Translator:
    """Возвращает строку на выбранном языке: t('menu.start')."""

    def __init__(self, language: str = "ru") -> None:
        self.language = language if language in LANGUAGES else "ru"

    def set_language(self, language: str) -> None:
        if language in LANGUAGES:
            self.language = language

    def t(self, key: str, **kwargs) -> str:
        entry = STRINGS.get(key)
        if entry is None:
            return key
        text = entry.get(self.language) or entry.get("ru", key)
        return text.format(**kwargs) if kwargs else text

    __call__ = t
