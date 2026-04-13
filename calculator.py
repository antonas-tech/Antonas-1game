#!/usr/bin/env python3
"""Graphical calculator application built with tkinter."""

import tkinter as tk
from tkinter import font as tkfont
import math
import re


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("380x560")
        self.resizable(False, False)
        self.configure(bg="#1e1e2e")

        self._expression = ""
        self._display_text = tk.StringVar(value="0")

        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        display_frame = tk.Frame(self, bg="#1e1e2e", pady=10, padx=10)
        display_frame.pack(fill=tk.X)

        display_font = tkfont.Font(family="Helvetica", size=32, weight="bold")
        small_font = tkfont.Font(family="Helvetica", size=14)

        self._expr_label = tk.Label(
            display_frame, text="", anchor="e",
            bg="#1e1e2e", fg="#7f849c", font=small_font,
        )
        self._expr_label.pack(fill=tk.X)

        self._display = tk.Label(
            display_frame, textvariable=self._display_text, anchor="e",
            bg="#1e1e2e", fg="#cdd6f4", font=display_font,
        )
        self._display.pack(fill=tk.X)

        btn_frame = tk.Frame(self, bg="#1e1e2e", padx=10, pady=5)
        btn_frame.pack(fill=tk.BOTH, expand=True)

        buttons = [
            ("C",  0, 0, "#f38ba8", "#1e1e2e"), ("±",  0, 1, "#a6adc8", "#1e1e2e"),
            ("%",  0, 2, "#a6adc8", "#1e1e2e"), ("÷",  0, 3, "#f9e2af", "#1e1e2e"),
            ("7",  1, 0, "#45475a", "#cdd6f4"), ("8",  1, 1, "#45475a", "#cdd6f4"),
            ("9",  1, 2, "#45475a", "#cdd6f4"), ("×",  1, 3, "#f9e2af", "#1e1e2e"),
            ("4",  2, 0, "#45475a", "#cdd6f4"), ("5",  2, 1, "#45475a", "#cdd6f4"),
            ("6",  2, 2, "#45475a", "#cdd6f4"), ("−",  2, 3, "#f9e2af", "#1e1e2e"),
            ("1",  3, 0, "#45475a", "#cdd6f4"), ("2",  3, 1, "#45475a", "#cdd6f4"),
            ("3",  3, 2, "#45475a", "#cdd6f4"), ("+",  3, 3, "#f9e2af", "#1e1e2e"),
            ("√",  4, 0, "#a6adc8", "#1e1e2e"), ("0",  4, 1, "#45475a", "#cdd6f4"),
            (".",  4, 2, "#45475a", "#cdd6f4"), ("=",  4, 3, "#a6e3a1", "#1e1e2e"),
        ]

        btn_font = tkfont.Font(family="Helvetica", size=18, weight="bold")

        for text, row, col, bg, fg in buttons:
            btn = tk.Button(
                btn_frame, text=text, font=btn_font,
                bg=bg, fg=fg, activebackground=bg, activeforeground=fg,
                bd=0, highlightthickness=0, relief="flat",
                command=lambda t=text: self._on_button(t),
            )
            btn.grid(row=row, column=col, sticky="nsew", padx=4, pady=4, ipady=10)

        for i in range(5):
            btn_frame.rowconfigure(i, weight=1)
        for j in range(4):
            btn_frame.columnconfigure(j, weight=1)

    def _bind_keys(self):
        self.bind("<Key>", self._on_key)

    def _on_key(self, event):
        key_map = {
            "0": "0", "1": "1", "2": "2", "3": "3", "4": "4",
            "5": "5", "6": "6", "7": "7", "8": "8", "9": "9",
            ".": ".", "+": "+", "-": "−", "*": "×", "/": "÷",
            "percent": "%", "Return": "=", "KP_Enter": "=",
            "equal": "=", "Escape": "C", "Delete": "C", "BackSpace": "C",
        }
        action = key_map.get(event.keysym)
        if action:
            self._on_button(action)

    def _on_button(self, text):
        if text == "C":
            self._expression = ""
            self._display_text.set("0")
            self._expr_label.config(text="")
            return

        if text == "±":
            self._toggle_sign()
            return

        if text == "√":
            self._apply_sqrt()
            return

        if text == "%":
            self._apply_percent()
            return

        if text == "=":
            self._evaluate()
            return

        op_map = {"÷": "/", "×": "*", "−": "-", "+": "+"}
        if text in op_map:
            if self._expression and self._expression[-1] in "+-*/":
                self._expression = self._expression[:-1]
            self._expression += op_map[text]
            self._expr_label.config(text=self._pretty(self._expression))
            return

        if text == "." and self._last_number_has_dot():
            return

        self._expression += text
        self._display_text.set(self._pretty(self._expression))

    def _toggle_sign(self):
        if not self._expression:
            return
        match = re.search(r"([\d.]+)$", self._expression)
        if match:
            num = match.group()
            start = match.start()
            if start > 0 and self._expression[start - 1] == "-":
                if start < 2 or self._expression[start - 2] in "+-*/":
                    self._expression = self._expression[:start - 1] + num
                else:
                    self._expression = self._expression[:start] + "(-" + num + ")"
            else:
                self._expression = self._expression[:start] + "(-" + num + ")"
            self._display_text.set(self._pretty(self._expression))

    def _apply_sqrt(self):
        try:
            val = self._current_value()
            if val < 0:
                self._display_text.set("Error")
                self._expression = ""
                return
            result = math.sqrt(val)
            self._expression = self._format_number(result)
            self._display_text.set(self._pretty(self._expression))
            self._expr_label.config(text=f"√{self._format_number(val)}")
        except Exception:
            self._display_text.set("Error")
            self._expression = ""

    def _apply_percent(self):
        try:
            val = self._current_value()
            result = val / 100
            self._expression = self._format_number(result)
            self._display_text.set(self._pretty(self._expression))
        except Exception:
            pass

    def _evaluate(self):
        if not self._expression:
            return
        try:
            expr = self._expression
            self._expr_label.config(text=self._pretty(expr) + " =")
            result = eval(expr)  # noqa: S307
            self._expression = self._format_number(result)
            self._display_text.set(self._pretty(self._expression))
        except ZeroDivisionError:
            self._display_text.set("Cannot divide by 0")
            self._expression = ""
        except Exception:
            self._display_text.set("Error")
            self._expression = ""

    def _current_value(self) -> float:
        if not self._expression:
            return 0.0
        try:
            return float(eval(self._expression))  # noqa: S307
        except Exception:
            return 0.0

    def _last_number_has_dot(self) -> bool:
        parts = re.split(r"[+\-*/]", self._expression)
        return "." in parts[-1] if parts else False

    @staticmethod
    def _format_number(value) -> str:
        if isinstance(value, float) and value == int(value) and abs(value) < 1e15:
            return str(int(value))
        return str(value)

    @staticmethod
    def _pretty(expr: str) -> str:
        return (
            expr.replace("/", " ÷ ")
                .replace("*", " × ")
                .replace("-", " − ")
                .replace("+", " + ")
        )


def main():
    app = Calculator()
    app.mainloop()


if __name__ == "__main__":
    main()
