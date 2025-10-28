import xarray as xr
import pandas as pd
import numpy as np
import os

def extract_aod(nc_file, csv_file, output_file=None):
    """
    Extracts AOD values from a NetCDF file for the given lat/lon points in a CSV file.

    Parameters:
        nc_file (str): Path to NetCDF (.nc) file containing AOD data.
        csv_file (str): Path to CSV file with columns ['latitude', 'longitude'].
        output_file (str, optional): Path to save extracted data.
    """

    print(f"Opening NetCDF file: {nc_file}")
    ds = xr.open_dataset(nc_file, mask_and_scale=True)

    # Step 1: Detect AOD variable
    possible_vars = [v for v in ds.data_vars if 'aod' in v.lower() or 'optical' in v.lower()]
    if not possible_vars:
        raise ValueError("❌ No AOD-like variable found in dataset.")
    aod_var = possible_vars[0]
    print(f"✅ Using AOD variable: {aod_var}")

    # Step 2: Detect coordinate names
    lat_name = next((c for c in ds.coords if 'lat' in c.lower()), None)
    lon_name = next((c for c in ds.coords if 'lon' in c.lower()), None)
    if lat_name is None or lon_name is None:
        raise ValueError("❌ Latitude/Longitude coordinates not found in dataset.")
    print(f"✅ Latitude coordinate: {lat_name}, Longitude coordinate: {lon_name}")

    aod_da = ds[aod_var]

    # Step 3: Handle time dimension (if present)
    if 'time' in aod_da.dims:
        print("📆 Averaging over time dimension...")
        aod_da = aod_da.mean(dim='time', skipna=True)

    # Step 4: Load CSV file with latitude/longitude
    loc_df = pd.read_csv(csv_file)
    loc_df.columns = [c.strip().lower() for c in loc_df.columns]

    if 'latitude' not in loc_df.columns or 'longitude' not in loc_df.columns:
        raise ValueError("❌ CSV must contain 'latitude' and 'longitude' columns.")

    # Step 5: Extract AOD values at each location
    print("🛰️ Extracting AOD values for each location...")
    results = []
    for _, row in loc_df.iterrows():
        lat, lon = row['latitude'], row['longitude']

        # Find nearest grid point
        sel = aod_da.sel({lat_name: lat, lon_name: lon}, method='nearest')

        val = float(sel.values.item()) if np.isfinite(sel.values) else np.nan
        results.append({'latitude': lat, 'longitude': lon, 'AOD': val})

    output_df = pd.DataFrame(results)

    # Step 6: Save results to CSV
    if output_file is None:
        base = os.path.splitext(os.path.basename(nc_file))[0]
        output_file = f"Extracted_AOD_{base}.csv"

    output_df.to_csv(output_file, index=False)
    print(f"✅ AOD extraction complete! Saved to: {output_file}")

    return output_file


# ===============================
# Example usage
# ===============================
if __name__ == "__main__":
    # Change these paths before running
    nc_path = "E06OCML3AD_20230831_01km_LAC_v1.0.0.nc"
    csv_path = "AOD_values_for_PM25_locations.csv"
    
    extract_aod(nc_path, csv_path)
