import pandas as pd
import numpy as np

df = pd.read_csv("combined_accum.csv")
print(df.head())

print(df.isnull().sum())
