"""Экран партии / Match screen.

Движок считает в отдельном потоке, а результат забирается из очереди по
таймеру: перебор на «Мастере» занимает до пары секунд, и всё это время окно
должно оставаться живым. Каждой партии выдаётся номер (token); ответ потока с
чужим номером выбрасывается — иначе ход, посчитанный до нажатия «Заново»,
приезжал бы уже на новую доску.
"""

from __future__ import annotations

import queue
import threading
import tkinter as tk
from typing import Optional

from ..core import rules
from ..core.engine import analyst, create_engine
from ..core.engine.evaluation import projected_sums, triple_report
from ..core.game import Game, new_game
from ..core.rules import PLUS
from .widgets import Barometer, BoardView, FlatButton, TrayView, sign_label

BOARD_SIZE = 336
PANEL_WIDTH = 380


class GameScreen(tk.Frame):
    def __init__(self, master, app, setup: dict) -> None:
        self.app = app
        self.setup = dict(setup)
        c = app.colors
        super().__init__(master, bg=c["bg"])

        self.selected_digit: Optional[int] = None
        self.hint_move: Optional[tuple[int, int]] = None
        self.message: str = ""
        self.thinking = False
        self.results: "queue.Queue" = queue.Queue()
        self.token = 0

        self.log_entries: list[tuple[int, int, int]] = list(setup.get("log", []))
        restored: Optional[Game] = setup.get("game")
        self.game = restored if restored is not None else self._create_game()

        self._build()
        self._render()
        self.after(200, self._maybe_ai_move)

    # ------------------------------------------------------------- партия
    def _create_game(self) -> Game:
        setup, app = self.setup, self.app
        hotseat = setup["mode"] == "hotseat"
        engine = None if hotseat else create_engine(setup["level"], app.rng)

        first = setup["first"]
        if first == "coin":
            human_first = app.rng.random() < 0.5
            setup["coin_result"] = "human" if human_first else "opponent"
        else:
            human_first = first == "human"
            setup.pop("coin_result", None)

        game = new_game(
            human_sign=setup["sign"],
            human_moves_first=human_first,
            engine=engine,
            human_title="game.player1" if hotseat else "game.you",
            ai_title="game.player2" if hotseat else "game.opponent",
        )
        self.log_entries = []
        return game

    @property
    def hotseat(self) -> bool:
        return self.setup["mode"] == "hotseat"

    @property
    def human_turn(self) -> bool:
        return not self.game.player.is_ai and not self.game.finished

    def perspective_sign(self) -> str:
        """Чей взгляд показывает барометр: живого игрока, а в игре вдвоём —
        того, кто ходит сейчас."""
        if self.hotseat:
            return self.game.player.sign if not self.game.finished else self.game.players[0].sign
        human = 0 if not self.game.players[0].is_ai else 1
        return self.game.players[human].sign

    def export_state(self) -> dict:
        state = dict(self.setup)
        state["game"] = self.game
        state["log"] = self.log_entries
        return state

    # -------------------------------------------------------------- разметка
    def _build(self) -> None:
        c, f, t = self.app.colors, self.app.fonts, self.app.t

        left = tk.Frame(self, bg=c["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(36, 18), pady=28)

        self.status = tk.Label(left, bg=c["bg"], fg=c["text"], font=f["ui_bold"], anchor="w")
        self.status.pack(fill="x")
        self.message_label = tk.Label(
            left, bg=c["bg"], fg=c["muted"], font=f["small"], anchor="w", justify="left"
        )
        self.message_label.pack(fill="x", pady=(2, 14))

        board_card = tk.Frame(
            left, bg=c["panel"], highlightbackground=c["line"], highlightthickness=1
        )
        board_card.pack(anchor="w")
        self.board = BoardView(board_card, c, f, self._on_cell, size=BOARD_SIZE)
        self.board.pack(padx=14, pady=14)

        tk.Label(
            left, text=t("game.tray"), bg=c["bg"], fg=c["muted"], font=f["section"]
        ).pack(anchor="w", pady=(18, 6))
        self.tray = TrayView(left, c, f, self._on_digit, width=BOARD_SIZE + 28)
        self.tray.pack(anchor="w")

        buttons = tk.Frame(left, bg=c["bg"])
        buttons.pack(anchor="w", pady=(22, 0))
        self.hint_button = FlatButton(buttons, c, f, t("game.hint"), self._on_hint)
        self.hint_button.pack(side="left")
        self.undo_button = FlatButton(buttons, c, f, t("game.undo"), self._on_undo)
        self.undo_button.pack(side="left", padx=8)
        self.restart_button = FlatButton(buttons, c, f, t("game.restart"), self._on_restart)
        self.restart_button.pack(side="left")
        FlatButton(buttons, c, f, t("game.menu"), self.app.show_menu).pack(side="left", padx=8)

        right = tk.Frame(self, bg=c["bg"], width=PANEL_WIDTH)
        right.pack(side="right", fill="y", padx=(18, 36), pady=28)
        right.pack_propagate(False)
        self._build_panel(right)

    def _build_panel(self, right: tk.Frame) -> None:
        c, f, t = self.app.colors, self.app.fonts, self.app.t

        forecast = tk.Frame(right, bg=c["panel"], highlightbackground=c["line"], highlightthickness=1)
        forecast.pack(fill="x")
        tk.Label(
            forecast, text=t("panel.det").upper(), bg=c["panel"], fg=c["muted"], font=f["section"]
        ).pack(anchor="w", padx=18, pady=(14, 2))
        self.det_label = tk.Label(forecast, bg=c["panel"], fg=c["text"], font=f["readout"])
        self.det_label.pack(anchor="w", padx=18)
        self.sums_label = tk.Label(forecast, bg=c["panel"], fg=c["muted"], font=f["mono"])
        self.sums_label.pack(anchor="w", padx=18, pady=(0, 16))

        analysis = bool(getattr(self.app.settings, "analysis", False))
        barometer = tk.Frame(right, bg=c["panel"], highlightbackground=c["line"], highlightthickness=1)
        barometer.pack(fill="x", pady=14)
        tk.Label(
            barometer,
            text=t("panel.barometer" if analysis else "panel.triples").upper(),
            bg=c["panel"],
            fg=c["muted"],
            font=f["section"],
        ).pack(anchor="w", padx=18, pady=(14, 6))
        if analysis:
            tk.Label(
                barometer,
                text=t("panel.barometer.about"),
                bg=c["panel"],
                fg=c["muted"],
                font=f["small"],
                wraplength=PANEL_WIDTH - 46,
                justify="left",
            ).pack(anchor="w", padx=18, pady=(0, 6))
        self.barometer = Barometer(
            barometer, c, f, width=PANEL_WIDTH - 36, show_scale=analysis
        )
        self.barometer.pack(padx=18, pady=(0, 14))

        log_card = tk.Frame(right, bg=c["panel"], highlightbackground=c["line"], highlightthickness=1)
        log_card.pack(fill="both", expand=True)
        tk.Label(
            log_card, text=t("game.log").upper(), bg=c["panel"], fg=c["muted"], font=f["section"]
        ).pack(anchor="w", padx=18, pady=(14, 4))
        self.log = tk.Text(
            log_card,
            bg=c["panel"],
            fg=c["text"],
            font=f["mono"],
            bd=0,
            highlightthickness=0,
            height=9,
            padx=18,
            pady=0,
            wrap="none",
        )
        self.log.pack(fill="both", expand=True, pady=(0, 14))
        self.log.configure(state="disabled")

    # -------------------------------------------------------------- ходы
    def _on_digit(self, digit: int) -> None:
        if not self.human_turn or self.thinking:
            return
        self.selected_digit = None if digit == self.selected_digit else digit
        self.hint_move = None
        self.message = ""
        self._render()

    def _on_cell(self, index: int) -> None:
        if not self.human_turn or self.thinking:
            return
        if self.selected_digit is None:
            self.message = self.app.t("game.pick_digit")
            self._render()
            return
        if self.game.cells[index] is not None:
            return
        self._apply(index, self.selected_digit)

    def _apply(self, index: int, digit: int) -> None:
        move = self.game.play(index, digit)
        self.log_entries.append((move.player, move.digit, move.index))
        self.selected_digit = None
        self.hint_move = None
        self.message = ""
        self._render()
        if not self.game.finished:
            self.after(150, self._maybe_ai_move)

    def _on_undo(self) -> None:
        """Откатить ход. Против компьютера откатывается и его ответ — иначе
        отмена просто передала бы ему лишний темп."""
        if self.thinking or not self.game.history:
            self.message = self.app.t("game.nothing_to_undo")
            self._render()
            return
        self.token += 1  # ответ движка на отменённую позицию больше не нужен
        undone = 1 if self.hotseat else self.game.undo_to_human()
        if self.hotseat:
            self.game.undo()
        for _ in range(undone):
            if self.log_entries:
                self.log_entries.pop()
        self.selected_digit = None
        self.hint_move = None
        self.message = ""
        self._render()

    def _on_restart(self) -> None:
        self.token += 1
        self.thinking = False
        self.setup.pop("game", None)
        self.game = self._create_game()
        self.selected_digit = None
        self.hint_move = None
        self.message = ""
        self._render()
        self.after(200, self._maybe_ai_move)

    # ------------------------------------------------------- ходы движка
    def _maybe_ai_move(self) -> None:
        if self.game.finished or not self.game.player.is_ai or self.thinking:
            return
        engine = self.game.player.engine
        sign = self.game.player.sign
        cells = list(self.game.cells)
        token = self.token
        self.thinking = True
        self._render()

        def work() -> None:
            try:
                move = engine.choose(cells, sign)
                self.results.put((token, move, None))
            except Exception as error:  # движок не должен ронять окно
                self.results.put((token, None, error))

        threading.Thread(target=work, daemon=True).start()
        self.after(80, self._poll_engine)

    def _poll_engine(self) -> None:
        try:
            token, move, error = self.results.get_nowait()
        except queue.Empty:
            if self.winfo_exists():
                self.after(80, self._poll_engine)
            return
        if not self.winfo_exists() or token != self.token:
            return
        self.thinking = False
        if error is not None or move is None:
            self.message = str(error)
            self._render()
            return
        index, digit = move
        self._apply(index, digit)

    def _on_hint(self) -> None:
        if self.thinking or self.game.finished or not self.human_turn:
            return
        engine = analyst(self.app.rng)
        sign = self.game.player.sign
        cells = list(self.game.cells)
        token = self.token
        self.thinking = True
        self.message = self.app.t("game.thinking")
        self._render()

        def work() -> None:
            try:
                move = engine.choose(cells, sign)
                self.results.put((token, move, None))
            except Exception as error:
                self.results.put((token, None, error))

        threading.Thread(target=work, daemon=True).start()
        self.after(80, lambda: self._poll_hint(engine))

    def _poll_hint(self, engine) -> None:
        try:
            token, move, error = self.results.get_nowait()
        except queue.Empty:
            if self.winfo_exists():
                self.after(80, lambda: self._poll_hint(engine))
            return
        if not self.winfo_exists() or token != self.token:
            return
        self.thinking = False
        if error is not None or move is None:
            self.message = str(error)
            self._render()
            return
        index, digit = move
        self.hint_move = (index, digit)
        self.selected_digit = digit
        key = "game.hint.exact" if engine.last_exact else "game.hint.result"
        self.message = self.app.t(
            key, digit=digit, cell=rules.cell_name(index), value=engine.last_value
        )
        self._render()

    # ------------------------------------------------------------ отрисовка
    def _render(self) -> None:
        t = self.app.t
        cells = self.game.cells
        hint_cell = self.hint_move[0] if self.hint_move else None
        hint_digit = self.hint_move[1] if self.hint_move else None
        last = self.game.history[-1].index if self.game.history else None

        self.board.update_state(
            cells,
            armed=self.selected_digit is not None and self.human_turn,
            last_move=last,
            hint=hint_cell,
        )
        self.tray.update_state(self.game.available_digits(), self.selected_digit, hint_digit)
        self.barometer.update_state(
            triple_report(cells), self.perspective_sign(), t("panel.mine"), t("panel.theirs")
        )
        self._render_status()
        self._render_readout()
        self._render_log()
        self._render_buttons()

    def _render_status(self) -> None:
        t, c = self.app.t, self.app.colors
        result = self.game.result()
        message = self.message

        if result is not None:
            if result.winner is None:
                text, color = t("result.draw"), c["accent"]
                message = t("result.draw.note")
            else:
                winner = self.game.players[result.winner]
                if self.hotseat:
                    text = t("result.player_wins", who=t(winner.title))
                else:
                    text = t("result.loss") if winner.is_ai else t("result.win")
                color = c["plus"] if result.sign == PLUS else c["minus"]
                message = t("panel.det.final", det=result.determinant)
            self.status.configure(text=text, fg=color)
        elif self.thinking:
            self.status.configure(text=t("game.thinking"), fg=c["accent"])
        else:
            player = self.game.player
            self.status.configure(
                text=t("game.turn", who=t(player.title), sign=sign_label(player.sign)),
                fg=c["plus"] if player.sign == PLUS else c["minus"],
            )
            if not message:
                message = (
                    t("game.pick_cell", digit=self.selected_digit)
                    if self.selected_digit
                    else t("game.pick_digit")
                )

        coin = self.setup.get("coin_result")
        if coin and not self.game.history and result is None:
            first = self.game.players[0]
            message = t("game.coin", who=t(first.title))
        self.message_label.configure(text=message)

    def _render_readout(self) -> None:
        t, c = self.app.t, self.app.colors
        cells = self.game.cells
        if self.game.finished:
            det = rules.determinant(cells)
            self.det_label.configure(
                text=f"{det:+d}", fg=c["plus"] if det > 0 else c["minus"] if det < 0 else c["accent"]
            )
            a, b = rules.group_sums(cells)
            self.sums_label.configure(text=t("panel.sums", a=a, b=b))
        else:
            a, b = projected_sums(cells)
            value = a - b
            self.det_label.configure(
                text=f"≈ {value:+.0f}",
                fg=c["plus"] if value > 0 else c["minus"] if value < 0 else c["accent"],
            )
            self.sums_label.configure(text=f"{t('panel.forecast')}:  " + t("panel.sums", a=a, b=b))

    def _render_log(self) -> None:
        t = self.app.t
        lines = [
            t(
                "game.move",
                who=t(self.game.players[player].title),
                digit=digit,
                cell=rules.cell_name(index),
            )
            for player, digit, index in self.log_entries
        ]
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.insert("1.0", "\n".join(lines))
        self.log.yview_moveto(0.0)
        self.log.configure(state="disabled")

    def _render_buttons(self) -> None:
        finished = self.game.finished
        self.hint_button.set_enabled(not finished and self.human_turn and not self.thinking)
        self.undo_button.set_enabled(bool(self.game.history) and not self.thinking)
        self.restart_button.set_text(
            self.app.t("result.again") if finished else self.app.t("game.restart")
        )
        self.restart_button.set_kind("primary" if finished else "ghost")
