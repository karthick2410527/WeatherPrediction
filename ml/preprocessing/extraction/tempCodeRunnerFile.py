import cdsapi

# Initialize client
client = cdsapi.Client()

# Dataset name
dataset = "reanalysis-era5-single-levels"

# Years you want to download
years = ["2018", "2019", "2022", "2023", "2024", "2025"]

# Common request parameters
request_common = {
    "product_type": ["reanalysis"],
    "variable": [
        "10m_u_component_of_wind",
        "10m_v_component_of_wind",
        "2m_dewpoint_temperature",
        "2m_temperature",
        "surface_pressure",
        "total_precipitation",
        "total_cloud_cover",
        "soil_type"
    ],
    "month": [
        "01", "02", "03",
        "04", "05", "06",
        "07", "08", "09",
        "10", "11", "12"
    ],
    "day": [
        "01", "02", "03",
        "04", "05", "06",
        "07", "08", "09",
        "10", "11", "12",
        "13", "14", "15",
        "16", "17", "18",
        "19", "20", "21",
        "22", "23", "24",
        "25", "26", "27",
        "28", "29", "30",
        "31"
    ],
    "time": [
        "00:00", "06:00", "12:00",
        "18:00"
    ],
    "data_format": "netcdf",
    "download_format": "zip",
    "area": [12.27, 78, 11, 79.89]  # [North, West, South, East]
}

# Loop over years and download
for year in years:
    request = request_common.copy()
    request["year"] = [year]  # Set current year
    filename = f"ERA5_{year}.zip"
    print(f"Downloading data for {year} into {filename}...")
    client.retrieve(dataset, request).download(filename)
    print(f"Download for {year} completed!")
