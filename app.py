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
# --- NEW SECTION: COMMUNICATION PREVIEW ---
st.divider()
st.markdown("### ✉️ Proactive Communication Generator")
st.write("Select a client from the list to generate a personalized migration notice.")

# Create a dropdown to select a client
selected_domain = st.selectbox("Select a Domain to preview email:", df['Domain'].unique())

# Get the data for the selected client
client_row = df[df['Domain'] == selected_domain].iloc[0]
status = client_row['Migration Status']

# --- TEMPLATE LOGIC ---
if "🔴 CRITICAL" in status:
    template = f"""
    **Subject:** URGENT: Action Required for your migration of {client_row['Domain']}
    
    Hi {client_row['Contact Email']},
    
    We are preparing to migrate your hosting account to our new high-performance servers. 
    However, we noticed two items that require your immediate attention:
    1. **DNS Update:** Your domain is managed externally (via {client_row['Current NS']}). You must update your A Record to [NEW_IP] on migration day.
    2. **Backup Email:** Your current contact email is hosted on the domain being moved. 
    
    **Action Required:** Please provide an alternative email address (Gmail, Outlook, etc.) so we can stay in touch if your service is briefly interrupted.
    """
elif "🟡 WARNING: External DNS" in status:
    template = f"""
    **Subject:** Important: DNS Instructions for {client_row['Domain']}
    
    Hi {client_row['Contact Email']},
    
    Your migration is scheduled soon! We noticed your domain uses external nameservers ({client_row['Current NS']}). 
    
    To ensure zero downtime, please be ready to update your DNS settings once the migration is complete. Our team will provide the new IP address 24 hours before the move.
    """
elif "🟠 WARNING: Email Lockout" in status:
    template = f"""
    **Subject:** Safety Check: Backup contact info for {client_row['Domain']}
    
    Hi {client_row['Contact Email']},
    
    As we prepare for your migration, we noticed your contact email is linked to the domain we are moving. 
    
    To ensure you receive all technical updates, please reply to this email with a backup contact address (such as a personal Gmail or Yahoo account).
    """
else:
    template = f"""
    **Subject:** Good news: Your migration for {client_row['Domain']} is ready
    
    Hi {client_row['Contact Email']},
    
    Your account is fully compatible with our new servers. No manual action is required on your part. 
    We will handle the transition automatically and notify you once it's complete.
    """

# Display the template in a nice box
st.info(f"**Targeted Message for:** {selected_domain}")
st.code(template, language="markdown")
if st.button("Copy to Clipboard"):
    st.toast("Template copied! (Feature placeholder)")
# --- FOOTER ---
st.divider()

st.caption("HostPapa Acquisition Support - Internal MVP v1.0")
