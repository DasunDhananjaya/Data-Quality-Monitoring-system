import streamlit as st
import pandas as pd

# ── Page setup ────────────────────────────────────────────
st.set_page_config(page_title="Student DQ Monitor", page_icon="🎓", layout="wide")

st.title("🎓 Student Data Quality Monitoring System")
st.markdown("---")

# ══════════════════════════════════════════════════════════
# STEP 1 — SAMPLE DATA (with quality issues injected)
# ══════════════════════════════════════════════════════════
def get_sample_data():
    data = {
        "student_id": ["S001", "S002", "S002", "S004", "S005",
                       "S006", "S007", "S008", "S009", "S010"],
        "name":       ["Alice", "Bob", None, "Diana", "Eve",
                       "Frank", None, "Hana", "Ivan", "Jane"],
        "email":      ["alice@gmail.com", "bob@gmail.com", "carol@gmail.com",
                       "diana_bad_email", "eve@gmail.com", "frank@gmail.com",
                       "george@gmail.com", "hana@gmail.com", "not-an-email", "jane@gmail.com"],
        "age":        [20, 22, 21, -5, 23, 19, 25, 22, 20, -1],
        "gpa":        [3.5, 2.8, 3.9, 4.5, 3.1, 2.5, 3.7, 5.0, 3.3, 3.6]
    }
    return pd.DataFrame(data)

# ══════════════════════════════════════════════════════════
# STEP 2 — LOAD DATA (Upload or Sample)
# ══════════════════════════════════════════════════════════
st.sidebar.header("📂 Upload Student Data")
uploaded_file = st.sidebar.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])

if uploaded_file:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)
    st.sidebar.success("✅ File uploaded!")
else:
    df = get_sample_data()
    st.sidebar.info("ℹ️ Using sample data")

# Sidebar navigation
page = st.sidebar.radio("Go to", ["📊 Dashboard", "⚠️ Alerts", "📋 Report", "📜 Governance"])

# ══════════════════════════════════════════════════════════
# STEP 3 — QUALITY CHECKS
# ══════════════════════════════════════════════════════════

# Check 1: Missing Name
missing_names = df[df["name"].isna()]

# Check 2: Duplicate Student ID
duplicate_ids = df[df["student_id"].duplicated(keep=False)]

# Check 3: Invalid Email
def is_valid_email(email):
    if pd.isna(email):
        return False
    return "@" in str(email) and "." in str(email)

invalid_emails = df[~df["email"].apply(is_valid_email)]

# Check 4: Negative Age
negative_ages = df[df["age"] < 0]

# Check 5: GPA greater than 4.0
high_gpa = df[df["gpa"] > 4.0]

# ── Health Score Calculation ──────────────────────────────
total_records = len(df)
total_issues  = (len(missing_names) + len(duplicate_ids) +
                 len(invalid_emails) + len(negative_ages) + len(high_gpa))
health_score  = max(0, round((1 - total_issues / (total_records * 5)) * 100, 1))

def get_status(score):
    if score >= 80: return "🟢 Good"
    if score >= 60: return "🟡 Warning"
    return "🔴 Critical"

# ══════════════════════════════════════════════════════════
# PAGE 1 — DASHBOARD
# ══════════════════════════════════════════════════════════
if page == "📊 Dashboard":

    st.subheader("📊 Dashboard")

    # 4 KPI cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Students", total_records)
    col2.metric("Total Issues",   total_issues)
    col3.metric("Health Score",   f"{health_score}%")
    col4.metric("Status",         get_status(health_score))

    st.markdown("---")

    # Summary table
    st.subheader("📋 Quality Check Summary")
    summary = pd.DataFrame([
        {"Check": "Missing Name",         "Issues Found": len(missing_names), "Severity": "🔴 High"},
        {"Check": "Duplicate Student ID", "Issues Found": len(duplicate_ids), "Severity": "🔴 High"},
        {"Check": "Invalid Email",        "Issues Found": len(invalid_emails),"Severity": "🟡 Medium"},
        {"Check": "Negative Age",         "Issues Found": len(negative_ages), "Severity": "🔴 High"},
        {"Check": "GPA Greater Than 4.0", "Issues Found": len(high_gpa),      "Severity": "🟡 Medium"},
    ])
    st.dataframe(summary, use_container_width=True, hide_index=True)

    st.markdown("---")

    # Raw data
    st.subheader("🗃️ Student Data Preview")
    st.dataframe(df, use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════
# PAGE 2 — ALERTS
# ══════════════════════════════════════════════════════════
elif page == "⚠️ Alerts":

    st.subheader("⚠️ Data Quality Alerts")

    st.markdown("### 🔴 Missing Student Names")
    if len(missing_names) > 0:
        st.error(f"Found {len(missing_names)} students with missing names!")
        st.dataframe(missing_names, use_container_width=True, hide_index=True)
    else:
        st.success("✅ No missing names found.")

    st.markdown("### 🔴 Duplicate Student IDs")
    if len(duplicate_ids) > 0:
        st.error(f"Found {len(duplicate_ids)} records with duplicate IDs!")
        st.dataframe(duplicate_ids, use_container_width=True, hide_index=True)
    else:
        st.success("✅ No duplicate IDs found.")

    st.markdown("### 🟡 Invalid Email Addresses")
    if len(invalid_emails) > 0:
        st.warning(f"Found {len(invalid_emails)} invalid email addresses!")
        st.dataframe(invalid_emails, use_container_width=True, hide_index=True)
    else:
        st.success("✅ All emails are valid.")

    st.markdown("### 🔴 Negative Age Values")
    if len(negative_ages) > 0:
        st.error(f"Found {len(negative_ages)} students with negative age!")
        st.dataframe(negative_ages, use_container_width=True, hide_index=True)
    else:
        st.success("✅ No negative ages found.")

    st.markdown("### 🟡 GPA Greater Than 4.0")
    if len(high_gpa) > 0:
        st.warning(f"Found {len(high_gpa)} students with GPA > 4.0!")
        st.dataframe(high_gpa, use_container_width=True, hide_index=True)
    else:
        st.success("✅ All GPA values are valid.")

# ══════════════════════════════════════════════════════════
# PAGE 3 — REPORT
# ══════════════════════════════════════════════════════════
elif page == "📋 Report":

    st.subheader("📋 Data Health Report")

    report = pd.DataFrame([
        {"Check": "Missing Name",         "Issues": len(missing_names), "Severity": "High",   "Status": "❌ Fix Now" if len(missing_names)  > 0 else "✅ OK"},
        {"Check": "Duplicate Student ID", "Issues": len(duplicate_ids), "Severity": "High",   "Status": "❌ Fix Now" if len(duplicate_ids)  > 0 else "✅ OK"},
        {"Check": "Invalid Email",        "Issues": len(invalid_emails),"Severity": "Medium", "Status": "⚠️ Review" if len(invalid_emails) > 0 else "✅ OK"},
        {"Check": "Negative Age",         "Issues": len(negative_ages), "Severity": "High",   "Status": "❌ Fix Now" if len(negative_ages)  > 0 else "✅ OK"},
        {"Check": "GPA Greater Than 4.0", "Issues": len(high_gpa),      "Severity": "Medium", "Status": "⚠️ Review" if len(high_gpa)       > 0 else "✅ OK"},
    ])

    st.dataframe(report, use_container_width=True, hide_index=True)
    st.markdown(f"### Overall Health Score: **{health_score}%** {get_status(health_score)}")

    # Download as CSV
    csv = report.to_csv(index=False)
    st.download_button("⬇️ Download Report (CSV)", csv,
                       file_name="student_dq_report.csv", mime="text/csv")

# ══════════════════════════════════════════════════════════
# PAGE 4 — GOVERNANCE
# ══════════════════════════════════════════════════════════
elif page == "📜 Governance":

    st.subheader("📜 Data Governance Recommendations")

    st.markdown("### 📏 Data Quality Standards")
    standards = pd.DataFrame([
        {"Field": "Student Name", "Standard": "Must not be empty",           "Fix": "Make name field required"},
        {"Field": "Student ID",   "Standard": "Must be unique",              "Fix": "Add unique ID validation"},
        {"Field": "Email",        "Standard": "Must contain @ and .",        "Fix": "Add email format check"},
        {"Field": "Age",          "Standard": "Must be 15 or above",         "Fix": "Add minimum age validation"},
        {"Field": "GPA",          "Standard": "Must be between 0.0 and 4.0", "Fix": "Add GPA range check"},
    ])
    st.dataframe(standards, use_container_width=True, hide_index=True)

    st.markdown("### 🔧 Recommendations")
    st.error("🔴 High Priority: Fix missing names and duplicate IDs immediately.")
    st.warning("🟡 Medium Priority: Validate all email addresses and GPA values.")
    st.success("🟢 Good Practice: Run this quality check every week.")

    st.markdown("### 📅 Monitoring Schedule")
    schedule = pd.DataFrame([
        {"Frequency": "Daily",   "Task": "Check for new duplicate IDs"},
        {"Frequency": "Weekly",  "Task": "Run full data quality report"},
        {"Frequency": "Monthly", "Task": "Review and update quality standards"},
    ])
    st.dataframe(schedule, use_container_width=True, hide_index=True)
