
# ============================================================
# SCRIPT 37: E-NOSE RESEARCH DASHBOARD
# ============================================================

from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

BASE = Path("D:/R_Research/Project/outputs")

DATA = BASE / "36_visualization_dashboard/dashboard_data"
FIG = BASE / "36_visualization_dashboard/figures"

st.set_page_config(
    page_title="E-Nose Research Dashboard",
    page_icon="🧪",
    layout="wide"
)

st.title("Electronic Nose Research Dashboard")
st.caption(
    "Integrated data processing, feature extraction, "
    "PCA and clustering analysis"
)

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

def load_data(filename):
    path = DATA / filename

    if path.exists():
        return pd.read_csv(path)

    return pd.DataFrame()

summary = load_data("36B_dashboard_summary.csv")
features = load_data("36A_feature_summary.csv")
pca = load_data("36C_pca_scores.csv")
variance = load_data("36D_pca_variance.csv")
clusters = load_data("36E_cluster_assignments.csv")
evaluation = load_data("36F_cluster_evaluation.csv")
availability = load_data("36G_dataset_availability.csv")

# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select section",
    [
        "Overview",
        "Dataset Explorer",
        "Feature Analysis",
        "PCA Analysis",
        "Clustering Analysis"
    ]
)

# ------------------------------------------------------------
# OVERVIEW
# ------------------------------------------------------------

if page == "Overview":

    st.header("Research Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Datasets",
        8
    )

    c2.metric(
        "Feature Profiles",
        len(features) and int(features["Feature_Profiles"].sum())
        if not features.empty else 0
    )

    c3.metric(
        "PCA Profiles",
        len(pca)
    )

    st.subheader("Dataset Processing Status")

    if not availability.empty:

        display = availability.copy()

        display["Feature_Available"] = (
            display["Feature_Available"].map(
                {True: "Available", False: "Pending"}
            )
        )

        display["PCA_Available"] = (
            display["PCA_Available"].map(
                {True: "Available", False: "Pending"}
            )
        )

        display["Clustering_Available"] = (
            display["Clustering_Available"].map(
                {True: "Available", False: "Pending"}
            )
        )

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

    st.info(
        "Dataset DS05 masih memerlukan koreksi "
        "pada tahap feature extraction."
    )


# ------------------------------------------------------------
# DATASET EXPLORER - FIXED VERSION
# ------------------------------------------------------------

elif page == "Dataset Explorer":

    st.header("Dataset Explorer")

    if not features.empty:

        datasets = features["Dataset"].dropna().unique()

        selected = st.selectbox(
            "Select Dataset",
            datasets
        )

        row = features[
            features["Dataset"] == selected
        ]

        if not row.empty:

            data = row.iloc[0]

            # Display dataset metrics
            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Feature Profiles",
                int(data["Feature_Profiles"])
            )

            c2.metric(
                "Unique Samples",
                int(data["Unique_Samples"])
            )

            c3.metric(
                "Unique Channels",
                int(data["Unique_Channels"])
            )

            st.subheader(
                f"{selected} - Feature Statistics"
            )

            # Prepare metrics for visualization
            chart_data = pd.DataFrame({
                "Metric": [
                    "Mean Signal",
                    "Mean Standard Deviation",
                    "Mean RMS"
                ],
                "Value": [
                    data["Mean_Signal"],
                    data["Mean_SD"],
                    data["Mean_RMS"]
                ]
            })

            fig = px.bar(
                chart_data,
                x="Metric",
                y="Value",
                title=f"{selected} - Sensor Statistics",
                text_auto=".2f"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.subheader("Dataset Summary")

            st.dataframe(
                row,
                use_container_width=True,
                hide_index=True
            )

    else:

        st.warning(
            "Feature summary data is not available."
        )

# ------------------------------------------------------------
# FEATURE ANALYSIS
# ------------------------------------------------------------

elif page == "Feature Analysis":

    st.header("Feature Analysis")

    if not features.empty:

        fig = px.bar(
            features,
            x="Dataset",
            y="Mean_SD",
            color="Dataset",
            title="Average Sensor Standard Deviation"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.dataframe(
            features,
            use_container_width=True
        )

# ------------------------------------------------------------
# PCA ANALYSIS
# ------------------------------------------------------------

elif page == "PCA Analysis":

    st.header("Principal Component Analysis")

    if not pca.empty:

        dataset = st.selectbox(
            "Select Dataset",
            pca["Dataset"].unique()
        )

        subset = pca[
            pca["Dataset"] == dataset
        ]

        if {"PC1", "PC2"}.issubset(subset.columns):

            fig = px.scatter(
                subset,
                x="PC1",
                y="PC2",
                title=f"{dataset} - PCA Projection",
                hover_data=["Sample_ID", "Channel"]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    if not variance.empty:

        st.subheader("Explained Variance")

        selected = st.selectbox(
            "Variance Dataset",
            variance["Dataset"].unique(),
            key="variance"
        )

        subset = variance[
            variance["Dataset"] == selected
        ]

        fig = px.bar(
            subset,
            x="Principal_Component",
            y="Explained_Variance_Percent"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ------------------------------------------------------------
# CLUSTERING ANALYSIS
# ------------------------------------------------------------

elif page == "Clustering Analysis":

    st.header("Clustering Analysis")

    if not clusters.empty:

        dataset = st.selectbox(
            "Select Dataset",
            clusters["Dataset"].unique()
        )

        subset = clusters[
            clusters["Dataset"] == dataset
        ]

        st.dataframe(
            subset,
            use_container_width=True
        )

        if not evaluation.empty:

            ev = evaluation[
                evaluation["Dataset"] == dataset
            ]

            fig = px.line(
                ev,
                x="K",
                y="Silhouette_Score",
                markers=True,
                title=f"{dataset} - Silhouette Score"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    else:
        st.warning(
            "Clustering results are not available yet."
        )

# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------

st.divider()

st.caption(
    "E-Nose Research Project | Research Data Dashboard"
)