import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""

    # Find portfolio
    portfolio = db.execute("""
    SELECT
        stock,
        SUM(CASE WHEN type = 'buy' THEN shares ELSE - shares END) AS shares_owned,
        price,
        SUM(CASE WHEN type = 'buy' THEN total_cost ELSE - total_cost END) AS holding_value
    FROM
        transactions
    WHERE
        user_id = ?
    GROUP BY
        stock
    HAVING
        shares_owned > 0
    """, session["user_id"])

    # Calculate cash balance
    row = db.execute("SELECT cash FROM users WHERE id = ?", session["user_id"])
    cash = float(row[0]["cash"])

    # Calculate current stock price for each stock in user's portfolio
    # create an empty dictionary for stocks and prices
    # for each stock in portfolio
    # take the stock name and lookup the stock price
    # create a key-value pair in the dictionary for each stock in the portfolio
    price_dict = {}
    for row in portfolio:
        price_dict[row["stock"]] = lookup(row["stock"])

    # Calculate the total value of stocks
    # User list comprehension instead of normal for loop
    total_stocks_value = sum(int(row["shares_owned"]) *
                             price_dict[row["stock"]]["price"] for row in portfolio)

    # Calculate the grand total (current value of all your stocks + cash balance)
    grand_total = cash + total_stocks_value

    # Return template
    return render_template("index.html", portfolio=portfolio, price_dict=price_dict, cash=cash, grand_total=grand_total)


@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    # Condition for POST
    if request.method == "POST":
        # Ensure valid stock symbol was submitted
        if not request.form.get("symbol"):
            return apology("must enter valid stock symbol", 400)

        # Ensure valid number of shares was submitted
        # Must be int
        try:
            shares = int(request.form.get("shares"))
        except ValueError:
            return apology("must enter valid number of shares", 400)
        # Must be greater than 0 and not a float
        if not shares:
            return apology("must enter valid number of shares", 400)
        elif shares <= 0:
            return apology("must enter valid number of shares", 400)

        # Get stock data from the Yahoo finance API
        stock_data = lookup(request.form.get("symbol"))
        if stock_data == None:
            return apology("must enter valid stock symbol", 400)
        print(stock_data)

        # SELECT user's cash from finance.db
        cash = db.execute("SELECT cash FROM users WHERE id = ?", session["user_id"])
        print(cash)

        # Calculate total cost of purchase
        cost = shares * (stock_data["price"])
        # print(cost)

        # Check if user has enough cash to complete the transaction; if not, throw apology
        if cash[0]["cash"] < cost:
            return apology("insufficient cash :(", 403)

        # INSERT INTO transactions table the transaction history
        db.execute("INSERT INTO transactions (user_id, stock, price, shares, type, total_cost) VALUES (?, ?, ?, ?, ?, ?)",
                   session["user_id"], request.form.get("symbol"), stock_data["price"], shares, "buy", cost)

        # Update users > cash amount after transactions
        cash_update = cash[0]["cash"] - cost
        db.execute("UPDATE users SET cash = ? WHERE id = ?", cash_update, session["user_id"])

        # Upon completion, redirect to homepage
        return redirect("/")

    # Condition for GET
    return render_template("buy.html")


@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    # Create a variable to store the data from the query, based on user_id, order by newest transaction first
    history = db.execute(
        "SELECT stock, price, shares, type, total_cost, created_at FROM transactions WHERE user_id = ? ORDER BY created_at DESC", session["user_id"])

    # Render the data in the html template
    return render_template("history.html", history=history)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""

    # User made a POST request in quote.html
    if request.method == "POST":
        if not request.form.get("symbol"):
            return apology("must provide stock symbol", 400)
        stock_value = lookup(request.form.get("symbol"))
        if not stock_value:
            return apology("must provide valid stock symbol", 400)

        print(stock_value)  # TEST: to preview lookup return

        return render_template("quoted.html", stock=stock_value)

    # User reaches route via GET (clicked on a link, etc.)
    if request.method == "GET":
        return render_template("quote.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    # Forget any user_id
    session.clear()

    # User reaches route via POST
    if request.method == "POST":
        # Ensure form fields wre submitted correctly
        if not request.form.get("username"):
            return apology("must provide username", 400)
        elif not request.form.get("password"):
            return apology("must provide password", 400)
        elif not request.form.get("confirmation", 400) or (request.form.get("password") != request.form.get("confirmation")):
            return apology("must provide valid password confirmation", 400)

        # Check if username already exists
        username_check = db.execute(
            "SELECT username FROM users WHERE username = ?", request.form.get("username"))
        if username_check:
            return apology("must provide valid username", 400)

        # INSERT new user data in database
        db.execute("INSERT INTO users (username, hash) VALUES (?, ?)", request.form.get(
            "username"), generate_password_hash(request.form.get("password")))

        # Redirect user to home page
        return redirect("/login")

    # User reached route via GET (as in by clicking a link or a redirect)
    else:
        return render_template("register.html")


@app.route("/reset", methods=["GET", "POST"])
@login_required
def reset():
    """Reset password"""
    # POST condition
    if request.method == "POST":
        # Ensure password and confirmation fields are the same
        if request.form.get("password") != request.form.get("confirmation"):
            return apology("password and confirmation do not match", 400)

        # Ensure the current password is correct; check if it matches pw in database
        row = db.execute("SELECT hash FROM users WHERE id = ?", session["user_id"])
        # test row
        print(row)
        if check_password_hash(row[0]["hash"], request.form.get("password")) != True:
            return apology("invalid password entered", 400)

        # Update the password in the database
        new_hash = generate_password_hash(request.form.get("new_password"))
        db.execute("UPDATE users SET hash = ? WHERE id = ?", new_hash, session["user_id"])
        # Return the user to the password reset page
        flash("Password successfully reset!")
        return redirect("/reset")

    # GET condition
    else:
        return render_template("reset.html")


@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    # POST condition
    if request.method == "POST":
        # Ensure valid stock symbol was submitted
        if not request.form.get("symbol"):
            return apology("must enter valid stock symbol", 400)

        # Ensure shares numerical value is accurate
        try:
            shares = int(request.form.get("shares"))

            # Number of shares must be greater than 0 and an integer
            if shares <= 0:
                return apology("must enter valid number of shares1", 400)
        except ValueError:
            return apology("must enter valid number of shares2", 400)

        # Get stock data from the Yahoo finance API
        stock_data = lookup(request.form.get("symbol"))
        if stock_data == None:
            return apology("must enter valid stock symbol", 400)
        print(stock_data)

        # Query total shares owned of user selected stock so long as there is more than 1 share
        shares_owned = db.execute("""
            SELECT user_id, stock, SUM(CASE WHEN type = 'buy' THEN shares WHEN type = 'sell' THEN -shares ELSE 0 END) AS total_shares
            FROM transactions
            WHERE user_id = ? AND stock = ?
            GROUP BY user_id, stock
            HAVING total_shares > 0
            """, session["user_id"], stock_data["symbol"])

        # TEST PRINT FUNCTIONS
        # print(stock_data)
        # print(shares)
        # print(shares_owned)

        if shares > shares_owned[0]["total_shares"]:
            return apology("must enter valid number of shares3", 400)
        else:
            # Calculate cost of sell
            cost = shares * float(stock_data["price"])
            # Update database with sell transaction
            db.execute("INSERT INTO transactions (user_id, stock, price, shares, type, total_cost) VALUES (?, ?, ?, ?, ?, ?)",
                       session["user_id"], request.form.get("symbol"), stock_data["price"], shares, "sell", cost)

            # SELECT user's cash from finance.db
            cash = db.execute("SELECT cash FROM users WHERE id = ?", session["user_id"])
            # Update user > cash amount after sell transaction
            cash_update = cash[0]["cash"] + cost
            db.execute("UPDATE users SET cash = ? WHERE id = ?", cash_update, session["user_id"])

            # Redirect to homepage
            return redirect("/")

    # GET condition
    # Find portfolio to populate select dropdown in HTML form
    portfolio = db.execute("""
    SELECT
        stock,
        SUM(CASE WHEN type = 'buy' THEN shares ELSE - shares END) AS shares_owned,
        price,
        SUM(CASE WHEN type = 'buy' THEN total_cost ELSE - total_cost END) AS holding_value
    FROM
        transactions
    WHERE
        user_id = ?
    GROUP BY
        stock
    HAVING
        shares_owned > 0
    """, session["user_id"])

    return render_template("sell.html", portfolio=portfolio)
