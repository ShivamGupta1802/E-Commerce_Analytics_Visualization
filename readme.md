# E-commerce Analytics Visualization

## Project Overview
The **E-commerce Analytics Visualization** project is a web-based dashboard built with **Flask**, **MySQL**, and **Chart.js** that provides insights into an e-commerce business. It allows you to analyze sales, orders, products, and payments through interactive visualizations and key metrics.  

This project demonstrates **full-stack development**, **data cleaning**, **database management**, and **data visualization** for e-commerce analytics.

---

## Features
- **Dashboard Metrics**: Displays total products, customers, orders, and payments.
- **Interactive Charts**:
  - **Orders per Product**: Bar chart showing how many orders each product received.
  - **Payments per Month**: Line chart tracking monthly payments for the current year.
  - **Orders by Category**: Pie chart showing the distribution of orders across product categories (with percentages).
- **Data Management**:
  - CSV file ingestion for `products`, `customers`, `orders`, `order_items`, and `payments`.
  - Automatic table creation in MySQL with optional drop-if-exists functionality.
- **Data Cleaning**: Ensures numeric and date columns are valid, removes duplicates and empty rows.



---

## Technologies Used
- **Backend**: Python, Flask  
- **Database**: MySQL  
- **Frontend**: HTML, CSS, Chart.js  
- **Libraries**: pandas, mysql-connector-python, python-dotenv  

---

## Setup Instructions

### 1. Clone the repository
```bash
git clone <repository_url>
cd ecom-analytics
```

### 2. Install dependencies
pip install -r requirements.txt

### 3. Configure Database
```bash
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=root
DB_PASS=your_password
DB_NAME=ecom_analytics
```
### 4. Load Data into MySQL
**Run the load_data.py script to create tables and populate data:**
```bash
python load_data.py
```

### 5. Run the Flask App
```bash
python app.py
```

**Open your browser at: http://127.0.0.1:5000/**
