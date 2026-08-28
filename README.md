# Определитель / Determinant

Настольная игра на двоих про знак определителя матрицы 3×3, с графическим
интерфейсом, четырьмя уровнями компьютерного соперника, русским и английским
языком и тремя темами оформления.

*A two-player board game about the sign of a 3×3 determinant, with a desktop UI,
four computer opponents, Russian/English interface and three themes. The README
below is bilingual: Russian first, English at the bottom.*

---

## Запуск

Нужен только Python 3.10 или новее. Никаких сторонних библиотек.

```bash
python main.py
```

Если Python ругается на `tkinter` (бывает в Linux):

```bash
sudo apt install python3-tk      # Debian, Ubuntu
sudo dnf install python3-tkinter # Fedora
```

В Windows и macOS tkinter уже входит в стандартную установку Python с python.org.

Настройки (язык, тема, уровень, знак, кто ходит первым) сохраняются в
`~/.opredelitel/settings.json` и подхватываются при следующем запуске.

## Правила

Пустая матрица 3×3 и девять цифр от 1 до 9, каждая используется один раз.
Первый игрок выбирает себе знак «+» или «−», второму достаётся оставшийся.
Игроки по очереди ставят любую свободную цифру в любую свободную клетку. Когда
матрица заполнена, считается определитель: побеждает тот, чей знак совпал со
знаком определителя. Нулевой определитель — ничья (например, 1..9 подряд).

## Панель разбора

Справа в окне партии видно прогноз определителя и шесть троек Саррюса с их
произведениями. Незакрытая тройка показывает прогноз: пустые клетки
достраиваются «средними» цифрами из оставшихся.

Стратегия в интерфейсе не объясняется намеренно — её игрок ищет сам.

## Уровни

| Уровень   | Как играет |
|-----------|------------|
| Новичок   | Случайный допустимый ход |
| Любитель  | Тянет прогноз определителя в свою сторону, дальше одного хода не смотрит |
| Стратег   | Тактика автора игры, с оглядкой на ответ соперника |
| Мастер    | Та же тактика плюс перебор; концовку досчитывает точно |

## Возможности интерфейса

- Партия против компьютера или вдвоём за одним экраном.
- Выбор знака и того, кто ходит первым, включая жребий.
- Прогноз определителя и произведения шести троек, обновляются после каждого хода.
- Подсказка: позицию считает «Мастер», на точном счёте показывает, чем партия
  закончится при верной игре.
- Отмена хода (против компьютера откатывается и его ответ), перезапуск, журнал
  ходов.
- Русский и английский язык, темы «Графит» (тёмная), «Бумага» (светлая),
  «Чертёж» и «Системная» — переключаются прямо посреди партии, позиция при этом
  сохраняется.
- «Системная» тема спрашивает оформление у ОС: реестр в Windows,
  `defaults read -g AppleInterfaceStyle` в macOS, `gsettings` в GNOME. Если
  ответа нет, берётся тёмная. Перепроверяется при возврате фокуса в окно, так
  что переключение оформления системы на ходу подхватывается.

## Структура

```
main.py                       точка входа
opredelitel/
  config.py                   настройки и их сохранение
  core/
    rules.py                  тройки Саррюса и определитель
    game.py                   состояние партии, ходы, отмена, результат
    engine/
      base.py                 интерфейс движка, генерация ходов
      evaluation.py           оценка позиции
      heuristic.py            Новичок, Любитель, Стратег
      master.py               альфа-бета, транспозиции, дебютная книга
  i18n/strings.py             все тексты на двух языках
  ui/
    theme.py                  палитры и подбор шрифтов
    widgets.py                кнопки, доска, полоса цифр, барометр
    menu_screen.py            меню
    game_screen.py            экран партии
    dialogs.py                окно правил
tests/                        тесты правил и движков
docs/STRATEGY.md              личные заметки по тактике (не для игроков)
```

Логика и интерфейс разведены полностью: пакет `core` не импортирует `tkinter`,
поэтому движки можно гонять друг против друга из консоли или прикрутить к ним
другой интерфейс.

## Тесты

```bash
python -m unittest discover -s tests -t .
```

## Куда развивать

- Сетевая игра или обмен ходами по коду позиции.
- Анализ уже сыгранной партии: показать, на каком ходу перевес перешёл.
- Разбор первого хода глубже: сейчас дебютная книга знает только оценку, а не
  то, насколько ход устойчив против неточной игры соперника.

---

## English

**Run:** `python main.py` — Python 3.10+, standard library only. On Linux install
tkinter first (`sudo apt install python3-tk`). Settings live in
`~/.opredelitel/settings.json`.

**Rules:** an empty 3×3 matrix and the digits 1–9, each used once. The first
player picks '+' or '−', the second gets the other sign. Players alternate
placing any free digit into any free cell; when the matrix is full, whoever's
sign matches the sign of the determinant wins. Zero is a draw.

**Levels:** Novice (random), Amateur (greedy on the determinant forecast, one
move deep), Strategist (the author's own tactic), Master (the same tactic plus
search, with the endgame solved exactly). The tactic itself is deliberately left
out of the interface and of this file — working it out is the game.

**Layout:** `core` holds the rules and the engines and never imports tkinter,
`ui` holds the tkinter screens (including the System theme, which asks Windows,
macOS or GNOME which appearance is active and falls back to dark), `i18n` holds every string in both languages,
`tests` covers rules, game flow, evaluation and engines.
