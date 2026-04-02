def clean_data(df):
    original = df.copy()

    df.dropna(inplace=True)
    df.drop_duplicates(inplace=True)

    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    return df, original