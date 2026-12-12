"""PulseBoard - Admin Analytics Dashboard (Streamlit version).

This mirrors the React app in this repository so the project can be deployed
for free on Streamlit Community Cloud, which cannot host a React build.
Run locally with:  streamlit run streamlit_app.py
"""

import math
import random
import re
from datetime import date, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="PulseBoard · Admin Analytics", page_icon="📊", layout="wide")

FIRST = ["Aarav", "Priya", "Rohan", "Sneha", "Kabir", "Ananya", "Vikram", "Meera",
         "Arjun", "Isha", "Nikhil", "Divya", "Aditya", "Kavya", "Rahul", "Neha",
         "Karan", "Pooja", "Manav", "Riya", "Sahil", "Tanvi", "Varun", "Shruti"]
LAST = ["Sharma", "Patel", "Mehta", "Iyer", "Khan", "Reddy", "Nair", "Gupta",
        "Singh", "Desai", "Rao", "Joshi", "Kulkarni", "Verma", "Pillai", "Chopra"]
COUNTRIES = ["India", "United States", "United Kingdom", "UAE", "Singapore",
             "Germany", "Australia", "Canada"]
ROLES = ["Admin", "Editor", "Viewer", "Customer"]
STATUSES = ["Active", "Pending", "Suspended"]
PLANS = ["Free", "Pro", "Enterprise"]
CHANNELS = pd.DataFrame({
    "Channel": ["Organic search", "Direct", "Social media", "Email", "Paid ads", "Referral"],
    "Sessions": [48200, 31500, 24900, 16800, 21400, 9700],
    "Conversion %": [4.9, 5.6, 2.8, 6.4, 3.7, 4.2],
})


def seed_users() -> pd.DataFrame:
    rng = random.Random(20261212)
    rows, used = [], set()
    today = date.today()
    for i in range(48):
        name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        while name in used:
            name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
        used.add(name)
        plan = rng.choice(["Free", "Free", "Pro", "Pro", "Pro", "Enterprise"])
        status = rng.choice(["Active", "Active", "Active", "Active", "Pending", "Suspended"])
        rows.append({
            "ID": f"USR-{1001 + i}",
            "Name": name,
            "Email": f"{name.lower().replace(' ', '.')}@{rng.choice(['gmail.com', 'outlook.com', 'company.io', 'workmail.in'])}",
            "Role": "Admin" if i < 3 else rng.choice(["Editor", "Viewer", "Customer", "Customer", "Customer"]),
            "Status": status,
            "Plan": plan,
            "Country": rng.choice(COUNTRIES),
            "Joined": today - timedelta(days=rng.randint(3, 543)),
            "Sessions": rng.randint(4, 424),
            "Revenue (₹)": 0 if plan == "Free" else round((2400 if plan == "Pro" else 18500) * rng.uniform(0.4, 2.2)),
        })
    return pd.DataFrame(rows).sort_values("Joined", ascending=False).reset_index(drop=True)


def seed_series() -> pd.DataFrame:
    rng = random.Random(987654)
    today = date.today()
    rows = []
    for i in range(729, -1, -1):
        day = today - timedelta(days=i)
        t = 729 - i
        trend = 1 + t / 900
        weekly = {0: 1.02, 1: 1.08, 2: 1.10, 3: 1.06, 4: 0.94, 5: 0.80, 6: 0.72}[day.weekday()]
        wave = 1 + 0.16 * math.sin(t / 28) + 0.08 * math.sin(t / 9)
        sessions = round(4200 * trend * weekly * wave * rng.uniform(0.86, 1.14))
        orders = round(sessions * rng.uniform(0.038, 0.052))
        rows.append({
            "Date": day,
            "Revenue": round(orders * rng.uniform(1150, 1800)),
            "Orders": orders,
            "Sessions": sessions,
            "Active users": round(sessions * rng.uniform(0.52, 0.62)),
        })
    return pd.DataFrame(rows)


if "users" not in st.session_state:
    st.session_state.users = seed_users()
if "dark" not in st.session_state:
    st.session_state.dark = False

users: pd.DataFrame = st.session_state.users
series = seed_series()
template = "plotly_dark" if st.session_state.dark else "plotly_white"

if st.session_state.dark:
    st.markdown(
        "<style>.stApp{background-color:#020617;color:#f1f5f9}"
        "section[data-testid='stSidebar']{background-color:#0f172a}</style>",
        unsafe_allow_html=True,
    )

# --- Sidebar navigation -----------------------------------------------------
with st.sidebar:
    st.markdown("## 📊 PulseBoard")
    st.caption("Admin Analytics Dashboard")
    page = st.radio("Menu", ["Overview", "Analytics", "User Management", "Settings"],
                    label_visibility="collapsed")
    st.divider()
    st.metric("Total users", len(users))
    st.metric("Active users", int((users["Status"] == "Active").sum()))
    st.metric("Paid plans", int((users["Plan"] != "Free").sum()))
    st.divider()
    st.toggle("🌙 Dark mode", key="dark")

st.title(page)

# --- Shared date-range control ----------------------------------------------
def range_picker():
    label = st.radio("Date range", ["7D", "30D", "90D", "12M"], index=1, horizontal=True)
    return {"7D": 7, "30D": 30, "90D": 90, "12M": 365}[label]


def period(days):
    current = series.tail(days)
    previous = series.tail(days * 2).head(days)
    return current, previous


def delta(current, previous, col):
    prev = previous[col].sum()
    return ((current[col].sum() - prev) / prev * 100) if prev else 0.0


def aggregate(frame, days):
    if days <= 31:
        return frame
    rule = "7D" if days <= 92 else "30D"
    grouped = frame.set_index(pd.to_datetime(frame["Date"])).resample(rule).sum(numeric_only=True)
    return grouped.reset_index().rename(columns={"index": "Date"})


if page == "Overview":
    days = range_picker()
    current, previous = period(days)
    conversion = current["Orders"].sum() / current["Sessions"].sum() * 100
    prev_conversion = previous["Orders"].sum() / previous["Sessions"].sum() * 100

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total revenue", f"₹{current['Revenue'].sum() / 100000:.2f} L",
              f"{delta(current, previous, 'Revenue'):+.1f}%")
    c2.metric("Active users", f"{current['Active users'].sum():,}",
              f"{delta(current, previous, 'Active users'):+.1f}%")
    c3.metric("Orders", f"{current['Orders'].sum():,}",
              f"{delta(current, previous, 'Orders'):+.1f}%")
    c4.metric("Conversion rate", f"{conversion:.2f}%", f"{conversion - prev_conversion:+.2f} pts")

    chart = aggregate(current, days)
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Revenue trend")
        fig = px.area(chart, x="Date", y="Revenue", template=template,
                      color_discrete_sequence=["#6366f1"])
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), hovermode="x unified")
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Users by plan")
        plan_counts = users["Plan"].value_counts().rename_axis("Plan").reset_index(name="Users")
        fig = px.pie(plan_counts, names="Plan", values="Users", hole=0.55, template=template,
                     color_discrete_sequence=["#6366f1", "#10b981", "#f59e0b"])
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch")

    left, right = st.columns(2)
    with left:
        st.subheader("Orders")
        fig = px.bar(chart, x="Date", y="Orders", template=template,
                     color_discrete_sequence=["#10b981"])
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch")
    with right:
        st.subheader("Traffic & active users")
        melted = chart.melt(id_vars="Date", value_vars=["Sessions", "Active users"],
                            var_name="Metric", value_name="Count")
        fig = px.line(melted, x="Date", y="Count", color="Metric", template=template,
                      color_discrete_map={"Sessions": "#0ea5e9", "Active users": "#f59e0b"})
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), hovermode="x unified")
        st.plotly_chart(fig, width="stretch")

    st.subheader("Newest users")
    st.dataframe(users.head(5), width="stretch", hide_index=True)

elif page == "Analytics":
    days = range_picker()
    current, previous = period(days)
    metric = st.selectbox("Metric", ["Revenue", "Orders", "Sessions", "Active users"])
    chart = aggregate(current, days)
    fig = px.area(chart, x="Date", y=metric, template=template,
                  color_discrete_sequence=["#6366f1"])
    fig.update_layout(margin=dict(l=10, r=10, t=10, b=10), hovermode="x unified")
    st.plotly_chart(fig, width="stretch")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue", f"₹{current['Revenue'].sum() / 100000:.2f} L")
    c2.metric("Orders", f"{current['Orders'].sum():,}")
    c3.metric("Sessions", f"{current['Sessions'].sum():,}")
    c4.metric("Avg. order value", f"₹{current['Revenue'].sum() / max(current['Orders'].sum(), 1):,.0f}")

    left, right = st.columns(2)
    with left:
        st.subheader("Traffic by channel")
        fig = px.bar(CHANNELS.sort_values("Sessions"), x="Sessions", y="Channel",
                     orientation="h", template=template, color_discrete_sequence=["#8b5cf6"])
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch")
        st.dataframe(CHANNELS.sort_values("Conversion %", ascending=False).head(3),
                     width="stretch", hide_index=True)
    with right:
        st.subheader("Account status")
        status_counts = users["Status"].value_counts().rename_axis("Status").reset_index(name="Users")
        fig = px.pie(status_counts, names="Status", values="Users", hole=0.55, template=template,
                     color_discrete_sequence=["#10b981", "#f59e0b", "#f43f5e"])
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch")
        st.subheader("Top countries")
        countries = users["Country"].value_counts().head(5).rename_axis("Country").reset_index(name="Users")
        fig = px.bar(countries, x="Users", y="Country", orientation="h", template=template,
                     color_discrete_sequence=["#6366f1"])
        fig.update_layout(margin=dict(l=10, r=10, t=10, b=10),
                          yaxis=dict(categoryorder="total ascending"))
        st.plotly_chart(fig, width="stretch")

elif page == "User Management":
    st.caption("Search, filter, add, edit, suspend or delete users. "
               "Changes live in this session; the React version saves them in the browser.")

    f1, f2, f3, f4 = st.columns([2, 1, 1, 1])
    query = f1.text_input("🔍 Search name, email, country or ID")
    role = f2.selectbox("Role", ["All"] + ROLES)
    status = f3.selectbox("Status", ["All"] + STATUSES)
    plan = f4.selectbox("Plan", ["All"] + PLANS)
    sort = st.selectbox("Sort by", ["Newest first", "Oldest first", "Name A–Z",
                                    "Highest revenue", "Most sessions"])

    filtered = users.copy()
    if query:
        mask = filtered.apply(
            lambda r: query.lower() in f"{r['Name']} {r['Email']} {r['Country']} {r['ID']}".lower(),
            axis=1)
        filtered = filtered[mask]
    if role != "All":
        filtered = filtered[filtered["Role"] == role]
    if status != "All":
        filtered = filtered[filtered["Status"] == status]
    if plan != "All":
        filtered = filtered[filtered["Plan"] == plan]
    filtered = filtered.sort_values(
        {"Newest first": ("Joined", False), "Oldest first": ("Joined", True),
         "Name A–Z": ("Name", True), "Highest revenue": ("Revenue (₹)", False),
         "Most sessions": ("Sessions", False)}[sort][0],
        ascending={"Newest first": False, "Oldest first": True, "Name A–Z": True,
                   "Highest revenue": False, "Most sessions": False}[sort],
    )

    st.write(f"Showing **{len(filtered)}** of {len(users)} users")
    if filtered.empty:
        st.info("No users match your filters. Try clearing the search or filters.")
    else:
        st.dataframe(filtered, width="stretch", hide_index=True)
        st.download_button("⬇ Export filtered users as CSV",
                           filtered.to_csv(index=False).encode(),
                           "users-export.csv", "text/csv")

    st.divider()
    add_tab, edit_tab, delete_tab = st.tabs(["➕ Add user", "✏️ Edit / suspend", "🗑️ Delete user"])

    with add_tab:
        with st.form("add_user"):
            name = st.text_input("Full name")
            email = st.text_input("Email")
            c1, c2, c3, c4 = st.columns(4)
            new_role = c1.selectbox("Role", ROLES, index=3)
            new_status = c2.selectbox("Status", STATUSES)
            new_plan = c3.selectbox("Plan", PLANS)
            country = c4.text_input("Country", "India")
            if st.form_submit_button("Add user"):
                if len(name.strip()) < 2:
                    st.error("Please enter the user's name.")
                elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
                    st.error("Please enter a valid email address.")
                elif email.strip().lower() in users["Email"].str.lower().values:
                    st.error("Another user already has this email address.")
                else:
                    next_id = max(int(i.replace("USR-", "")) for i in users["ID"]) + 1
                    st.session_state.users = pd.concat([pd.DataFrame([{
                        "ID": f"USR-{next_id}", "Name": name.strip(),
                        "Email": email.strip().lower(), "Role": new_role,
                        "Status": new_status, "Plan": new_plan, "Country": country,
                        "Joined": date.today(), "Sessions": 0,
                        "Revenue (₹)": {"Free": 0, "Pro": 2400, "Enterprise": 18500}[new_plan],
                    }]), users], ignore_index=True)
                    st.success(f"{name.strip()} added.")
                    st.rerun()

    with edit_tab:
        target = st.selectbox("Choose a user", users["ID"] + " · " + users["Name"], key="edit_target")
        target_id = target.split(" · ")[0]
        row = users[users["ID"] == target_id].iloc[0]
        with st.form("edit_user"):
            name = st.text_input("Full name", row["Name"])
            email = st.text_input("Email", row["Email"])
            c1, c2, c3, c4 = st.columns(4)
            new_role = c1.selectbox("Role", ROLES, index=ROLES.index(row["Role"]))
            new_status = c2.selectbox("Status", STATUSES, index=STATUSES.index(row["Status"]))
            new_plan = c3.selectbox("Plan", PLANS, index=PLANS.index(row["Plan"]))
            country = c4.text_input("Country", row["Country"])
            if st.form_submit_button("Save changes"):
                if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()):
                    st.error("Please enter a valid email address.")
                elif email.strip().lower() in users.loc[users["ID"] != target_id, "Email"].str.lower().values:
                    st.error("Another user already has this email address.")
                else:
                    updated = users.copy()
                    mask = updated["ID"] == target_id
                    updated.loc[mask, ["Name", "Email", "Role", "Status", "Plan", "Country"]] = \
                        [name.strip(), email.strip().lower(), new_role, new_status, new_plan, country]
                    st.session_state.users = updated
                    st.success(f"{name.strip()} updated.")
                    st.rerun()

    with delete_tab:
        target = st.selectbox("Choose a user to delete", users["ID"] + " · " + users["Name"],
                              key="delete_target")
        if st.button("Delete this user", type="primary"):
            st.session_state.users = users[users["ID"] != target.split(" · ")[0]].reset_index(drop=True)
            st.success("User deleted.")
            st.rerun()

else:  # Settings
    st.subheader("Appearance")
    st.write("Use the **🌙 Dark mode** toggle in the sidebar — charts switch theme too.")
    st.subheader("Notifications")
    st.toggle("Email alerts (pending approvals and suspensions)", value=True)
    st.toggle("Weekly report every Monday", value=True)
    st.toggle("Product updates", value=False)
    st.subheader("Demo data")
    st.write(f"You currently have {len(users)} users in this session.")
    if st.button("↩ Restore demo data"):
        st.session_state.users = seed_users()
        st.success("Demo data restored.")
        st.rerun()

st.caption("PulseBoard · Admin Analytics Dashboard · Streamlit + Plotly (React version in this repo)")
