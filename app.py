from flask import Flask, render_template
import mysql.connector
import config

app = Flask(__name__)

def get_connection():
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASS,
        database=config.DB_NAME
    )

# ✅ Place fetch_chart_data here
def fetch_chart_data():
    conn = get_connection()
    cursor = conn.cursor()

    # Orders per Product
    cursor.execute("""
        SELECT p.name, SUM(oi.quantity) AS total_orders
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_orders DESC
    """)
    orders_per_product = [
        {"product": row[0], "total_orders": int(row[1])} 
        for row in cursor.fetchall()
    ]

    # Payments per Month (only 2025)
    cursor.execute("""
        SELECT DATE_FORMAT(payment_date, '%Y-%m') AS month, SUM(amount) AS total
        FROM payments
        WHERE YEAR(payment_date) = 2025
        GROUP BY month
        ORDER BY month
    """)
    payments_per_month = [
        {"month": row[0], "total": float(row[1])} 
        for row in cursor.fetchall()
    ]

    # Orders by Category
    cursor.execute("""
        SELECT p.category, SUM(oi.quantity) AS total_orders
        FROM order_items oi
        JOIN products p ON oi.product_id = p.product_id
        GROUP BY p.category
    """)
    orders_by_category = [
        {"category": row[0], "total_orders": int(row[1])} 
        for row in cursor.fetchall()
    ]

    cursor.close()
    conn.close()

    return {
        "orders_per_product": orders_per_product,
        "payments_per_month": payments_per_month,
        "orders_by_category": orders_by_category
    }


# Your Flask route
@app.route("/")
def index():
    counts = {
        "total_products": 0,
        "total_customers": 0,
        "total_orders": 0,
        "total_payments": 0
    }

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")
    counts['total_products'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM customers")
    counts['total_customers'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM orders")
    counts['total_orders'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM payments")
    counts['total_payments'] = cursor.fetchone()[0]

    cursor.close()
    conn.close()

    charts = fetch_chart_data()  # Call the function here

    return render_template("index.html", counts=counts, charts=charts)


if __name__ == "__main__":
    app.run(debug=True)
