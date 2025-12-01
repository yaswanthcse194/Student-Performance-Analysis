import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ----------------------------
# PAGE CONFIG & THEME
# ----------------------------
st.set_page_config(
    page_title="10th Grade Performance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Dark theme override
st.markdown("""
<style>
    .stApp { background-color: #0f1116; color: #e0e0e0; }
    section[data-testid="stSidebar"] { background-color: #161925; }
    .css-1v0mbdj, .e1tzin5v0 { background-color: #1a1d29; border-radius: 10px; padding: 16px; }
    h1, h2, h3 { color: #4fc3f7; }
    .stMetric { background-color: #1c2130; padding: 16px; border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# ----------------------------
# LOAD & PREPARE DATA
# ----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv('student_performance_10th.csv')
    # Reshape for subject-wise analysis
    df_melt = df.melt(
        id_vars=['student_id', 'section', 'model_exam', 'Total'],
        value_vars=['Mathematics', 'Science', 'Social Science', 'English', 'Computer Science'],
        var_name='Subject',
        value_name='Marks'
    )
    df_melt['Pass'] = df_melt['Marks'] >= 35
    return df, df_melt

df, df_melt = load_data()

# ----------------------------
# SIDEBAR FILTERS
# ----------------------------
st.sidebar.title("FilterWhere")
sections = st.sidebar.multiselect(
    "Section", 
    options=sorted(df['section'].unique()), 
    default=sorted(df['section'].unique())
)
models = st.sidebar.multiselect(
    "Model Exam", 
    options=sorted(df['model_exam'].unique()), 
    default=sorted(df['model_exam'].unique())
)

# Filter data
filtered = df[
    (df['section'].isin(sections)) &
    (df['model_exam'].isin(models))
]
filtered_melt = df_melt[
    (df_melt['section'].isin(sections)) &
    (df_melt['model_exam'].isin(models))
]

# ----------------------------
# HEADER & METRICS
# ----------------------------
st.title("🎓 10th Grade Academic Performance Dashboard")
st.markdown("Comprehensive analytics of model exams across sections A–E")

# Key metrics
total_students = filtered['student_id'].nunique()
total_records = len(filtered_melt)
failures = filtered_melt[~filtered_melt['Pass']].shape[0]
pass_rate = (1 - failures / total_records) * 100 if total_records > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Students", total_students)
col2.metric("Total Records", total_records)
col3.metric("Failures", failures)
col4.metric("Pass Rate", f"{pass_rate:.1f}%")

# ----------------------------
# VISUALIZATIONS
# ----------------------------

# Row 1: Avg Marks by Subject & Model Trend
c1, c2 = st.columns(2)

with c1:
    avg_subj = filtered_melt.groupby('Subject')['Marks'].mean().round(1).reset_index()
    avg_subj = avg_subj.sort_values('Marks', ascending=False)
    fig1 = px.bar(
        avg_subj, x='Marks', y='Subject',
        orientation='h', title="📊 Avg Marks by Subject",
        color='Marks', color_continuous_scale='teal'
    )
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    model_trend = filtered_melt.groupby('model_exam')['Marks'].mean().round(1).reset_index()
    model_trend['model_exam'] = pd.Categorical(model_trend['model_exam'], 
                                               categories=['Model 1', 'Model 2', 'Model 3', 'Model 4', 'Model 5'])
    model_trend = model_trend.sort_values('model_exam')
    fig2 = px.line(
        model_trend, x='model_exam', y='Marks',
        title="📈 Performance Across Model Exams",
        markers=True, line_shape='spline'
    )
    fig2.update_traces(line_color='#4fc3f7')
    st.plotly_chart(fig2, use_container_width=True)

# Row 2: Section Comparison & Failures
c3, c4 = st.columns(2)

with c3:
    section_avg = filtered_melt.groupby('section')['Marks'].mean().round(1).reset_index()
    fig3 = px.bar(
        section_avg, x='section', y='Marks',
        title="🏛️ Avg Marks by Section",
        color='Marks', color_continuous_scale='sunset'
    )
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    fail_by_subj = filtered_melt[~filtered_melt['Pass']].groupby('Subject').size().reset_index(name='Failures')
    if not fail_by_subj.empty:
        fig4 = px.pie(
            fail_by_subj, names='Subject', values='Failures',
            title="⚠️ Failures by Subject", hole=0.4,
            color_discrete_sequence=px.colors.sequential.Reds_r
        )
    else:
        fig4 = go.Figure().add_annotation(text="No Failures", x=0.5, y=0.5, showarrow=False, font_size=20)
        fig4.update_layout(title="⚠️ Failures by Subject")
    st.plotly_chart(fig4, use_container_width=True)

# Row 3: Heatmap & Distribution
c5, c6 = st.columns(2)

with c5:
    # Failure heatmap: Section vs Subject
    fail_heat = filtered_melt[~filtered_melt['Pass']].groupby(['section', 'Subject']).size().unstack(fill_value=0)
    if not fail_heat.empty:
        fig5 = px.imshow(
            fail_heat,
            labels=dict(x="Subject", y="Section", color="Failures"),
            title="🌡️ Failure Heatmap (Section × Subject)",
            color_continuous_scale='reds'
        )
    else:
        fig5 = go.Figure().add_annotation(text="No failures to show", x=0.5, y=0.5, showarrow=False)
        fig5.update_layout(title="🌡️ Failure Heatmap (Section × Subject)")
    st.plotly_chart(fig5, use_container_width=True)

with c6:
    fig6 = px.histogram(
        filtered_melt, x='Marks', nbins=25,
        title="📉 Marks Distribution",
        color_discrete_sequence=['#64b5f6']
    )
    fig6.update_layout(yaxis_title="Frequency")
    st.plotly_chart(fig6, use_container_width=True)

# Row 4: Top & Bottom Performers (Optional)
st.subheader("🏆 Top & Bottom Performers (Avg Across Models)")
student_avg = filtered.groupby('student_id').agg({
    'Mathematics': 'mean',
    'Science': 'mean',
    'Social Science': 'mean',
    'English': 'mean',
    'Computer Science': 'mean'
}).mean(axis=1).sort_values(ascending=False)

top5 = student_avg.head(5).round(1)
bottom5 = student_avg.tail(5).round(1)

col7, col8 = st.columns(2)
with col7:
    st.write("**Top 5 Students**")
    st.dataframe(top5.to_frame('Avg Marks'), use_container_width=True)
with col8:
    st.write("**Bottom 5 Students**")
    st.dataframe(bottom5.to_frame('Avg Marks'), use_container_width=True)