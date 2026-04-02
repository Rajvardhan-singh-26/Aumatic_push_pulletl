from src.utils.config_loader import load_config
from src.utils.logger import get_logger

from src.ingestion.s3_reader import get_s3_client, get_files, read_file
from src.processing.cleaning import clean_data
from src.processing.staging import save_cleaned
from src.processing.mysql_loader import load_to_mysql

from src.cdc.cdc_tracker import save_cdc
from src.cdc.transformation_logger import log_changes
from src.cdc.cdc_monitor import monitor_cdc


# Initialize
logger = get_logger()
config = load_config()


def run():

    logger.info("🚀 Pipeline Started")

    db_type = config['database']['type']

    # S3 setup
    s3 = get_s3_client(config)
    bucket = config['s3']['bucket']

    # Get raw files
    files = get_files(s3, bucket, config['s3']['raw_folder'])

    if not files:
        logger.warning("No files found in S3")
    else:
        for file in files:
            try:
                logger.info(f"📂 Processing: {file}")

                # STEP 1: Read
                df = read_file(s3, bucket, file)

                # STEP 2: Clean
                clean_df, original_df = clean_data(df)

                # Dynamic table name
                table_name = file.split("/")[-1].replace(".csv", "").lower()

                # STEP 3: Save cleaned to S3
                save_cleaned(
                    clean_df,
                    s3,
                    bucket,
                    config['s3']['cleaned_folder'],
                    file
                )

                # STEP 4: CDC (file-level)
                save_cdc(
                    original_df,
                    clean_df,
                    s3,
                    bucket,
                    config['s3']['cdc_folder']
                )

                # STEP 5: Transformation log
                log_changes(
                    original_df,
                    clean_df,
                    s3,
                    bucket,
                    config['s3']['logs_folder']
                )

                # STEP 6: Load
                if db_type == "mysql":
                    logger.info("💾 Loading to MySQL...")
                    load_to_mysql(clean_df, config, table_name)

                elif db_type == "local":
                    logger.info("💻 Saving locally...")
                    clean_df.to_csv(f"{table_name}.csv", index=False)

                elif db_type == "s3":
                    logger.info("☁️ Using S3 only")

                else:
                    logger.warning(f"⚠️ Unknown DB type: {db_type}")

                logger.info(f"✅ Completed: {file}")

            except Exception as e:
                logger.error(f"❌ Error processing {file}: {str(e)}")

    logger.info("🎯 Initial Pipeline Completed")

    # ============================
    # 🚀 START CONTINUOUS CDC MONITOR
    # ============================
    if db_type == "mysql":
        logger.info("📡 Starting LIVE CDC Monitor (Press CTRL+C to stop)")

        monitor_cdc(
            config=config,
            s3=s3,
            bucket=bucket,
            s3_path=config['s3']['logs_folder'],
            interval=5  # check every 5 seconds
        )


# Run pipeline
if __name__ == "__main__":
    run()