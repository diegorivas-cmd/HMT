import streamlit as st
import pandas as pd

# --- PAGE CONFIG ---
st.set_page_config(page_title="HostPapa Migration Shield", layout="wide")

# --- CUSTOM CSS FOR BRANDING ---
st.markdown("""
    <style>
    .main { background-color: #f5f5f5; }
    .stButton>button { background-color: #00a651; color: white; border-radius: 5px; }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.title("🛡️ HostPapa Migration Shield (MVP)")
st.subheader("Pre-Migration Risk Assessment Tool")
st.write("Identify high-risk customers before the migration starts to reduce support tickets.")

# --- SIDEBAR / UPLOAD ---
st.sidebar.header("Migration Source")
uploaded_file = st.sidebar.file_uploader("Upload WHMCS Client Export (CSV)", type=["csv"])

# --- DATA PROCESSING ---
if uploaded_file is None:
    st.info("💡 Pro-tip: Showing sample data for demonstration purposes.")
    data = {
        "Client ID": [101, 102, 103, 104, 105],
        "Domain": ["bakery-shop.com", "tech-consulting.net", "local-gym.org", "my-personal-blog.com", "fast-hosting.xyz"],
        "Contact Email": ["owner@bakery-shop.com", "admin@gmail.com", "manager@local-gym.org", "user@outlook.com", "support@fast-hosting.xyz"],
        "Current NS": ["ns1.oldhost.com", "ns1.godaddy.com", "ns1.oldhost.com", "ns1.cloudflare.com", "ns1.bluehost.com"]
    }
    df = pd.DataFrame(data)
else:
    df = pd.read_csv(uploaded_file)

# --- RISK ANALYSIS LOGIC ---
def analyze_risk(row):
    # Check for 3rd party DNS
    external_keywords = ["godaddy", "cloudflare", "namecheap", "google", "wix"]
    is_external = any(ext in row['Current NS'].lower() for ext in external_keywords)
    
    # Check for Email Lockout (Email domain matches website domain)
    email_domain = row['Contact Email'].split('@')[-1]
    is_lockout = email_domain.lower() in row['Domain'].lower()
    
    if is_external and is_lockout:
        return "🔴 CRITICAL: External DNS & Email at Risk"
    elif is_external:
        return "🟡 WARNING: External DNS"
    elif is_lockout:
        return "🟠 WARNING: Email Lockout Risk"
    else:
        return "🟢 SAFE: Standard Migration"

df['Migration Status'] = df.apply(analyze_risk, axis=1)

# --- DASHBOARD LAYOUT ---
st.divider()
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📋 Client Risk Audit")
    st.dataframe(df, use_container_width=True, hide_index=True)

with col2:
    st.markdown("### 📊 Readiness Summary")
    total = len(df)
    critical = len(df[df['Migration Status'].str.contains("🔴")])
    safe = len(df[df['Migration Status'].str.contains("🟢")])
    
    st.metric("Safe to Migrate", f"{safe}", delta=f"{(safe/total)*100:.0f}% of total")
    st.metric("Critical Intervention Required", f"{critical}", delta=f"-{(critical/total)*100:.0f}%", delta_color="inverse")
    
    st.write("---")
    if st.button("Generate Pre-migration Alerts"):
        st.balloons()
        st.success("Custom email templates drafted for high-risk clients!")

# --- FOOTER ---
st.divider()
st.caption("HostPapa Acquisition Support - Internal MVP v1.0")