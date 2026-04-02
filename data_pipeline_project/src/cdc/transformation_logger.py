from io import StringIO
from datetime import datetime


def log_changes(old, new, s3, bucket, path):

    try:
        # Align columns (IMPORTANT FIX)
        old, new = old.align(new, join='inner', axis=1)

        # Reset index
        old = old.reset_index(drop=True)
        new = new.reset_index(drop=True)

        # Compare
        diff = new.compare(old)

        if diff.empty:
            return

    except Exception:
        # Fallback if compare fails
        diff = new.copy()
        diff['note'] = 'full data logged (compare failed)'

    diff.reset_index(inplace=True)

    # Save to S3
    key = f"{path}trans_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    buffer = StringIO()
    diff.to_csv(buffer, index=False)

    s3.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue())