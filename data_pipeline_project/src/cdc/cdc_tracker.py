from io import StringIO
from datetime import datetime


def save_cdc(old, new, s3, bucket, path):

    # Reset index to avoid mismatch
    old = old.reset_index(drop=True)
    new = new.reset_index(drop=True)

    try:
        # Try normal merge
        merged = new.merge(old, how='outer', indicator=True)

    except Exception:
        # Fallback if no common columns
        merged = new.copy()
        merged['_merge'] = 'unknown'

    # Filter changed rows
    cdc = merged[merged['_merge'] != 'both']

    if cdc.empty:
        return

    # Add metadata
    cdc['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Save to S3
    key = f"{path}{datetime.now().strftime('%Y%m%d_%H%M%S')}_cdc.csv"

    buffer = StringIO()
    cdc.to_csv(buffer, index=False)

    s3.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())