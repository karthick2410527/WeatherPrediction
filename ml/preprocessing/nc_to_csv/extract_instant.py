import xarray as xr
import pandas as pd
import os

base_dir = "Dataset"
all_dataframes = []

for year_folder in sorted(os.listdir(base_dir)):
    file_path = os.path.join(base_dir,year_folder,"data_stream-oper_stepType-instant.nc")

    print(f"Processing : {file_path}")

    ds = xr.open_dataset(file_path)

    df = ds.to_dataframe().reset_index()

    for col in ['number','expver']:
        if col in df.columns:
            df = df.drop(columns=[col])
    
    all_dataframes.append(df)


final_df = pd.concat(all_dataframes,ignore_index = True)
final_df.to_csv("combined_instant.csv",index=False)

print("Complete")