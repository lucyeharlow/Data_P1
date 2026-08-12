"""
Download CLARA-A3 cloud fraction from Copernicus CDS.

Download October monthly mean cloud fraction for the years 2021-2025. Each month saved as a separate file.
"""

# Packages
import os
from datetime import datetime
import cdsapi


def log(msg):
    print("[%s] %s" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg),
          flush=True)


def is_valid_netcdf(fpath):
    if not os.path.exists(fpath) or os.path.getsize(fpath) == 0:
        return False
    try:
        with open(fpath, "rb") as f:
            header = f.read(8)
        return header[:3] == b"CDF" or header[:8] == b"\x89HDF\r\n\x1a\n"
    except Exception:
        return False


def main():
    dataset = "satellite-cloud-properties"

    out_dir = os.environ.get(
        "OUT_DIR",
        "/ec/res4/scratch/gbr3310/fixed_era5_flux_analysis/copernicus_eumetsat/clara_cf",
    )
    os.makedirs(out_dir, exist_ok=True)

    years  = [str(y) for y in range(1979, 2021)]

    # Change this to alter months being downloaded e.g. [10] for October or set to range(1,13) for all 12,
    target_months = [10]

    log("CLARA-A3 Cloud Fraction Download (interim climate record)")
    log("Dataset : %s" % dataset)
    log("Output  : %s" % out_dir)
    log("Years   : %s-%s (%d)" % (years[0], years[-1], len(years)))
    log("Months  : %s" % target_months)

    client = cdsapi.Client()
    failed = []

    for month in target_months:
        month_str = "%02d" % month
        out_file  = os.path.join(out_dir,
                                 "clara_a3_cloud_fraction_m%s.nc" % month_str)

        if is_valid_netcdf(out_file):
            size_mb = os.path.getsize(out_file) / 1e6
            log("SKIP month %s: valid file exists (%.1f MB)" % (month_str, size_mb))
            continue
        elif os.path.exists(out_file):
            log("WARN month %s: corrupt file, deleting" % month_str)
            os.remove(out_file)

       
        request = {
            "product_family": "clara_a3",
            "origin": "eumetsat",
            "variable": ["cloud_fraction"],
            "climate_data_record_type": "interim_climate_data_record",
            "time_aggregation": "monthly_mean",
            "year": [
                    "2021", "2022", "2023", "2024",
                    "2025", 
            ],
            "month": ["10"]
        }

        log("Downloading month %s ..." % month_str)
        t0 = datetime.now()
        try:
            client.retrieve(dataset, request).download(out_file)
        except Exception as exc:
            log("FAILED month %s: %s" % (month_str, exc))
            if os.path.exists(out_file):
                os.remove(out_file)
            failed.append(month_str)
            continue

        elapsed = (datetime.now() - t0).total_seconds() / 60.0

        if not is_valid_netcdf(out_file):
            log("ERROR month %s: not a valid NetCDF after download" % month_str)
            if os.path.exists(out_file):
                os.remove(out_file)
            failed.append(month_str)
            continue

        size_mb = os.path.getsize(out_file) / 1e6
        log("√ Done month %s: %.1f MB in %.1f min" % (month_str, size_mb, elapsed))

    log("Summary")
    if failed:
        log("X Failed months: %s" % failed)
        return 1
    else:
        log("All months downloaded successfully.")
        log("Files in: %s" % out_dir)
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
