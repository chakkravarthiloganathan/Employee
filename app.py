import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Tech Mental Health Dashboard",
    page_icon="💻",
    layout="wide"
)

st.title("💻 Tech Sector Mental Health & Burnout Analytics")
st.markdown("Explore how workload, job roles, and environment affect burnout levels in tech.")

# 2. Data Loading with Cache
@st.cache_data
def load_data():
    # Load dataset from root directory
    df = pd.read_csv("tech_mental_health_burnout.csv")
    return df

try:
    df = load_data()

    # 3. Sidebar Filtering System
    st.sidebar.header("Global Filters")
    
    # Filter by Job Role
    all_roles = sorted(df['job_role'].unique().tolist())
    selected_roles = st.sidebar.multiselect(
        "Select Job Roles", 
        options=all_roles, 
        default=all_roles[:4] if len(all_roles) > 4 else all_roles
    )
    
    # Filter by Work Mode (Remote, Hybrid, On-site)
    all_modes = sorted(df['work_mode'].unique().tolist())
    selected_modes = st.sidebar.multiselect(
        "Select Work Mode", 
        options=all_modes, 
        default=all_modes
    )

    # Dynamic DataFrame Filtering
    filtered_df = df[
        (df['job_role'].isin(selected_roles)) & 
        (df['work_mode'].isin(selected_modes))
    ]

    # 4. Top KPI Metric Display
    if not filtered_df.empty:
        avg_hours = filtered_df['work_hours_per_week'].mean()
        avg_burnout = filtered_df['burnout_score'].mean()
        avg_stress = filtered_df['stress_level'].mean()
        
        col1, col2, col3 = st.columns(3)
        col1.metric(label="Avg Work Hours / Week", value=f"{avg_hours:.1f} hrs")
        col2.metric(label="Avg Burnout Score", value=f"{avg_burnout:.2f} / 10")
        col3.metric(label="Avg Stress Level", value=f"{avg_stress:.2f} / 10")
    else:
        st.warning("Please select at least one Job Role and Work Mode to populate analytics.")

    st.markdown("---")

    # 5. Interactive Visualizations
    if not filtered_df.empty:
        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("Overtime Hours vs. Burnout Score")
            fig_scatter = px.scatter(
                filtered_df,
                x="overtime_hours",
                y="burnout_score",
                color="work_mode",
                size="meetings_per_day",
                hover_data=["age", "experience_years"],
                title="Impact of Overtime and Meetings on Burnout",
                labels={"overtime_hours": "Weekly Overtime Hours", "burnout_score": "Burnout Score (1-10)"},
                color_discrete_sequence=px.colors.qualitative.Safe
            )
            st.plotly_chart(fig_scatter, use_container_width=True)

        with chart_col2:
            st.subheader("Burnout Severity by Job Role")
            fig_hist = px.histogram(
                filtered_df,
                x="job_role",
                color="burnout_level",
                barmode="group",
                title="Burnout Categories across Tech Segments",
                labels={"job_role": "Job Role", "count": "Employee Count"},
                category_orders={"burnout_level": ["Low", "Medium", "High"]} # Assuming typical categorical breakdown
            )
            st.plotly_chart(fig_hist, use_container_width=True)

        # 6. Detailed Data Table View
        st.markdown("---")
        st.subheader("Raw Data Inspect Tool")
        st.dataframe(
            filtered_df[['job_role', 'experience_years', 'work_mode', 'work_hours_per_week', 'overtime_hours', 'job_satisfaction', 'burnout_score', 'burnout_level']], 
            use_container_width=True,
            hide_index=True
        )

except FileNotFoundError:
    st.error("Error: 'tech_mental_health_burnout.csv' file not found. Ensure it sits in the same directory as this script.")
except Exception as e:
    st.error(f"An unexpected framework error occurred: {e}")