from flask import Flask, render_template, request
from sympy import sympify, symbols
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
import random

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/theory")
def theory():
    return render_template("theory.html")


@app.route("/examples")
def examples():
    return render_template("examples.html")

@app.route("/practice", methods=["GET", "POST"])
def practice():
    result = None
    expr = ""

    if request.method == "POST":
        expr = request.form.get("expr", "")
        try:
            symbolic = sympify(expr)
            numeric = symbolic.evalf()
            result = f"{symbolic} = {numeric}"
        except Exception:
            result = "Помилка у введенні математичного виразу. Перевірте синтаксис."

    return render_template("practice.html", result=result, expr=expr)


@app.route("/graph", methods=["GET", "POST"])
def graph():
    filename = None
    func_str = ""

    if request.method == "POST":
        func_str = request.form.get("func", "").strip()

        func_str = func_str.replace("^", "**")

        import re
        func_str = re.sub(r'(\d)(x)', r'\1*\2', func_str) 
        func_str = re.sub(r'(x)(\d)', r'\1*\2', func_str) 

        try:
            x = symbols("x")
            f = sympify(func_str)

            xs = np.linspace(-10, 10, 400)
            ys = [f.subs(x, val) for val in xs]

            plt.figure(figsize=(7, 4))
            plt.plot(xs, ys, color="#4d80ff", linewidth=2)
            plt.grid(True)
            plt.xlabel("x")
            plt.ylabel("f(x)")
            plt.title(f"Графік функції: {func_str}")

            static_dir = os.path.join(BASE_DIR, "static")
            os.makedirs(static_dir, exist_ok=True)

            filename = "graph.png"
            filepath = os.path.join(static_dir, filename)

            plt.savefig(filepath, bbox_inches="tight", dpi=140)
            plt.close()

        except Exception:
            filename = None

    return render_template("graph.html", filename=filename, func=func_str)

@app.route("/test", methods=["GET", "POST"])
def test():
    tasks = [
        ("Обчисліть √49", "7"),
        ("Спростіть дроб: 12/18", "2/3"),
        ("Обчисліть 5²", "25"),
        ("Знайдіть корінь рівняння: x + 5 = 12", "7"),
        ("Обчисліть: 3/4 + 1/2", "5/4"),
        ("Спростіть: √81", "9"),
        ("Обчисліть 2³", "8"),
        ("Розвʼяжіть: 3x = 21", "7"),
        ("Обчисліть: 15/5", "3"),
        ("Спростіть: 20/50", "2/5"),
        ("Знайдіть √121", "11"),
        ("Обчисліть: 10²", "100"),
        ("Спростіть: 9/27", "1/3"),
        ("Розвʼяжіть: x – 4 = 9", "13")
    ]

    selected = random.sample(tasks, 12)
    score = None

    if request.method == "POST":
        score = 0

        for i, (question, correct) in enumerate(selected):
            user_answer = request.form.get(f"q{i}", "").strip().replace(" ", "")
            if user_answer == correct.replace(" ", ""):
                score += 1

        return render_template("test.html", selected=selected, score=score)

    return render_template("test.html", selected=selected, score=None)

if __name__ == "__main__":
    app.run(debug=True)
