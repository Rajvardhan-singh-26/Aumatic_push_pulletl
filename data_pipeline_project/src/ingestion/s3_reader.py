import boto3
import pandas as pd

def get_s3_client(config):
    return boto3.client(
        "s3",
        aws_access_key_id=config['aws']['access_key'],
        aws_secret_access_key=config['aws']['secret_key'],
        region_name=config['aws']['region']
    )

def get_files(s3, bucket, prefix):
    res = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    if "Contents" not in res:
        return []
    return [obj["Key"] for obj in res["Contents"] if obj["Key"].endswith(".csv")]

def read_file(s3, bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    return pd.read_csv(obj["Body"])