import os
import os.path

# Get the path to the Downloads directory
downloads_path = os.path.expanduser(r"C:\Users\ASUS\OneDrive - SSN-Institute\weather-prediction\Dataset")

# Define the range of years
start_year = 2000
end_year = 2025

# Create folders for each year inside Downloads
for year in range(start_year, end_year + 1):
    folder_path = os.path.join(downloads_path, str(year))
    os.makedirs(folder_path, exist_ok=True)
    print(f"Created folder: {folder_path}")