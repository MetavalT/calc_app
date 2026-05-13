from flask import Flask, render_template, request, redirect, jsonify
import json
import sympy as sp
from datetime import datetime

app = Flask(__name__)

FORMULA_FILE = "formulas.json"
CALC_FILE = "calculations.json"


# ---------- Helpers ----------

def load_json(file):
    with open(file, "r") as f:
        return json.load(f)


def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)


def calculate(expression, inputs):
    lhs, rhs = expression.split("=")
    expr = sp.sympify(rhs)
    result = expr.subs(inputs)
    return float(result)


# ---------- Routes ----------

@app.route("/", methods=["GET", "POST"])
def index():
    formulas = load_json(FORMULA_FILE)

    if request.method == "POST":
        formula_id = int(request.form["formula_id"])
        selected = next(f for f in formulas if f["id"] == formula_id)

        inputs = {}
        for var in selected["variables"]:
            inputs[var] = float(request.form[var])

        result = calculate(selected["expression"], inputs)

        # Save calculation
        calculations = load_json(CALC_FILE)
        calculations.append({
            "name": selected["name"],
            "inputs": inputs,
            "result": result,
            "timestamp": datetime.now().isoformat()
        })
        save_json(CALC_FILE, calculations)

        return render_template("index.html", formulas=formulas, result=result)

    return render_template("index.html", formulas=formulas)


@app.route("/add_formula", methods=["GET", "POST"])
def add_formula():
    if request.method == "POST":
        new_formula = json.loads(request.form["formula_json"])

        formulas = load_json(FORMULA_FILE)
        new_formula["id"] = len(formulas) + 1
        formulas.append(new_formula)

        save_json(FORMULA_FILE, formulas)

        return redirect("/")

    return render_template("add_formula.html")


@app.route("/history")
def history():
    calculations = load_json(CALC_FILE)

    filter_type = request.args.get("filter")

    now = datetime.now()

    def filter_data(calc):
        t = datetime.fromisoformat(calc["timestamp"])
        if filter_type == "day":
            return t.date() == now.date()
        elif filter_type == "week":
            return t.isocalendar()[1] == now.isocalendar()[1]
        elif filter_type == "month":
            return t.month == now.month
        return True

    filtered = list(filter(filter_data, calculations))

    return render_template("history.html", calculations=filtered)
    

if __name__ == "__main__":
    app.run(debug=True)