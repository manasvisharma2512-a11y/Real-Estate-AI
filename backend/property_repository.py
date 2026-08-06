import pandas as pd


PROPERTIES_FILE_PATH = "data/properties.csv"


def get_all_properties():
    return pd.read_csv(PROPERTIES_FILE_PATH)

