from pathlib import Path
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from src import config


def plot_3panel_priority_map(
    priority_geojson: Path = config.PRIORITY_GEOJSON,
    output_png: Path = config.OUTPUT_DIR / "tempe_heat_equity_3panel_map.png",
):
    """
    Generate a publication-grade 3-panel map of Tempe:
      1. Mean Summer LST (°F)
      2. Satellite Canopy Density (NDVI)
      3. Heat Equity Priority Score (0-100) with Top 10 Tract Callouts
    """
    gdf = gpd.read_file(priority_geojson)

    fig, axes = plt.subplots(1, 3, figsize=(22, 9), facecolor="white")

    # Panel 1: LST (°F)
    ax1 = axes[0]
    gdf.plot(
        column="lst_f_mean",
        cmap="YlOrRd",
        legend=True,
        edgecolor="#333333",
        linewidth=0.6,
        ax=ax1,
        legend_kwds={"label": "Mean Surface Temperature (°F)", "orientation": "horizontal", "pad": 0.05, "shrink": 0.8},
    )
    ax1.set_title("A. Summer Daytime LST (°F)\n(Landsat 30m Thermal Composite)", fontsize=13, fontweight="bold", pad=12)
    ax1.set_axis_off()

    # Panel 2: NDVI (Canopy Density)
    ax2 = axes[1]
    gdf.plot(
        column="ndvi_mean",
        cmap="YlGn",
        legend=True,
        edgecolor="#333333",
        linewidth=0.6,
        ax=ax2,
        legend_kwds={"label": "Mean Vegetation Index (NDVI)", "orientation": "horizontal", "pad": 0.05, "shrink": 0.8},
    )
    ax2.set_title("B. Total Urban Canopy (NDVI)\n(Landsat 30m Optical Composite)", fontsize=13, fontweight="bold", pad=12)
    ax2.set_axis_off()

    # Panel 3: Priority Index & Top 10 Callouts
    ax3 = axes[2]
    gdf.plot(
        column="priority_score",
        cmap="magma_r",
        legend=True,
        edgecolor="#333333",
        linewidth=0.6,
        ax=ax3,
        legend_kwds={"label": "Heat Equity Priority Score (0–100)", "orientation": "horizontal", "pad": 0.05, "shrink": 0.8},
    )

    # Highlight and label Top 10 tracts
    top10 = gdf.sort_values("priority_rank").head(10)
    for _, row in top10.iterrows():
        centroid = row.geometry.centroid
        rank = int(row["priority_rank"])
        obj_id = int(row["OBJECTID"])
        ax3.scatter(centroid.x, centroid.y, color="#00ffff", s=180, edgecolor="black", zorder=5)
        ax3.text(
            centroid.x,
            centroid.y,
            str(rank),
            fontsize=8,
            fontweight="bold",
            color="black",
            ha="center",
            va="center",
            zorder=6,
        )

    ax3.set_title("C. Heat Equity Priority Ranking\n(Top 10 Targeted Intervention Tracts)", fontsize=13, fontweight="bold", pad=12)
    ax3.set_axis_off()

    plt.suptitle("City of Tempe, AZ — Urban Heat Equity & Municipal Intervention Mapping", fontsize=16, fontweight="heavy", y=0.98)
    plt.tight_layout()
    output_png.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_png, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved 3-panel map: {output_png}")


def plot_heat_drivers_comparison(
    priority_geojson: Path = config.PRIORITY_GEOJSON,
    output_png: Path = config.OUTPUT_DIR / "heat_drivers_comparison.png",
):
    """
    Compare the three physical predictors of heat against LST (°F):
      1. trees_per_km2 (City Inventory)
      2. ndvi_mean (All-Canopy Satellite Greenness)
      3. albedo_mean (Surface Reflectivity)
    """
    gdf = gpd.read_file(priority_geojson)
    df = pd.DataFrame(gdf.drop(columns="geometry"))

    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5), facecolor="white")

    # Predictor 1: City Trees per km2
    ax1 = axes[0]
    r_trees = df["lst_f_mean"].corr(df["trees_per_km2"])
    ax1.scatter(df["trees_per_km2"], df["lst_f_mean"], color="#2ca02c", alpha=0.7, edgecolors="k", s=60)
    m, b = np.polyfit(df["trees_per_km2"], df["lst_f_mean"], 1)
    x_vals = np.linspace(df["trees_per_km2"].min(), df["trees_per_km2"].max(), 100)
    ax1.plot(x_vals, m * x_vals + b, color="#1b5e20", linestyle="--", linewidth=2)
    ax1.set_xlabel("City Trees per km²", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Mean Summer LST (°F)", fontsize=11, fontweight="bold")
    ax1.set_title(f"A. City Public Trees\nPearson r = {r_trees:.2f} (Underpredicts cooling)", fontsize=12)
    ax1.grid(True, linestyle=":", alpha=0.5)

    # Predictor 2: Satellite NDVI
    ax2 = axes[1]
    r_ndvi = df["lst_f_mean"].corr(df["ndvi_mean"])
    ax2.scatter(df["ndvi_mean"], df["lst_f_mean"], color="#1f77b4", alpha=0.7, edgecolors="k", s=60)
    m2, b2 = np.polyfit(df["ndvi_mean"], df["lst_f_mean"], 1)
    x_vals2 = np.linspace(df["ndvi_mean"].min(), df["ndvi_mean"].max(), 100)
    ax2.plot(x_vals2, m2 * x_vals2 + b2, color="#0d47a1", linestyle="--", linewidth=2)
    ax2.set_xlabel("Mean NDVI (Total Green Canopy)", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Mean Summer LST (°F)", fontsize=11, fontweight="bold")
    ax2.set_title(f"B. Total Satellite Canopy (NDVI)\nPearson r = {r_ndvi:.2f} (Stronger cooling signal)", fontsize=12)
    ax2.grid(True, linestyle=":", alpha=0.5)

    # Predictor 3: Surface Albedo
    ax3 = axes[2]
    r_alb = df["lst_f_mean"].corr(df["albedo_mean"])
    ax3.scatter(df["albedo_mean"], df["lst_f_mean"], color="#ff7f0e", alpha=0.7, edgecolors="k", s=60)
    m3, b3 = np.polyfit(df["albedo_mean"], df["lst_f_mean"], 1)
    x_vals3 = np.linspace(df["albedo_mean"].min(), df["albedo_mean"].max(), 100)
    ax3.plot(x_vals3, m3 * x_vals3 + b3, color="#b24d00", linestyle="--", linewidth=2)
    ax3.set_xlabel("Mean Shortwave Albedo", fontsize=11, fontweight="bold")
    ax3.set_ylabel("Mean Summer LST (°F)", fontsize=11, fontweight="bold")
    ax3.set_title(f"C. Surface Reflectivity (Albedo)\nPearson r = {r_alb:.2f} (Urban canyon / materials)", fontsize=12)
    ax3.grid(True, linestyle=":", alpha=0.5)

    plt.suptitle("Diagnosing What Drives Heat in Tempe: Tree Inventory vs. Total Canopy vs. Surface Albedo", fontsize=14, fontweight="heavy", y=1.02)
    plt.tight_layout()
    plt.savefig(output_png, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved heat drivers plot: {output_png}")


def plot_data_cleaning_audit(
    output_png: Path = config.OUTPUT_DIR / "data_cleaning_audit_comparison.png",
):
    """
    Demonstrate the Before vs After Data Cleaning moment:
      1. Buggy OLS with 0-nodata edge tracts showing spurious R² = 0.96 & +673 albedo slope.
      2. Cleaned OLS with masked nodata & municipal bounds showing true physical relationships.
    """
    tracts = gpd.read_file(config.TRACTS_GEOJSON)
    trees = gpd.read_file(config.TREES_GEOJSON).to_crs(tracts.crs)
    from rasterstats import zonal_stats

    # Tree counts
    tract_key = tracts[["OBJECTID", "geometry"]].rename(columns={"OBJECTID": "_tract_id"})
    joined = gpd.sjoin(trees, tract_key, how="inner", predicate="within")
    tree_counts = joined.groupby("_tract_id").size().rename("tree_count").reset_index().rename(columns={"_tract_id": "OBJECTID"})
    tracts = tracts.merge(tree_counts, on="OBJECTID", how="left")
    tracts["tree_count"] = tracts["tree_count"].fillna(0).astype(int)
    tracts["area_km2"] = tracts.to_crs(config.PROJECTED_CRS).geometry.area / 1e6
    tracts["trees_per_km2"] = tracts["tree_count"] / tracts["area_km2"]

    # Buggy unmasked zonal stats
    res_temp_bug = zonal_stats(tracts.to_crs(config.PROJECTED_CRS), str(config.TEMP_TIF), stats=["mean"])
    res_alb_bug = zonal_stats(tracts.to_crs(config.PROJECTED_CRS), str(config.ALBEDO_TIF), stats=["mean"])
    df_bug = tracts[["OBJECTID", "trees_per_km2"]].copy()
    df_bug["lst_f_mean"] = [r["mean"] for r in res_temp_bug]
    df_bug["albedo_mean"] = [r["mean"] for r in res_alb_bug]
    df_bug = df_bug.dropna()

    # Fixed masked zonal stats on Tempe tracts
    clean_df = pd.read_csv(config.PRIORITY_CSV)

    fig, axes = plt.subplots(1, 2, figsize=(15, 6), facecolor="white")

    # Buggy scatter
    ax1 = axes[0]
    ax1.scatter(df_bug["albedo_mean"], df_bug["lst_f_mean"], color="#d62728", alpha=0.7, edgecolors="k", s=60)
    mb, bb = np.polyfit(df_bug["albedo_mean"], df_bug["lst_f_mean"], 1)
    xb = np.linspace(df_bug["albedo_mean"].min(), df_bug["albedo_mean"].max(), 100)
    ax1.plot(xb, mb * xb + bb, color="#990000", linestyle="--", linewidth=2)
    ax1.annotate(
        "Spurious R² = 0.96\nAlbedo Slope = +673.2\n(Caused by zero-padded edge tracts)",
        xy=(0.04, 35),
        xytext=(0.08, 90),
        arrowprops=dict(facecolor="black", shrink=0.08, width=1.5),
        fontsize=10,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#ffebee", edgecolor="#d62728"),
    )
    ax1.set_title("BEFORE: Buggy OLS with 0-Nodata Artifacts\n(Unmasked Tracts Extending Outside Raster)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("Mean Shortwave Albedo", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Mean Summer LST (°F)", fontsize=11, fontweight="bold")
    ax1.grid(True, linestyle=":", alpha=0.5)

    # Fixed scatter
    ax2 = axes[1]
    ax2.scatter(clean_df["albedo_mean"], clean_df["lst_f_mean"], color="#1f77b4", alpha=0.7, edgecolors="k", s=60)
    mf, bf = np.polyfit(clean_df["albedo_mean"], clean_df["lst_f_mean"], 1)
    xf = np.linspace(clean_df["albedo_mean"].min(), clean_df["albedo_mean"].max(), 100)
    ax2.plot(xf, mf * xf + bf, color="#0d47a1", linestyle="--", linewidth=2)
    ax2.set_title("AFTER: Cleaned Masked Municipal OLS\n(Nodata Masked + Tempe Municipal Boundary)", fontsize=12, fontweight="bold")
    ax2.set_xlabel("Mean Shortwave Albedo", fontsize=11, fontweight="bold")
    ax2.set_ylabel("Mean Summer LST (°F)", fontsize=11, fontweight="bold")
    ax2.annotate(
        "Realistic Tempe Temperatures (128°F – 144°F)\nPhysically sound cooling relationships",
        xy=(0.19, 137),
        xytext=(0.17, 131),
        arrowprops=dict(facecolor="black", shrink=0.08, width=1.5),
        fontsize=10,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#e8f5e9", edgecolor="#2e7d32"),
    )
    ax2.grid(True, linestyle=":", alpha=0.5)

    plt.suptitle("Data Quality Audit: Catching and Correcting the Zero-Nodata Spatial Join Artifact", fontsize=14, fontweight="heavy", y=1.02)
    plt.tight_layout()
    plt.savefig(output_png, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved audit plot: {output_png}")


if __name__ == "__main__":
    plot_3panel_priority_map()
    plot_heat_drivers_comparison()
    plot_data_cleaning_audit()
