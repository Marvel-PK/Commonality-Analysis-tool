import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(
    page_title="CSV Commonality Analysis Tool",
    layout="wide"
)

st.title("📊 Retest CSV Commonality Analysis Tool")

# -------------------------
# Upload
# -------------------------

uploaded_files = st.file_uploader(
    "Upload CSV File(s)--------(Download Retest SN from Insight)-------------------$ Phani Kumar | Contact for better improvement",
    type=["csv"],
    accept_multiple_files=True
)

if not uploaded_files:
    st.stop()

# -------------------------
# Load Files
# -------------------------

dfs = []

for file in uploaded_files:
    try:
        df = pd.read_csv(file)
        dfs.append(df)
    except Exception as e:
        st.error(f"Error reading {file.name}: {e}")

data = pd.concat(dfs, ignore_index=True)

# Replace NaN
text_cols = [
    "Test",
    "Sub-test",
    "Sub-sub-test",
    "Fail Message",
    "Fixture ID",
    "Station ID",
    "Test Software Version",
    "Station Type",
    "Test Head ID",
    "Product Code",
    "Start Time"
]

for col in text_cols:
    if col in data.columns:
        data[col] = data[col].fillna("").astype(str)

st.success(f"{len(data)} records loaded")

# -------------------------
# Sidebar Filters
# -------------------------

st.sidebar.header("Filters")

# Product Filter

product_list = ["All"] + sorted(
    data["Product Code"].astype(str).unique().tolist()
)

product = st.sidebar.selectbox(
    "Product Code",
    product_list
)

if product != "All":
    data = data[data["Product Code"] == product]

# Station Type

station_type_list = ["All"] + sorted(
    data["Station Type"].astype(str).unique().tolist()
)

station_type = st.sidebar.selectbox(
    "Station Type",
    station_type_list
)

if station_type != "All":
    data = data[data["Station Type"] == station_type]

# Station ID

station_list = ["All"] + sorted(
    data["Station ID"].astype(str).unique()
)

selected_station = st.sidebar.selectbox(
    "Station ID",
    station_list
)

if selected_station != "All":
    data = data[
        data["Station ID"].astype(str)
        == selected_station
    ]

# -------------------------
# Failure Level
# -------------------------

failure_level = st.sidebar.radio(
    "Failure Level",
    [
        "Test",
        "Test + Sub-test",
        "Test + Sub-test + Sub-sub-test"
    ]
)

if failure_level == "Test":
    data["Retest Symptoms"] = data["Test"]

elif failure_level == "Test + Sub-test":
    data["Retest Symptoms"] = (
        data["Test"]
        + " ^"
        + data["Sub-test"]
    )

else:
    data["Retest Symptoms"] = (
        data["Test"]
        + " ^"
        + data["Sub-test"]
        + " ^"
        + data["Sub-sub-test"]
    )

# -------------------------
# Commonality Based On
# -------------------------

st.sidebar.header("Commonality")

commonality_fields = st.sidebar.multiselect(
    "Commonality Based On",
    [
        "Station ID",
        "Fixture ID",
        "Test Head ID",
        "Test Software Version",
        "Station Type",
        "Start Time"
    ]
)

threshold = st.sidebar.number_input(
    "Minimum Count",
    min_value=1,
    value=2
)

# -------------------------
# Summary
# -------------------------

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Records", len(data))

with col2:
    st.metric(
        "Stations",
        data["Station ID"].nunique()
    )

with col3:
    st.metric(
        "Fixtures",
        data["Fixture ID"].nunique()
    )

with col4:
    st.metric(
        "Failure Types",
        data["Retest Symptoms"].nunique()
    )

# -------------------------
# Retest Pareto
# -------------------------

st.subheader("Retest Pareto")

pareto = (
    data.groupby("Retest Symptoms")
    .size()
    .reset_index(name="Count")
    .sort_values("Count", ascending=False)
)

st.dataframe(pareto, use_container_width=True)

fig = px.bar(
    pareto.head(20),
    x="Retest Symptoms",
    y="Count",
    text="Count",
    title="Top Retest Symptoms"
)
fig.update_layout(
    xaxis_title="Retest Symptoms",
    yaxis_title="Count",
    height=700
)

fig.update_xaxes(
    tickangle=-45
)
st.plotly_chart(
    fig,
    use_container_width=True
)


# -------------------------
# Station ID Commonality
# -------------------------

st.subheader("Station ID Commonality")

station_commonality = (
    data.groupby("Station ID")
    .size()
    .reset_index(name="Count")
    .sort_values(
        by="Count",
        ascending=False
    )
)

total_failures = station_commonality["Count"].sum()

station_commonality["Percentage"] = (
    station_commonality["Count"]
    / total_failures
    * 100
).round(2)

st.dataframe(
    station_commonality,
    use_container_width=True
)

fig_station = px.bar(
    station_commonality,
    x="Station ID",
    y="Count",
    text="Count",
    color="Percentage",
    title="Station ID Commonality"
)

st.plotly_chart(
    fig_station,
    use_container_width=True
)

# =====================================================
# Retest Symptom Trend by Date
# =====================================================

st.subheader("Retest Symptom Trend by Date")

trend_symptom = st.selectbox(
    "Select Retest Symptom",
    sorted(
        data["Retest Symptoms"].unique()
    ),
    key="symptom_trend"
)

trend_df = data[
    data["Retest Symptoms"] == trend_symptom
].copy()

trend_df["Date"] = pd.to_datetime(
    trend_df["Start Time"],
    errors="coerce"
).dt.date

daily_trend = (
    trend_df.groupby("Date")
    .size()
    .reset_index(name="Count")
)

fig_trend = px.line(
    daily_trend,
    x="Date",
    y="Count",
    markers=True,
    title=f"Trend - {trend_symptom}"
)

st.plotly_chart(
    fig_trend,
    use_container_width=True
)
# -------------------------
# Commonality Analysis
# -------------------------

st.subheader("Commonality Analysis")

if len(commonality_fields) > 0:

    group_cols = ["Retest Symptoms"] + commonality_fields

    common_df = (
        data.groupby(group_cols)
        .size()
        .reset_index(name="Count")
        .sort_values("Count", ascending=False)
    )

    common_df = common_df[
        common_df["Count"] >= threshold
    ]

    st.dataframe(
        common_df,
        use_container_width=True
    )

    # Alerts
    
else:
    st.info(
        "Select at least one Commonality field."
    )
# -------------------------
# Heatmap Analysis
# -------------------------

st.subheader("Heatmap - Failure vs Station vs Test Head")
# Get Cutoff Range from Start Time

data["Start Time"] = pd.to_datetime(
    data["Start Time"],
    errors="coerce"
)

start_cutoff = data["Start Time"].min()
end_cutoff = data["Start Time"].max()

cutoff_text = (
    f"Cut Off "
    f"{start_cutoff.strftime('%m/%d %I:%M%p')} ~ "
    f"{end_cutoff.strftime('%m/%d %I:%M%p')}"
)

failure_options = ["ALL"] + sorted(
    data["Retest Symptoms"].unique()
)

selected_failure = st.multiselect(
    f"Select Retest Symptom for Heatmap ({cutoff_text})",
    failure_options,
    default=["ALL"]
)
# -------------------------
# Build Dataset
# -------------------------

if "ALL" in selected_failure:

    filtered_data = data

else:

    filtered_data = data[
        data["Retest Symptoms"].isin(
            selected_failure
        )
    ]

hm = (
    filtered_data.groupby(
        ["Station ID", "Test Head ID"]
    )
    .size()
    .reset_index(name="Count")
)
# -------------------------
# Create Pivot
# -------------------------

pivot = hm.pivot_table(
    index="Station ID",
    columns="Test Head ID",
    values="Count",
    aggfunc="sum",
    fill_value=0
)

# -------------------------
# Create Complete TH List
# -------------------------

all_test_heads = []

for th in data["Test Head ID"].unique():

    try:
        all_test_heads.append(
            int(float(str(th)))
        )
    except:
        pass

if len(all_test_heads) > 1:

    max_th = max(all_test_heads)

    full_test_head_list = list(
        range(0, max_th + 1)
    )

    pivot.columns = [
        int(float(str(x)))
        for x in pivot.columns
    ]

    pivot = pivot.reindex(
        columns=full_test_head_list,
        fill_value=0
    )

# -------------------------
# Build Heatmap
# -------------------------

fig_heatmap = px.imshow(
    pivot,
    text_auto=True,
    color_continuous_scale="Reds",
    aspect="auto",
    labels={
        "x": "Test Head ID",
        "y": "Station ID",
        "color": "Retest Count"
    }
)

# -------------------------
# Show EVERY Test Head
# -------------------------

fig_heatmap.update_xaxes(
    side="bottom",
    tickmode="array",
    tickvals=list(range(len(pivot.columns))),
    ticktext=[str(x) for x in pivot.columns],
    tickangle=0,
    title="Test Head ID"
)

fig_heatmap.update_yaxes(
    title="Station ID"
)

# -------------------------
# Dynamic Size
# -------------------------

fig_heatmap.update_layout(
    height=max(
        600,
        len(pivot.index) * 40
    ),
    width=max(
        1200,
        len(pivot.columns) * 90
    ),
    margin=dict(
        l=20,
        r=20,
        t=50,
        b=50
    )
)

st.plotly_chart(
    fig_heatmap,
    use_container_width=True
)

# -------------------------
# View Heatmap Data
# -------------------------

with st.expander("View Heatmap Data"):
    st.dataframe(
        pivot,
        use_container_width=True
    )
# --------------------------------------
# Trend Symptom Filter
# --------------------------------------

trend_symptom_options = ["ALL"] + sorted(
    data["Retest Symptoms"].unique()
)

selected_trend_symptoms = st.multiselect(
    "Select Retest Symptom for Trend Chart",
    trend_symptom_options,
    default=["ALL"],
    key="trend_symptoms"
)

# =====================================================
# Shift Comparison Dashboard
# =====================================================

st.subheader("Shift Comparison Dashboard")

shift_data = data.copy()

shift_data["Start Time"] = pd.to_datetime(
    shift_data["Start Time"],
    errors="coerce"
)

def get_shift(dt):

    if pd.isna(dt):
        return "Unknown"

    hour = dt.hour

    if 7 <= hour < 15:
        return "A Shift"

    elif 15 <= hour < 23:
        return "B Shift"

    else:
        return "C Shift"

shift_data["Shift"] = (
    shift_data["Start Time"]
    .apply(get_shift)
)

# Shift Total

shift_summary = (
    shift_data.groupby("Shift")
    .size()
    .reset_index(name="Count")
)

fig_shift = px.bar(
    shift_summary,
    x="Shift",
    y="Count",
    text="Count",
    color="Shift",
    title="Shift Summary"
)

st.plotly_chart(
    fig_shift,
    use_container_width=True
)

# Shift vs Symptom

st.subheader("Shift vs Symptom")

shift_symptom = (
    shift_data.groupby(
        ["Retest Symptoms", "Shift"]
    )
    .size()
    .reset_index(name="Count")
)

pivot_shift = shift_symptom.pivot_table(
    index="Retest Symptoms",
    columns="Shift",
    values="Count",
    aggfunc="sum",
    fill_value=0
)

fig_shift_heatmap = px.imshow(
    pivot_shift,
    text_auto=True,
    color_continuous_scale="Blues",
    aspect="auto"
)

st.plotly_chart(
    fig_shift_heatmap,
    use_container_width=True
)

with st.expander("View Shift vs Symptom Data"):
    st.dataframe(
        pivot_shift,
        use_container_width=True
    )
# =====================================================
# Left / Right Hourly Retest SN Trend
# =====================================================

if station_type != "All":
    station_display = station_type
else:
    station_display = "All"

st.subheader(
    f"Left / Right Hourly Retest SN Trend | Station Name: {station_display}"
)
#if "ALL" in selected_trend_symptoms:

    #st.info(
        #f"Showing ALL Retest Symptoms "
        #f"({data['Retest Symptoms'].nunique()} types)"
    #)

#else:

    #st.info(
        #f"Trend Chart Based On "
        #f"{len(selected_trend_symptoms)} Selected Symptoms"
    #)

    #st.write(
        #", ".join(selected_trend_symptoms)
    #)

trend_data = data.copy()

# --------------------------------------
# Trend Symptom Filter
# --------------------------------------

if "ALL" not in selected_trend_symptoms:

    trend_data = trend_data[
        trend_data["Retest Symptoms"].isin(
            selected_trend_symptoms
        )
    ]

# --------------------------------------
# Ensure datetime
# --------------------------------------

trend_data["Start Time"] = pd.to_datetime(
    trend_data["Start Time"],
    errors="coerce"
)

# --------------------------------------
# Product Filter
# --------------------------------------

trend_data = trend_data[
    trend_data["Product Code"].isin(
        ["B868L", "B868R"]
    )
]

if len(trend_data) > 0:

    start_time = trend_data["Start Time"].min()
    end_time = trend_data["Start Time"].max()

    chart_title = (
        f"B868 Retest "
        f"({start_time.strftime('%m/%d %H:%M')} - "
        f"{end_time.strftime('%m/%d %H:%M')})"
    )

    # --------------------------------------
    # Hour Bucket
    # --------------------------------------

    trend_data["Hour"] = (
        trend_data["Start Time"]
        .dt.floor("h")
    )

    # --------------------------------------
    # Shift Logic
    # --------------------------------------

    def get_shift(dt):

        hour = dt.hour

        if 7 <= hour < 15:
            return "A Shift"

        elif 15 <= hour < 23:
            return "B Shift"

        else:
            return "C Shift"

    trend_data["Shift"] = (
        trend_data["Hour"]
        .apply(get_shift)
    )

    # --------------------------------------
    # Hourly SN Count
    # --------------------------------------

    hourly = (
        trend_data.groupby(
            ["Hour", "Product Code"]
        )["Serial Number"]
        .nunique()
        .reset_index(name="Count")
    )

    # --------------------------------------
    # Create ALL Hours
    # --------------------------------------

    all_hours = pd.date_range(
        start=trend_data["Hour"].min(),
        end=trend_data["Hour"].max(),
        freq="h"
    )

    full_index = pd.MultiIndex.from_product(
        [
            all_hours,
            ["B868L", "B868R"]
        ],
        names=["Hour", "Product Code"]
    )

    hourly = (
        hourly
        .set_index(
            ["Hour", "Product Code"]
        )
        .reindex(
            full_index,
            fill_value=0
        )
        .reset_index()
    )

    # --------------------------------------
    # X Axis Label
    # --------------------------------------

    hourly["Hour_Label"] = (
        hourly["Hour"]
        .dt.strftime("%m/%d %H:%M")
    )

    # --------------------------------------
    # Total Count
    # --------------------------------------

    total_hourly = (
        hourly.groupby("Hour_Label")["Count"]
        .sum()
        .reset_index(name="Total")
    )

    # --------------------------------------
    # Plotly Bar Chart
    # --------------------------------------

    fig_hourly = px.bar(
        hourly,
        x="Hour_Label",
        y="Count",
        color="Product Code",
        text="Count",
        barmode="stack",
        title=chart_title,
        color_discrete_map={
            "B868L": "#F6C840",
            "B868R": "#4D9AEC"
        }
    )

    # --------------------------------------
    # Total Count Above Bar
    # --------------------------------------

    for _, row in total_hourly.iterrows():

        fig_hourly.add_annotation(
            x=row["Hour_Label"],
            y=row["Total"],
            text=f"<b>{int(row['Total'])}</b>",
            showarrow=False,
            yshift=22,
            font=dict(
                color="blue",
                size=14
            )
        )

    # --------------------------------------
    # Shift Data
    # --------------------------------------

    shift_df = pd.DataFrame()

    shift_df["Hour"] = (
        hourly["Hour"]
        .drop_duplicates()
        .sort_values()
        .reset_index(drop=True)
    )

    shift_df["Hour_Label"] = (
        shift_df["Hour"]
        .dt.strftime("%m/%d %H:%M")
    )

    shift_df["Shift"] = (
        shift_df["Hour"]
        .apply(get_shift)
    )

    # --------------------------------------
    # Draw Shift Boxes
    # --------------------------------------

    start_idx = 0

    for i in range(
        1,
        len(shift_df) + 1
    ):

        shift_changed = (
            i == len(shift_df)
            or
            shift_df.iloc[i]["Shift"]
            != shift_df.iloc[start_idx]["Shift"]
        )

        if shift_changed:

            shift_name = (
                shift_df.iloc[start_idx]["Shift"]
            )

            x0 = (
                shift_df.iloc[start_idx]["Hour_Label"]
            )

            x1 = (
                shift_df.iloc[i - 1]["Hour_Label"]
            )

            # Create category positions
            hour_labels = shift_df["Hour_Label"].tolist()

            x0_pos = hour_labels.index(x0) - 0.4
            x1_pos = hour_labels.index(x1) + 0.4

            fig_hourly.add_shape(
                type="rect",
                xref="x",
                yref="paper",
                x0=x0_pos,
                x1=x1_pos,
                y0=0,
                y1=1,
                line=dict(
                    color="black",
                    width=1
                ),
                fillcolor="rgba(255,0,0,0.02)",
                layer="below"
            )

            center_pos = (
                shift_df.iloc[
                    (start_idx + i - 1) // 2
                ]["Hour_Label"]
            )

            # Calculate total only within this specific shift box

            shift_start_hour = (
                shift_df.iloc[start_idx]["Hour"]
            )

            shift_end_hour = (
                shift_df.iloc[i - 1]["Hour"]
            )

            shift_total = (
                trend_data[
                    (trend_data["Hour"] >= shift_start_hour)
                    &
                    (trend_data["Hour"] <= shift_end_hour)
                ]["Serial Number"]
                .nunique()
            )

            shift_date = (
                shift_start_hour.strftime("%m/%d")
            )

            fig_hourly.add_annotation(
                x=center_pos,
                y=1.08,
                yref="paper",
                text=(
                    f"<b>{shift_name}</b>"
                    f" | {shift_date}"
                    f" | Total={shift_total}"
                ),
                showarrow=False,
                #bgcolor="rgba(255,255,255,0.8)",               #to add the box inside the name 
                #bordercolor="blue",
                #borderwidth=1,
                font=dict(
                    size=16,
                    color="blue"
                )
            )

            start_idx = i

    # --------------------------------------
    # Layout
    # --------------------------------------

    fig_hourly.update_layout(
        height=850,
        xaxis_title="Hour",
        yaxis_title="SN Count",
        legend_title="Product",
        bargap=0.35,
        margin=dict(
            t=120,
            l=50,
            r=50,
            b=120
        )
    )

    # --------------------------------------
    # Force all Hour Labels
    # --------------------------------------

    fig_hourly.update_xaxes(
        type="category",
        tickmode="array",
        tickvals=hourly["Hour_Label"].unique().tolist(),
        ticktext=hourly["Hour_Label"].unique().tolist(),
        tickangle=-90,
        categoryorder="array",
        categoryarray=hourly["Hour_Label"].unique().tolist()
    )

    st.plotly_chart(
        fig_hourly,
        use_container_width=True
    )

    # --------------------------------------
    # Hourly Data Table #i only disble this table 
    # --------------------------------------
with st.expander("View Hourly Data"):

    pivot_hourly = (
        hourly.pivot_table(
            index="Hour_Label",
            columns="Product Code",
            values="Count",
            fill_value=0
        )
        .reset_index()
    )

    st.dataframe(
        pivot_hourly,
        use_container_width=True
    )
# -------------------------
# Export Excel
# -------------------------

st.subheader("Export")

excel_buffer = BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    pareto.to_excel(
        writer,
        index=False,
        sheet_name="Retest Pareto"
    )

    if len(commonality_fields) > 0:
        common_df.to_excel(
            writer,
            index=False,
            sheet_name="Commonality"
        )

excel_buffer.seek(0)

st.download_button(
    label="📥 Export Excel Report",
    data=excel_buffer,
    file_name="Commonality_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)
