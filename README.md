# CS50 Finance

A web application that simulates stock trading, built as part of [CS50x Problem Set 9](https://cs50.harvard.edu/x/psets/9/finance/). Users can look up real stock quotes, buy and sell shares, and track their portfolio — all with virtual currency starting at $10,000.

## Features

- **Register / Login / Logout** — Account creation with hashed passwords and session-based authentication.
- **Quote** — Look up a stock's current price by symbol (powered by Yahoo Finance).
- **Buy** — Purchase shares of a stock, deducting the cost from the user's cash balance.
- **Sell** — Sell shares the user owns, crediting proceeds back to their cash balance.
- **Portfolio** — Dashboard showing all holdings with real-time prices, position values, cash balance, and grand total.
- **History** — Full transaction log of all buys and sells with timestamps.
- **Reset Password** — Change password while logged in (personal touch beyond the spec).

## Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Backend   | Python, Flask                       |
| Database  | SQLite (via CS50's `SQL` library)   |
| Frontend  | Jinja2, Bootstrap 5, HTML/CSS       |
| Auth      | Werkzeug password hashing           |
| Sessions  | Flask-Session (filesystem-backed)   |
| API       | Yahoo Finance (real-time quotes)    |

## Project Structure

```
finance/
├── app.py              # Flask routes and application logic
├── helpers.py          # Utility functions (lookup, usd filter, apology, login_required)
├── finance.db          # SQLite database
├── requirements.txt    # Python dependencies
├── static/
│   └── styles.css      # Custom styles
└── templates/
    ├── layout.html     # Base template (navbar, footer)
    ├── index.html      # Portfolio dashboard
    ├── buy.html        # Buy stock form
    ├── sell.html       # Sell stock form
    ├── quote.html      # Quote search form
    ├── quoted.html     # Quote results
    ├── history.html    # Transaction history
    ├── login.html      # Login form
    ├── register.html   # Registration form
    ├── reset.html      # Password reset form
    └── apology.html    # Error page
```

## Database Schema

**users** — account info and cash balance

| Column   | Type    | Notes                        |
|----------|---------|------------------------------|
| id       | INTEGER | Primary key, autoincrement   |
| username | TEXT    | Unique, not null             |
| hash     | TEXT    | Password hash                |
| cash     | NUMERIC | Default $10,000.00           |

**transactions** — buy/sell records

| Column         | Type    | Notes                              |
|----------------|---------|------------------------------------|
| transaction_id | INTEGER | Primary key, autoincrement         |
| user_id        | INTEGER | Foreign key → users(id)            |
| stock          | TEXT    | Stock symbol                       |
| price          | REAL    | Price per share at time of trade   |
| shares         | INTEGER | Number of shares                   |
| type           | TEXT    | `buy` or `sell`                    |
| total_cost     | REAL    | Total transaction value            |
| created_at     | TEXT    | Timestamp (defaults to now)        |

## Getting Started

### Prerequisites

- Python 3

### Install & Run

```bash
pip install -r requirements.txt
flask run
```

The app will be available at `http://127.0.0.1:5000`.

## About CS50 Finance

This project is from [CS50's Introduction to Computer Science](https://cs50.harvard.edu/x/) — Problem Set 9. The assignment requires implementing a full-stack web app where users can:

- Register and log in to a personal account
- Look up real stock prices
- Buy and sell shares with server-side validation
- View a portfolio summarising current holdings and total value
- Browse a complete history of transactions

The distribution code provides the Flask skeleton, `helpers.py` utilities, and a base `layout.html` template. Students implement the core routes (`register`, `quote`, `buy`, `sell`, `index`, `history`), design the database schema, and build out the templates.
