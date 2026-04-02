import mysql.connector


def create_database(config):
    conn = mysql.connector.connect(
        host=config['mysql']['host'],
        user=config['mysql']['user'],
        password=config['mysql']['password']
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config['mysql']['database']}")
    conn.commit()
    conn.close()


def get_connection(config):
    return mysql.connector.connect(
        host=config['mysql']['host'],
        user=config['mysql']['user'],
        password=config['mysql']['password'],
        database=config['mysql']['database']
    )


def create_table(conn, df, table_name):
    cursor = conn.cursor()

    # Drop old table (avoid column mismatch)
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")

    columns = ", ".join([f"{col} TEXT" for col in df.columns])

    query = f"""
    CREATE TABLE {table_name} (
        id INT AUTO_INCREMENT PRIMARY KEY,
        {columns}
    )
    """

    cursor.execute(query)
    conn.commit()


def insert_data(conn, df, table_name):
    cursor = conn.cursor()

    cols = ", ".join(df.columns)
    placeholders = ", ".join(["%s"] * len(df.columns))

    query = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"

    for row in df.itertuples(index=False):
        cursor.execute(query, tuple(row))

    conn.commit()


def load_to_mysql(df, config, table_name):

    create_database(config)

    conn = get_connection(config)

    create_table(conn, df, table_name)

    insert_data(conn, df, table_name)

    conn.close()