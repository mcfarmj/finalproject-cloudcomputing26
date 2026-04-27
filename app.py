from flask import Flask, request
import pyodbc
import pandas as pd
import os

app = Flask(__name__)

# Database connection using environment variables from Azure
conn = pyodbc.connect(
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={os.environ.get('DB_SERVER')};"
    f"DATABASE={os.environ.get('DB_NAME')};"
    f"UID={os.environ.get('DB_USER')};"
    f"PWD={os.environ.get('DB_PASS')}"
)

@app.route('/')
def home():
    return '''
    <h2>Retail Dashboard</h2>
    <form action="/search">
        Enter Hshd_num: <input name="hshd">
        <input type="submit">
    </form>
    <br>
    <a href="/dashboard">View Dashboard</a>
    '''

@app.route('/search')
def search():
    h = request.args.get('hshd')

    if not h:
        return "Please enter a Hshd_num"

    query = f"""
    SELECT *
    FROM transactions t
    JOIN households h ON t.Hshd_num = h.Hshd_num
    JOIN products p ON t.Product_num = p.Product_num
    WHERE t.Hshd_num = {h}
    ORDER BY t.Hshd_num, Basket_num, Date, Product_num
    """

    df = pd.read_sql(query, conn)

    if df.empty:
        return "No data found"

    return df.to_html()

@app.route('/dashboard')
def dashboard():
    df = pd.read_sql("SELECT * FROM transactions", conn)
    total_spend = df['Spend'].sum()
    total_transactions = len(df)

    return f"""
    <h1>Dashboard</h1>
    <p>Total Spend: ${total_spend}</p>
    <p>Total Transactions: {total_transactions}</p>
    <a href="/">Back</a>
    """

# IMPORTANT for Azure
if __name__ == "__main__":
    app.run()
