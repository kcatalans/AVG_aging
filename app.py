import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Gel Aging Rheology",
    layout="wide"
)

st.title("Evolution of G′ and G″ with Gel Aging")

st.write(
    "Enter the mean G′ and G″ values and their "
    "standard deviations for each aging time."
)

# --------------------------------------------------
# SAMPLE INFORMATION
# --------------------------------------------------

sample = st.text_input(
    "Sample / formulation",
    "Gel sample"
)

unit = st.radio(
    "Aging time unit",
    ["Days", "Hours"],
    horizontal=True
)

# --------------------------------------------------
# DATA INPUT
# --------------------------------------------------

st.subheader("Measurement Data")

st.write(
    "Each row represents one aging time. "
    "Add or remove rows to change the number "
    "of measurement points."
)

if "aging_data" not in st.session_state:

    st.session_state.aging_data = pd.DataFrame({
        "Time": [1.0, 3.0, 7.0],
        "G′ mean": [np.nan, np.nan, np.nan],
        "G′ SD": [np.nan, np.nan, np.nan],
        "G″ mean": [np.nan, np.nan, np.nan],
        "G″ SD": [np.nan, np.nan, np.nan]
    })

data = st.data_editor(
    st.session_state.aging_data,
    num_rows="dynamic",
    hide_index=True,
    use_container_width=True,
    key="aging_editor",
    column_config={
        "Time": st.column_config.NumberColumn(
            f"Aging time ({unit.lower()})",
            min_value=0.0,
            step=0.5
        )
    }
)

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

columns = [
    "Time",
    "G′ mean",
    "G′ SD",
    "G″ mean",
    "G″ SD"
]

for column in columns:

    data[column] = pd.to_numeric(
        data[column],
        errors="coerce"
    )

data = data.dropna(subset=["Time"])

data = data.sort_values("Time")

if data.empty:

    st.warning(
        "Please enter at least one measurement time."
    )

    st.stop()

if (
    (data["Time"] < 0).any()
    or (data[["G′ SD", "G″ SD"]] < 0).any().any()
):

    st.error(
        "Aging time and standard deviations "
        "cannot be negative."
    )

    st.stop()

# --------------------------------------------------
# PLOT
# --------------------------------------------------

st.subheader("Gel Aging Evolution")

fig, ax = plt.subplots(figsize=(10, 6))

series = [
    ("G′ mean", "G′ SD", "blue", "o", "G′"),
    ("G″ mean", "G″ SD", "red", "s", "G″")
]

plotted = False

for mean_col, sd_col, color, marker, label in series:

    subset = data.dropna(subset=[mean_col])

    if subset.empty:
        continue

    errors = subset[sd_col].fillna(0)

    ax.errorbar(
        subset["Time"],
        subset[mean_col],
        yerr=errors,
        fmt=marker + "-",
        color=color,
        linewidth=2.5,
        markersize=8,
        capsize=5,
        capthick=1.5,
        label=label
    )

    plotted = True

# --------------------------------------------------
# GRAPH FORMATTING
# --------------------------------------------------

ax.set_title(
    f"Evolution of G′ and G″ with Gel Aging\n{sample}",
    fontsize=16
)

ax.set_xlabel(
    f"Time after preparation ({unit.lower()})",
    fontsize=13
)

ax.set_ylabel(
    "Mean modulus (Pa)",
    fontsize=13
)

ax.grid(
    True,
    alpha=0.3
)

ax.set_xlim(left=0)
ax.set_ylim(bottom=0)

if plotted:
    ax.legend(fontsize=12)

fig.tight_layout()

st.pyplot(fig)

if not plotted:

    st.info(
        "Enter G′ and G″ values to generate the plot."
    )

# --------------------------------------------------
# DOWNLOAD PLOT
# --------------------------------------------------

buffer = BytesIO()

fig.savefig(
    buffer,
    format="png",
    dpi=300,
    bbox_inches="tight"
)

st.download_button(
    label="Download Plot (PNG)",
    data=buffer.getvalue(),
    file_name="gel_aging.png",
    mime="image/png"
)

# --------------------------------------------------
# DOWNLOAD DATA
# --------------------------------------------------

csv_data = data.to_csv(index=False)

st.download_button(
    label="Download Data (CSV)",
    data=csv_data,
    file_name="gel_aging.csv",
    mime="text/csv"
)

plt.close(fig)
