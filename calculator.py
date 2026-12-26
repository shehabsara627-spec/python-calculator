import ast
import operator
import tkinter as tk

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate(expression):
    """Calculate an arithmetic expression safely (without eval)."""

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.left), visit(node.right))
        if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.operand))
        raise ValueError("invalid expression")

    text = expression.replace("×", "*").replace("÷", "/").replace("%", "/100")
    return visit(ast.parse(text, mode="eval").body)


class Calculator(tk.Tk):
    BUTTONS = [
        ["C", "⌫", "%", "÷"],
        ["7", "8", "9", "×"],
        ["4", "5", "6", "-"],
        ["1", "2", "3", "+"],
        ["±", "0", ".", "="],
    ]

    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.geometry("340x480")
        self.minsize(280, 400)
        self.configure(bg="#1e1e1e")

        self.text = tk.StringVar()
        self.just_calculated = False

        tk.Label(
            self,
            textvariable=self.text,
            anchor="e",
            font=("Segoe UI", 30),
            bg="#1e1e1e",
            fg="white",
            padx=15,
            pady=25,
        ).grid(row=0, column=0, columnspan=4, sticky="nsew")

        for r, row in enumerate(self.BUTTONS, start=1):
            for c, key in enumerate(row):
                if key == "=":
                    color = "#ff9500"
                elif key in "÷×-+":
                    color = "#505050"
                else:
                    color = "#333333"
                # tk.Label works as a button so colors also show on macOS
                button = tk.Label(
                    self,
                    text=key,
                    font=("Segoe UI", 18),
                    bg=color,
                    fg="white",
                    cursor="hand2",
                )
                button.bind("<Button-1>", lambda e, k=key: self.press(k))
                button.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)

        for c in range(4):
            self.columnconfigure(c, weight=1, uniform="col")
        for r in range(1, 6):
            self.rowconfigure(r, weight=1, uniform="row")

        self.bind("<Key>", self.on_key)

    def press(self, key):
        current = self.text.get()
        if current == "Error":
            current = ""

        if key == "C":
            current = ""
        elif key == "⌫":
            current = current[:-1]
        elif key in ("=", "±"):
            if not current:
                return
            try:
                result = evaluate(current)
                if key == "±":
                    result = -result
                current = f"{result:.12g}"
            except (SyntaxError, ValueError, ZeroDivisionError, OverflowError):
                current = "Error"
        else:
            # A new number after "=" starts a new calculation
            if self.just_calculated and (key.isdigit() or key == "."):
                current = ""
            current += key

        self.just_calculated = key == "="
        self.text.set(current)

    def on_key(self, event):
        keys = {"*": "×", "/": "÷", "\r": "=", "=": "=", "\x08": "⌫", "\x1b": "C"}
        char = event.char
        if char in keys:
            self.press(keys[char])
        elif char and char in "0123456789.+-%":
            self.press(char)


if __name__ == "__main__":
    Calculator().mainloop()
