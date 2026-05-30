"""
Script to generate multi‑dimensional data visualizations for the
CMP_SC‑8630 data visualization assignment.  The script loads three
real‑world datasets related to climate and hydrology and produces
visualizations that explore patterns across multiple variables and
dimensions.  The resulting figures are saved to the ``output``
directory.  The datasets used here include:

* ``weather_data.csv`` – daily weather observations for multiple
  cities in New Zealand (2016–2017) containing temperature,
  humidity, wind, pressure and precipitation variables.  Source:
  mosaicData package within the Rdatasets collection.
* ``global_temp.csv`` – NASA Goddard Institute for Space Studies
  (GISTEMP) global land–ocean temperature anomalies from 1880 to
  2025.  Monthly anomalies relative to the 1951–1980 baseline are
  provided.  Source: NASA GISS via data.giss.nasa.gov.
* ``minnesota_weather.csv`` – monthly weather summary for six
  Minnesota agricultural sites (1927–1936) including cooling and
  heating degree days, precipitation and temperature extremes.
  Source: agridat package within Rdatasets.

The visualizations include heatmaps, scatter plots and line charts
to illustrate how variables such as temperature, humidity and
precipitation vary over time and across different locations.
"""

import os
from typing import List

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

# Apply a different global theme for the second version
sns.set_theme(style="whitegrid", context="notebook")


def ensure_output_dir(path: str) -> None:
    """Ensure that the output directory exists."""
    os.makedirs(path, exist_ok=True)


def plot_weather_heatmap(df: pd.DataFrame, outdir: str) -> str:
    """Create a heatmap of average temperature by city and month.

    Parameters
    ----------
    df : pandas.DataFrame
        Weather data with columns ``city``, ``month`` and ``avg_temp``.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    # Group and pivot
    grouped_df = df.groupby(['city', 'month'], as_index=False)['avg_temp'].mean()
    heatmap_data = grouped_df.pivot(index='city', columns='month', values='avg_temp')
    heatmap_data = heatmap_data.sort_index(axis=1)

    fig, ax = plt.subplots(figsize=(10, 4))
    sns.heatmap(heatmap_data, cmap='coolwarm', annot=True, fmt='.1f',
                linewidths=0.5, linecolor='lightgray',
                cbar_kws={'label': 'Average temperature'}, ax=ax)
    
    ax.set_title("Average monthly temperature by city")
    ax.set_xlabel("Month")
    ax.set_ylabel("City")

    outpath = os.path.join(outdir, "weather_heatmap.png")
    fig.tight_layout()
    fig.savefig(outpath, dpi=300)
    plt.close(fig)
    return outpath


def plot_weather_scatter(df: pd.DataFrame, outdir: str) -> str:
    """Create a scatter plot exploring relationships between humidity,
    temperature and precipitation.

    Each point represents a daily observation.  The x‑axis shows
    average humidity, the y‑axis shows average temperature in Fahrenheit,
    the marker size encodes precipitation and colour encodes the city.
    Separate legends are provided for city and precipitation to avoid
    overlap.

    Parameters
    ----------
    df : pandas.DataFrame
        Weather data with columns ``avg_humidity``, ``avg_temp``,
        ``precip`` and ``city``.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    import matplotlib.lines as mlines
    
    # Clean precipitation column
    df['precip'] = pd.to_numeric(df['precip'], errors='coerce').fillna(0.0)
    
    fig, ax = plt.subplots(figsize=(9, 6))
    marker_sizes = (20, 300)

    unique_cities = sorted(df['city'].unique())
    city_colors = sns.color_palette("deep", n_colors=len(unique_cities))

    sns.scatterplot(
        data=df,
        x="avg_humidity",
        y="avg_temp",
        hue="city",
        hue_order=unique_cities,
        palette=city_colors,
        size="precip",
        sizes=marker_sizes,
        alpha=0.7,
        edgecolor='black',
        linewidth=0.2,
        legend=False,
        ax=ax
    )
    
    ax.set_xlabel("Average relative humidity (%)")
    ax.set_ylabel("Average temperature (°F)")

    # City legend
    c_handles = [mlines.Line2D([], [], color='w', marker='o', markerfacecolor=clr, markersize=8, label=c) 
                 for c, clr in zip(unique_cities, city_colors)]
    legend_city = ax.legend(handles=c_handles, loc="upper left", bbox_to_anchor=(1.02, 1.0), title="City")
    ax.add_artist(legend_city)

    # Precipitation legend
    p_min, p_max = df['precip'].min(), df['precip'].max()
    p_values = np.linspace(p_min, p_max, 4)
    p_sizes = np.interp(p_values, (p_min, p_max), marker_sizes)
    
    p_handles = [plt.scatter([], [], s=s, color='gray', alpha=0.6, label=f"{v:.1f}", edgecolor='black', linewidth=0.2) 
                 for v, s in zip(p_values, p_sizes)]
    ax.legend(handles=p_handles, loc="lower left", bbox_to_anchor=(1.02, 0.0), title="Precipitation", scatterpoints=1)

    ax.set_title("Daily weather: temperature vs humidity with precipitation (size)")

    outpath = os.path.join(outdir, "weather_scatter.png")
    fig.tight_layout()
    fig.savefig(outpath, dpi=300)
    plt.close(fig)
    return outpath


def plot_global_temp_heatmap(df: pd.DataFrame, outdir: str) -> str:
    """Create a heatmap of global temperature anomalies by year and month.

    Parameters
    ----------
    df : pandas.DataFrame
        Global temperature anomalies where rows correspond to years and
        columns to months (Jan–Dec).  The DataFrame should include
        numeric values for anomalies.  Missing values are allowed and
        will appear as blank cells.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    melted_data = pd.melt(df, id_vars=['Year'], value_vars=month_names, var_name='Month', value_name='Anomaly')
    
    mapping = {m: idx + 1 for idx, m in enumerate(month_names)}
    melted_data['MonthNum'] = melted_data['Month'].map(mapping)
    
    temp_matrix = melted_data.pivot(index='Year', columns='MonthNum', values='Anomaly').sort_index()

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(temp_matrix, cmap='coolwarm', vmin=-1.5, vmax=1.5, 
                cbar_kws={'label': 'Temperature anomaly (°C relative to 1951–1980)', 'shrink': 0.9},
                linewidths=0, linecolor='white', ax=ax)
    
    ax.set_xticks(np.arange(12) + 0.5)
    ax.set_xticklabels(month_names, rotation=45)
    
    ax.set_title("Global land–ocean temperature anomalies (1880–2025)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")

    outpath = os.path.join(outdir, "global_temp_heatmap.png")
    fig.tight_layout()
    fig.savefig(outpath, dpi=300)
    plt.close(fig)
    return outpath


def plot_minnesota_precip_line(df: pd.DataFrame, outdir: str) -> str:
    """Create a line chart of monthly precipitation by site over time.

    This figure shows how precipitation varies across the six Minnesota
    sites from 1927 to 1936.  Each line corresponds to a site and
    month; values are aggregated by year and month.

    Parameters
    ----------
    df : pandas.DataFrame
        Minnesota weather data with columns ``site``, ``year``, ``mo`` (month) and
        ``precip``.
    outdir : str
        Directory to write the output image.

    Returns
    -------
    str
        Path to the saved figure.
    """
    # Construct date elegantly using assign
    df['date'] = pd.to_datetime(df[['year', 'mo']].rename(columns={'mo': 'month'}).assign(day=1))

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.lineplot(data=df, x='date', y='precip', hue='site', linewidth=1.5, ax=ax)
    
    ax.set_xlabel("Year")
    ax.set_ylabel("Precipitation (inches)")
    ax.set_title("Monthly precipitation by Minnesota site (1927–1936)")
    ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", title="Site")

    outpath = os.path.join(outdir, "minnesota_precip_line.png")
    fig.tight_layout()
    fig.savefig(outpath, dpi=300)
    plt.close(fig)
    return outpath


def main() -> List[str]:
    """Run all visualizations and return a list of generated file paths."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    out_dir = os.path.join(base_dir, "output")
    ensure_output_dir(out_dir)
    figures: List[str] = []

    # Load and plot weather data
    weather_path = os.path.join(data_dir, "weather_data.csv")
    weather_df = pd.read_csv(weather_path)
    # Plot heatmap and scatter
    figures.append(plot_weather_heatmap(weather_df, out_dir))
    figures.append(plot_weather_scatter(weather_df, out_dir))

    # Load and plot global temperature anomalies
    global_path = os.path.join(data_dir, "global_temp.csv")
    global_df = pd.read_csv(global_path, skiprows=1)
    # Replace *** with NA and convert to numeric
    global_df = global_df.replace("***", pd.NA)
    for col in global_df.columns[1:]:
        global_df[col] = pd.to_numeric(global_df[col], errors="coerce")
    figures.append(plot_global_temp_heatmap(global_df, out_dir))

    # Load and plot Minnesota weather data
    minn_path = os.path.join(data_dir, "minnesota_weather.csv")
    minn_df = pd.read_csv(minn_path)
    figures.append(plot_minnesota_precip_line(minn_df, out_dir))
    return figures


if __name__ == "__main__":
    generated = main()
    print("Generated figures:")
    for path in generated:
        print(path)