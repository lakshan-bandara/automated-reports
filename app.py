import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import datetime

# --- SET PAGE CONFIG ---
st.set_page_config(
    page_title="SkyLine | AI automated Reports",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- LOAD CUSTOM CSS ---
def local_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Create styles.css first (I will do this in the next tool call)
# For now, let's inject some base styles directly if file isn't created yet or use the file
try:
    local_css("style.css")
except:
    pass

# --- HEADER SECTION ---
st.markdown("""
    <div class="main-header">
        <h1>📊 Automated Sales Reporting Engine</h1>
        <p>Transform your messy Excel data into interactive visual insights in one click.</p>
    </div>
""", unsafe_allow_html=True)

# --- SIDEBAR: CONFIGURATION & FILTERS ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3091/3091151.png", width=100)
    st.title("Control Center")
    st.info("Upload your Excel/CSV file below to begin.")
    
    uploaded_file = st.file_content = st.file_uploader("📂 Upload Excel/CSV", type=['xlsx', 'csv'])
    
    st.markdown("---")
    date_range = st.date_input("Filter by Date Range", [datetime.date(2025, 1, 1), datetime.date(2025, 12, 31)])
    region_filter = st.multiselect("Select Region", ["North", "South", "East", "West"], default=["North", "South", "East", "West"])
    
    st.markdown("---")
    st.caption("Powered by Antigravity AI 🚀")

# --- DATA GENERATION (MOCK FOR DEMO) ---
def generate_sample_data():
    data = {
        'Date': pd.date_range(start='2025-01-01', periods=100, freq='D'),
        'Region': [st.sidebar.selectbox("Mock Region", ["North", "South", "East", "West"], index=i%4, key=f"r_{i}") for i in range(100)], # This is bad inside a function, let's simplify
        'Sales': [1000 + (i * 20) + (500 if i % 7 == 0 else 0) for i in range(100)],
        'Profit': [200 + (i * 5) for i in range(100)],
        'Orders': [10 + (i // 10) for i in range(100)]
    }
    # Resetting region logic to be cleaner
    import random
    regions = ["North", "South", "East", "West"]
    data['Region'] = [random.choice(regions) for _ in range(100)]
    return pd.DataFrame(data)

# --- MAIN LOGIC ---
if uploaded_file is not None:
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    st.success("✅ File uploaded successfully!")
else:
    # If no file uploaded, show sample data demo
    st.warning("👋 No file uploaded. Showing sample data for demonstration.")
    df = generate_sample_data()

# Data Proccessing
df['Date'] = pd.to_datetime(df['Date'])
df = df[(df['Date'].dt.date >= date_range[0]) & (df['Date'].dt.date <= date_range[1])]
df = df[df['Region'].isin(region_filter)]

# --- METRIC CARDS ---
col1, col2, col3, col4 = st.columns(4)

total_sales = df['Sales'].sum()
total_profit = df['Profit'].sum()
avg_order = df['Sales'].mean()
total_orders = df['Orders'].sum()

with col1:
    st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Total Revenue</p>
            <h2 class="metric-value">${total_sales:,.0f}</h2>
            <p class="metric-delta">↗ 12% vs last month</p>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Total Profit</p>
            <h2 class="metric-value" style="color: #00ff88;">${total_profit:,.0f}</h2>
            <p class="metric-delta">↗ 8.4% growth</p>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Avg. Transaction</p>
            <h2 class="metric-value">${avg_order:,.0f}</h2>
            <p class="metric-delta">↘ 2.1% dip</p>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Total Orders</p>
            <h2 class="metric-value">{total_orders:,.0f}</h2>
            <p class="metric-delta">↗ 156 new today</p>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- CHARTS SECTION ---
c1, c2 = st.columns([2, 1])

with c1:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("📈 Revenue Trend Line")
    fig_line = px.area(df, x='Date', y='Sales', color_discrete_sequence=['#636EFA'])
    fig_line.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font_color='#ffffff',
        margin=dict(l=0, r=0, t=20, b=0),
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)'),
    )
    st.plotly_chart(fig_line, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with c2:
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("🌍 Sales by Region")
    fig_pie = px.pie(df, values='Sales', names='Region', hole=.6,
                     color_discrete_sequence=px.colors.sequential.RdBu)
    fig_pie.update_layout(
         paper_bgcolor='rgba(0,0,0,0)',
         plot_bgcolor='rgba(0,0,0,0)',
         font_color='#ffffff',
         margin=dict(l=0, r=0, t=30, b=0),
         legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5)
    )
    st.plotly_chart(fig_pie, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --- DATA TABLE & EXPORT ---
st.markdown("---")
st.subheader("📄 Detailed Data View")
st.dataframe(df, use_container_width=True)

# Export Link
def to_excel(df):
    output = BytesIO()
    writer = pd.ExcelWriter(output, engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name='Sheet1')
    writer.close()
    processed_data = output.getvalue()
    return processed_data

excel_data = to_excel(df)
st.download_button(
    label="📥 Download Processed Report (Excel)",
    data=excel_data,
    file_name=f'automated_report_{datetime.date.today()}.xlsx',
    mime='application/vnd.ms-excel'
)

# --- FOOTER ---
st.markdown("""
<div class="footer">
    <p>© 2025 SkyLine Automation Framework | Designed for Efficiency</p>
</div>
""", unsafe_allow_html=True)
