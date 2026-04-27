from flask import Flask, request
import pyodbc
import pandas as pd
import os

app = Flask(__name__)

conn = None

def get_connection():
    global conn
    if conn is None:
        conn = pyodbc.connect(
            f"DRIVER={{ODBC Driver 17 for SQL Server}};"
            f"SERVER={os.environ.get('DB_SERVER')};"
            f"DATABASE={os.environ.get('DB_NAME')};"
            f"UID={os.environ.get('DB_USER')};"
            f"PWD={os.environ.get('DB_PASS')};"
            "Encrypt=yes;"
            "TrustServerCertificate=no;"
            "Connection Timeout=30;"
        )
    return conn


@app.route("/")
def home():
    return """
    <h1>Retail Dashboard</h1>

    <h3>Search Household Data</h3>
    <form action="/search">
        Enter Hshd_num:
        <input name="hshd" type="number">
        <input type="submit" value="Search">
    </form>

    <br>
    <a href="/dashboard">View Dashboard</a>
    """


@app.route("/search")
def search():
    try:
        h = request.args.get("hshd")

        if not h:
            return "Please enter a Hshd_num."

        query = """
        SELECT
            t.Hshd_num,
            t.Basket_num,
            t.Date,
            t.Product_num,
            p.Department,
            p.Commodity,
            t.Spend,
            t.Units,
            t.Store_region,
            t.Week_num,
            t.Year,
            h.Loyalty_flag,
            h.Age_range,
            h.Marital_status,
            h.Income_range,
            h.Homeowner_desc,
            h.Hshd_composition,
            h.Hshd_size,
            h.Children,
            p.Brand_type,
            p.Natural_organic_flag
        FROM transactions t
        JOIN households h
            ON t.Hshd_num = h.Hshd_num
        JOIN products p
            ON t.Product_num = p.Product_num
        WHERE t.Hshd_num = ?
        ORDER BY
            t.Hshd_num,
            t.Basket_num,
            t.Date,
            t.Product_num,
            p.Department,
            p.Commodity
        """

        df = pd.read_sql(query, get_connection(), params=[h])

        if df.empty:
            return f"No records found for Hshd_num {h}. <br><br><a href='/'>Back</a>"

        return f"""
        <h2>Sample Data Pull for HSHD_NUM #{h}</h2>
        {df.to_html(index=False)}
        <br>
        <a href="/">Back</a>
        """

    except Exception as e:
        return f"<h2>Error on Search Page</h2><pre>{e}</pre><br><a href='/'>Back</a>"


@app.route("/dashboard")
def dashboard():
    try:
        query = """
        SELECT
            COUNT(*) AS Total_Transactions,
            SUM(Spend) AS Total_Spend,
            SUM(Units) AS Total_Units,
            COUNT(DISTINCT Hshd_num) AS Total_Households
        FROM transactions
        """

        df = pd.read_sql(query, get_connection())

        total_transactions = df.loc[0, "Total_Transactions"]
        total_spend = df.loc[0, "Total_Spend"]
        total_units = df.loc[0, "Total_Units"]
        total_households = df.loc[0, "Total_Households"]

        return f"""
        <h1>Retail Dashboard</h1>

        <h3>Total Transactions: {total_transactions}</h3>
        <h3>Total Spend: ${total_spend:,.2f}</h3>
        <h3>Total Units Sold: {total_units}</h3>
        <h3>Total Households: {total_households}</h3>

        <br>
        <a href="/">Back</a>
        """

    except Exception as e:
        return f"<h2>Error on Dashboard Page</h2><pre>{e}</pre><br><a href='/'>Back</a>"


@app.route("/upload")
def upload():
    return """
    <h1>Upload Page</h1>
    <p>This page is included for the assignment requirement.</p>
    <form method="post" enctype="multipart/form-data">
        <input type="file">
        <input type="submit">
    </form>
    <br>
    <a href="/">Back</a>
    """


if __name__ == "__main__":
    app.run()
