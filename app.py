from flask import Flask, render_template, request, redirect
import csv
from datetime import datetime
import matplotlib.pyplot as plt
import os

app = Flask(__name__)
CSV_FILE = "expenses.csv"

# Read expenses from CSV
def read_expenses():
    expenses = []
    try:
        with open(CSV_FILE, "r") as file:
            reader = csv.DictReader(file)
            for row in reader:
                expenses.append(row)
    except FileNotFoundError:
        pass
    return expenses

# Add expense to CSV
def add_expense(amount, category, date):
    fieldnames = ["amount", "category", "date"]
    with open(CSV_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if file.tell() == 0:
            writer.writeheader()
        writer.writerow({"amount": amount, "category": category, "date": date})

# Generate chart
def generate_chart(totals):
    categories = list(totals.keys())
    amounts = [totals[cat] for cat in categories]
    
    plt.figure(figsize=(6,4))
    plt.bar(categories, amounts, color='skyblue')
    plt.xlabel('Category')
    plt.ylabel('Total Amount')
    plt.title('Expenses by Category')
    plt.tight_layout()
    
    chart_path = os.path.join("static", "chart.png")
    plt.savefig(chart_path)
    plt.close()
    return chart_path

# Home route
@app.route("/")
def index():
    expenses = read_expenses()
    totals = {}
    for e in expenses:
        cat = e["category"]
        totals[cat] = totals.get(cat, 0) + float(e["amount"])
    
    chart_path = generate_chart(totals) if totals else None
    return render_template("index.html", expenses=expenses, totals=totals, chart_path=chart_path)

# Add expense route
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        amount = request.form["amount"]
        category = request.form["category"]
        date = request.form["date"]
        if not date:
            date = datetime.today().strftime("%Y-%m-%d")
        add_expense(amount, category, date)
        return redirect("/")
    return render_template("add_expense.html")

if __name__ == "__main__":
    app.run(debug=True)
