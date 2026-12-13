import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, timedelta
import database
import attendance

st.set_page_config(
    page_title="AttendIQ",
    page_icon="🎓",
    layout="wide"
)


# -------- ADMIN LOGIN SYSTEM --------

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:

    st.title("🎓 AttendIQ")
    st.subheader("Admin Login")

    with st.form("admin_login"):
        username = st.text_input("Username")
        password = st.text_input(
            "Password",
            type="password"
        )

        login = st.form_submit_button("Login")

        if login:
            if username == "admin" and password == "AttendIQ@123":
                st.session_state.authenticated = True
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid username or password")

    st.stop()

# -------- END LOGIN SYSTEM --------


# -------- ATTENDIQ CUSTOM UI --------

st.markdown("""
<style>

.stApp {
    background-color: #0F1422;
    color: #F5F6FA;
}

[data-testid="stSidebar"] {
    background-color: #151B2B;
    border-right: 1px solid #29334A;
}

[data-testid="stSidebar"] * {
    color: #F5F6FA;
}

.stMetric {
    background-color: #202A3C;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #303D55;
}

.stButton > button {
    background-color: #6C63FF;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #554CE8;
    color: white;
}

h1, h2, h3 {
    color: #FFFFFF;
}

[data-testid="stDataFrame"] {
    border: 1px solid #303D55;
    border-radius: 10px;
}
            

/* Dashboard polish */

[data-testid="stMetric"] {
    background: linear-gradient(135deg, #202A42, #292443);
    padding: 22px;
    border-radius: 16px;
    border: 1px solid #51447C;
    box-shadow: 0 4px 15px rgba(0,0,0,0.2);
}

[data-testid="stMetricValue"] {
    color: #B8ACFF;
    font-size: 30px;
    font-weight: bold;
}

[data-testid="stPlotlyChart"] {
    background: #171F32;
    padding: 12px;
    border-radius: 14px;
    border: 1px solid #303D55;
}

h1 {
    letter-spacing: -1px;
}


</style>
""", unsafe_allow_html=True)

# -------- END CUSTOM UI --------

database.create_tables()

st.title("🎓 AttendIQ")
st.subheader("AI-Based Smart Attendance Management System")

st.sidebar.title("🎓 AttendIQ")
st.sidebar.caption("Smart Attendance System")
st.sidebar.divider()

st.sidebar.title("Navigation")

if st.sidebar.button("Logout"):
    st.session_state.authenticated = False
    st.rerun()

page = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Student Registration",
        "View Students",
        "Face Capture",
        "Train Recognition Model",
        "Live Attendance",
        "Attendance Records"
    ]
)



if page == "Dashboard":

    st.markdown("""
    <h1 style='color:#A99BFF;'>🎓 AttendIQ Analytics</h1>
    <p style='color:#9CA3AF;'>AI Powered Smart Attendance Management</p>
    """, unsafe_allow_html=True)

    students = database.get_students()
    records = database.get_attendance_records()

    if records:
        df = pd.DataFrame(
            records,
            columns=["Student ID", "Student Name",
                     "Date", "Time", "Status"]
        )
        df["Date"] = pd.to_datetime(df["Date"]).dt.date

        start_date, end_date = st.date_input(
            "📅 Select Date Range",
            value=(date.today() - timedelta(days=30),
                   date.today())
        )

        filtered = df[
            (df["Date"] >= start_date) &
            (df["Date"] <= end_date)
        ]

    else:
        df = pd.DataFrame(
            columns=["Student ID", "Student Name",
                     "Date", "Time", "Status"]
        )
        filtered = df

    total = len(students)

    today = date.today()
    today_records = df[df["Date"] == today] if not df.empty else df

    present = today_records["Student ID"].nunique()
    absent = max(0, total - present)

    working_days = filtered["Date"].nunique() if not filtered.empty else 0
    present_entries = len(filtered)

    rate = (
        (present_entries / (total * working_days)) * 100
        if total > 0 and working_days > 0 else 0
    )

    st.markdown("### 📊 Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("👨‍🎓 Total Students", total)
    c2.metric("✅ Present Today", present)
    c3.metric("❌ Absent Today", absent)
    c4.metric("📈 Attendance Rate", f"{rate:.1f}%")

    st.divider()

    if not filtered.empty:

        left, right = st.columns(2)

        with left:
            st.markdown("### 🍩 Attendance Distribution")

            distribution = pd.DataFrame({
                "Status": ["Present", "Absent"],
                "Count": [present, absent]
            })

            fig = px.pie(
                distribution,
                names="Status",
                values="Count",
                hole=0.65,
                color="Status",
                color_discrete_map={
                    "Present": "#8B7CFF",
                    "Absent": "#FF6B81"
                }
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(t=20, b=20, l=10, r=10),
                legend_title_text=""
            )

            st.plotly_chart(fig, use_container_width=True)

        with right:
            st.markdown("### 📅 Daily Attendance")

            daily = (
                filtered.groupby("Date")["Student ID"]
                .nunique()
                .reset_index(name="Students Present")
            )

            fig = px.bar(
                daily,
                x="Date",
                y="Students Present",
                text="Students Present",
                color="Students Present",
                color_continuous_scale="Purples"
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                coloraxis_showscale=False,
                margin=dict(t=20, b=20)
            )

            st.plotly_chart(fig, use_container_width=True)

        st.divider()

        st.markdown("### 📈 Attendance Trend")

        trend = (
            filtered.groupby("Date")["Student ID"]
            .nunique()
            .reset_index(name="Present")
        )

        fig = px.line(
            trend,
            x="Date",
            y="Present",
            markers=True,
            line_shape="spline"
        )

        fig.update_traces(
            line_color="#A99BFF",
            marker_size=9,
            fill="tozeroy",
            fillcolor="rgba(139,124,255,0.12)"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)

        st.divider()

       
        st.markdown("### 🏆 Student-wise Attendance Performance")

        # Get all registered students
        student_df = pd.DataFrame(
            students,
            columns=[
                "ID", "Student ID", "Student Name",
                "Course", "Semester", "Created At"
            ]
        )

        # Count attendance for each student
        attendance_count = (
            filtered.groupby("Student ID")["Date"]
            .nunique()
            .reset_index(name="Days Present")
        )

        # Include students with zero attendance too
        performance = student_df[
            ["Student ID", "Student Name"]
        ].merge(
            attendance_count,
            on="Student ID",
            how="left"
        )

        performance["Days Present"] = (
            performance["Days Present"].fillna(0)
        )

        performance["Attendance %"] = (
            performance["Days Present"] / working_days * 100
        ).round(1)

        # Low attendance status
        performance["Status"] = performance["Attendance %"].apply(
            lambda x: "⚠️ Low Attendance" if x < 75 else "✅ Good"
        )

        # Attendance graph
        fig = px.bar(
            performance.sort_values("Attendance %"),
            x="Attendance %",
            y="Student Name",
            orientation="h",
            text="Attendance %",
            color="Attendance %",
            color_continuous_scale="RdYlGn",
            range_x=[0, 100]
        )

        fig.add_vline(
            x=75,
            line_dash="dash",
            line_color="red",
            annotation_text="75% Minimum"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            margin=dict(t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)

        # Low attendance alert
        low_attendance = performance[
            performance["Attendance %"] < 75
        ]

        st.markdown("### 🚨 Low Attendance Alerts")

        if not low_attendance.empty:
            st.warning(
                f"{len(low_attendance)} student(s) have attendance below 75%."
            )

            st.dataframe(
                low_attendance,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("All students have attendance of 75% or above!")

        st.markdown("### 📋 Complete Attendance Percentage")

        st.dataframe(
            performance,
            use_container_width=True,
            hide_index=True
        )


    else:
        st.info("No attendance records available for this date range.")

    st.divider()

    st.markdown("### 🕒 Recent Activity")

    if not df.empty:
        st.dataframe(
            df.sort_values(
                ["Date", "Time"], ascending=False
            ).head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No recent attendance activity.")

elif page == "Student Registration":
    st.title("Student Registration")

    with st.form("registration_form"):
        student_id = st.text_input("Student ID")
        name = st.text_input("Student Name")
        course = st.selectbox(
            "Course", ["MCA", "BCA", "B.Tech", "Other"]
        )
        semester = st.selectbox(
            "Semester", ["1", "2", "3", "4", "5", "6"]
        )

        submit = st.form_submit_button("Register Student")

        if submit:
            if student_id.strip() and name.strip():
                success, message = database.add_student(
                    student_id.strip(),
                    name.strip(),
                    course,
                    semester
                )

                if success:
                    st.success(message)
                else:
                    st.error(message)
            else:
                st.warning("Please enter Student ID and Name.")

elif page == "View Students":
    st.title("Registered Students")

    students = database.get_students()

    if students:
        df = pd.DataFrame(
            students,
            columns=[
                "ID", "Student ID", "Name",
                "Course", "Semester", "Created At"
            ]
        )
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("No students registered yet.")


elif page == "Face Capture":
    st.title("📸 Face Registration")

    students = database.get_students()

    if students:
        student_options = {
            f"{s[2]} ({s[1]})": s[1]
            for s in students
        }

        selected = st.selectbox(
            "Select Registered Student",
            list(student_options.keys())
        )

        student_id = student_options[selected]

        st.info("Keep your face clearly visible in the camera.")

        if st.button("Start Face Capture"):
            with st.spinner("Opening webcam..."):
                success, message = attendance.capture_faces(
                    student_id
                )

            if success:
                st.success(message)
            else:
                st.error(message)

    else:
        st.warning("Register a student first.")


elif page == "Train Recognition Model":
    st.title("🧠 Train Face Recognition Model")

    st.write(
        "Train the recognition model using captured student faces."
    )

    if st.button("Train Model"):
        with st.spinner("Training model..."):
            success, message = attendance.train_model()

        if success:
            st.success(message)
        else:
            st.error(message)


elif page == "Live Attendance":
    st.title("📷 Live Face Recognition")
    st.write("Scan student faces and mark attendance automatically.")

    if st.button("Start Live Attendance"):
        with st.spinner("Starting face recognition..."):
            result = attendance.live_recognition()

        st.info(result)

    st.warning(
        "Press Q on the webcam window to stop scanning."
    )



elif page == "Attendance Records":
    st.title("📋 Attendance Analytics")

    records = database.get_attendance_records()
    students = database.get_students()

    if records:
        df = pd.DataFrame(
            records,
            columns=[
                "Student ID", "Student Name",
                "Date", "Time", "Status"
            ]
        )

        st.subheader("Student-wise Attendance")

        summary = df.groupby(
            ["Student ID", "Student Name"]
        ).agg(
            Days_Present=("Date", "nunique")
        ).reset_index()

        total_days = df["Date"].nunique()

        summary["Total Working Days"] = total_days

        summary["Attendance Percentage"] = (
            summary["Days_Present"] / total_days * 100
        ).round(2)

        st.dataframe(summary, use_container_width=True)

        st.subheader("📈 Attendance Trend")

        daily = df.groupby("Date").size().reset_index(
            name="Present Students"
        )

        fig = px.bar(
            daily,
            x="Date",
            y="Present Students",
            title="Daily Attendance Trend"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.download_button(
            "Download Full Attendance Report",
            df.to_csv(index=False).encode("utf-8"),
            "AttendIQ_Report.csv",
            "text/csv"
        )

    else:
        st.info("No attendance records found.")
