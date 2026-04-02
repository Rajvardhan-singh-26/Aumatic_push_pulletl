from io import StringIO
from datetime import datetime

def save_cleaned(df, s3, bucket, path, file):
    name = file.split("/")[-1]
    date = datetime.now().strftime("%Y-%m-%d")

    key = f"{path}{date}/cleaned_{name}"

    buffer = StringIO()
    df.to_csv(buffer, index=False)

    s3.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())