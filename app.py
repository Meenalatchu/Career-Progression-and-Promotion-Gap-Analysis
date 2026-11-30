
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Career Progression Analysis",
    layout="wide"
)

st.title(
    "Career Progression and Promotion Gap Analysis"
)

st.subheader(
    "Retention Optimization Dashboard"
)

# Load processed dataset

df = pd.read_csv(
    "career_progression_enriched.csv"
)

# Sidebar filters

st.sidebar.header("Employee Filters")

department = st.sidebar.multiselect(
    "Select Department",
    options=sorted(df['Department'].dropna().unique()),
    default=sorted(df['Department'].dropna().unique())
)

job_role = st.sidebar.multiselect(
    "Select Job Role",
    options=sorted(df['JobRole'].dropna().unique()),
    default=sorted(df['JobRole'].dropna().unique())
)

career_stage = st.sidebar.selectbox(
    "Career Stage",
    ["All", "Early Career", "Mid Career", "Senior Career"]
)

promotion_threshold = st.sidebar.slider(
    "Minimum Years Since Last Promotion",
    min_value=0,
    max_value=int(df['YearsSinceLastPromotion'].max()),
    value=0
)

# Create career stage

df['CareerStage'] = pd.cut(
    df['YearsAtCompany'],
    bins=[-1, 2, 10, float('inf')],
    labels=[
        'Early Career',
        'Mid Career',
        'Senior Career'
    ]
)

# Apply filters

filtered = df[
    (df['Department'].isin(department)) &
    (df['JobRole'].isin(job_role)) &
    (df['YearsSinceLastPromotion'] >= promotion_threshold)
].copy()

if career_stage != "All":
    filtered = filtered[
        filtered['CareerStage'] == career_stage
    ]

# KPI metrics

st.header("Executive Summary")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Employees",
    len(filtered)
)

c2.metric(
    "High Promotion Gap",
    int((filtered['PromotionGapScore'] == 'High').sum())
)

c3.metric(
    "Retention Opportunities",
    int(filtered['RetentionOpportunityFlag'].sum())
)

c4.metric(
    "Average Opportunity Index",
    round(filtered['RetentionOpportunityIndex'].mean(), 2)
    if len(filtered) else 0
)

# Dashboard tabs

tab1, tab2, tab3, tab4 = st.tabs([
    "Career Clustering",
    "Promotion Gap Monitor",
    "Retention Opportunities",
    "Manager Insights"
])

# Tab 1: Career Clustering

with tab1:

    st.header("Career Path Clustering")

    if len(filtered):

        cluster_counts = filtered[
            'CareerClusterLabel'
        ].value_counts()

        st.bar_chart(cluster_counts)

        st.subheader("Career Cluster Profiles")

        st.dataframe(
            filtered.groupby('CareerCluster')[
                [
                    'YearsAtCompany',
                    'YearsInCurrentRole',
                    'YearsSinceLastPromotion',
                    'TrainingTimesLastYear'
                ]
            ].mean().round(2),
            use_container_width=True
        )

    else:
        st.info("No employees match the selected filters.")

# Tab 2: Promotion Gap Monitor

with tab2:

    st.header("Promotion Gap Monitor")

    if len(filtered):

        gap_counts = filtered[
            'PromotionGapScore'
        ].value_counts().reindex(
            ['Low', 'Medium', 'High'],
            fill_value=0
        )

        st.bar_chart(gap_counts)

        st.subheader("Employees with Promotion Gaps")

        st.dataframe(
            filtered[
                [
                    'EmployeeRecordID',
                    'Department',
                    'JobRole',
                    'YearsAtCompany',
                    'YearsSinceLastPromotion',
                    'PromotionGapScore'
                ]
            ].sort_values(
                'YearsSinceLastPromotion',
                ascending=False
            ),
            use_container_width=True
        )

    else:
        st.info("No employees match the selected filters.")

# Tab 3: Retention Opportunity

with tab3:

    st.header("Retention Opportunity Panel")

    opportunities = filtered[
        filtered['RetentionOpportunityFlag'] == True
    ]

    st.metric(
        "Employees needing career intervention",
        len(opportunities)
    )

    st.dataframe(
        opportunities[
            [
                'EmployeeRecordID',
                'Department',
                'JobRole',
                'PromotionGapScore',
                'TrainingNeedIndicator',
                'RetentionOpportunityIndex',
                'SuggestedRetentionAction'
            ]
        ].sort_values(
            'RetentionOpportunityIndex',
            ascending=False
        ),
        use_container_width=True
    )

# Tab 4: Manager Insights

with tab4:

    st.header("Managerial Insight Dashboard")

    if len(filtered):

        manager_summary = filtered.groupby(
            'ManagerStabilityImpact'
        ).agg(
            EmployeeCount=(
                'EmployeeRecordID', 'count'
            ),
            AverageRoleTenure=(
                'YearsInCurrentRole', 'mean'
            ),
            AveragePromotionGap=(
                'YearsSinceLastPromotion', 'mean'
            )
        ).round(2)

        st.dataframe(
            manager_summary,
            use_container_width=True
        )

        st.bar_chart(
            manager_summary[
                'AveragePromotionGap'
            ]
        )

    else:
        st.info("No employees match the selected filters.")

st.divider()

st.caption(
    "Career intelligence prototype. "
    "Scores are decision-support indicators, "
    "not automated employment decisions."
)
