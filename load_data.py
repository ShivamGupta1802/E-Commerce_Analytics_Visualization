import pandas as pd
import mysql.connector
import config

# -------------------- Database Setup --------------------
def create_database():
    """Create the database if it does not exist."""
    conn = mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASS
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
    conn.commit()
    cursor.close()
    conn.close()
    print(f"✅ Database `{config.DB_NAME}` is ready!")

def get_connection():
    """Return a connection to the MySQL database."""
    return mysql.connector.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        password=config.DB_PASS,
        database=config.DB_NAME
    )

# -------------------- Data Cleaning --------------------
def clean_dataframe(df: pd.DataFrame, table: str) -> pd.DataFrame:
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.drop_duplicates()
    df = df.dropna(how="all")

    if table == "products":
        df["price"] = pd.to_numeric(df["price"], errors="coerce")
        df = df.dropna(subset=["price"])

    if table == "customers":
        if "email" in df.columns:
            df["email"] = df["email"].str.strip().str.lower()
        if "city" in df.columns:
            df["city"] = df["city"].fillna("Unknown")

    if table == "orders":
        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
        df = df.dropna(subset=["order_date"])

    if table == "order_items":
        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
        if "unit_price" in df.columns:
            df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
        df = df[df["quantity"] > 0]

    if table == "payments":
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
        df["payment_date"] = pd.to_datetime(df["payment_date"], errors="coerce")
        df = df.dropna(subset=["amount", "payment_date"])

    return df

# -------------------- Table Creation --------------------
def create_table_from_csv(table: str, df: pd.DataFrame, drop_if_exists=True):
    """Create a MySQL table dynamically from a dataframe."""
    conn = get_connection()
    cursor = conn.cursor()

    if drop_if_exists:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")
        print(f"⚠️ Table `{table}` dropped if existed.")

    columns = []
    for col, dtype in zip(df.columns, df.dtypes):
        if pd.api.types.is_integer_dtype(dtype):
            columns.append(f"{col} INT")
        elif pd.api.types.is_float_dtype(dtype):
            columns.append(f"{col} FLOAT")
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            columns.append(f"{col} DATETIME")
        else:
            columns.append(f"{col} VARCHAR(255)")

    columns_sql = ", ".join(columns)
    create_sql = f"CREATE TABLE {table} ({columns_sql})"

    cursor.execute(create_sql)
    conn.commit()
    cursor.close()
    conn.close()
    print(f"✅ Table `{table}` created based on CSV headers.")

# -------------------- Load CSV --------------------
def load_csv_to_mysql(table: str, csv_path: str):
    print(f"Loading {csv_path} into {table}...")

    try:
        df = pd.read_csv(csv_path)
    except Exception as e:
        print(f"❌ Failed to read {csv_path}: {e}")
        return

    df = clean_dataframe(df, table)

    if df.empty:
        print(f"⚠️ No valid data found in {csv_path}, skipping...")
        return

    # Create table dynamically
    create_table_from_csv(table, df)

    conn = get_connection()
    cursor = conn.cursor()
    cols = ",".join(df.columns)
    placeholders = ",".join(["%s"] * len(df.columns))
    sql = f"INSERT INTO {table} ({cols}) VALUES ({placeholders})"

    try:
        cursor.executemany(sql, [tuple(x) for x in df.to_numpy()])
        conn.commit()
        print(f"✅ Loaded {len(df)} rows into {table}")
    except mysql.connector.Error as e:
        print(f"❌ Error inserting into {table}: {e}")
    finally:
        cursor.close()
        conn.close()

# -------------------- Main --------------------
if __name__ == "__main__":
    create_database()

    # Tables and corresponding CSV files
    tables = ["order_items", "payments", "orders", "customers", "products"]
    csv_files = [
    "data/order_items.csv",
    "data/payments.csv",
    "data/orders.csv",
    "data/customers.csv",
    "data/products.csv"
    ]


    for table, csv_file in zip(tables, csv_files):
        load_csv_to_mysql(table, csv_file)
