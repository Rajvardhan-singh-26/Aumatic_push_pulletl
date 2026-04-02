import time
import pandas as pd
from io import StringIO
from datetime import datetime
import mysql.connector


def get_connection(config):
    return mysql.connector.connect(
        host=config['mysql']['host'],
        user=config['mysql']['user'],
        password=config['mysql']['password'],
        database=config['mysql']['database']
    )


def monitor_cdc(config, s3, bucket, s3_path, interval=5):

    print("🚀 CDC Monitor Started (Press CTRL+C to stop)")

    last_id = 0  # Track last processed CDC record

    while True:
        try:
            conn = get_connection(config)
            cursor = conn.cursor(dictionary=True)

            query = f"""
            SELECT * FROM cdc_log
            WHERE id > {last_id}
            ORDER BY id ASC
            """

            cursor.execute(query)
            rows = cursor.fetchall()

            if rows:
                df = pd.DataFrame(rows)

                # Update last_id
                last_id = df['id'].max()

                # Save to S3
                key = f"{s3_path}cdc_stream_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

                buffer = StringIO()
                df.to_csv(buffer, index=False)

                s3.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())

                print(f"📡 CDC pushed to S3 → {key}")

            cursor.close()
            conn.close()

            time.sleep(interval)

        except KeyboardInterrupt:
            print("🛑 CDC Monitor Stopped by User")
            break

        except Exception as e:
            print(f"❌ Error: {str(e)}")
            time.sleep(interval)