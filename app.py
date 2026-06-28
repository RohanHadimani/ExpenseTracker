from flask import Flask, render_template, request, redirect
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///expenses.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    date = db.Column(db.Date, nullable=False)


@app.route("/")
def home():
    search = request.args.get("search", "")
    if search:
        expenses = Expense.query.filter(
        Expense.title.ilike(f"%{search}%")).all()
    else:
        expenses = Expense.query.all()
    total = sum(expense.amount for expense in expenses)
    categories = len(set(expense.category for expense in expenses))
    return render_template("index.html", expenses=expenses, total=total, search=search, categories=categories)

@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"]
    amount = request.form["amount"]
    category = request.form["category"]

    expense = Expense(
        title=title,
        amount=float(amount),
        category=category,
        date=datetime.today().date()
    )

    db.session.add(expense)
    db.session.commit()

    return redirect("/")

@app.route("/delete/<int:id>")
def delete(id):
    expense = Expense.query.get_or_404(id)
    db.session.delete(expense)
    db.session.commit()
    return redirect("/")

@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit(id):
    expense = Expense.query.get_or_404(id)
    if request.method == "POST":
        expense.title = request.form["title"]
        expense.amount = float(request.form["amount"])
        expense.category = request.form["category"]
        db.session.commit()
        return redirect("/")
    return render_template("edit.html", expense=expense)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

    app.run(debug=True)