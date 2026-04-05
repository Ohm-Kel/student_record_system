"""
interfaces/web.py
-----------------
Streamlit-based web interface for the Student Record Management System.

Launch with:
    streamlit run interfaces/web.py
    python main.py --web
"""

import sys
import os
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import services.student_service as svc
from algorithms.sort import SORT_ALGORITHMS

# ---------------------------------------------------------------------------
# Page Config & Theme
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Student Record System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,1,0');

    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }

    /* Fix sidebar collapse/expand button icon rendering */
    button[data-testid="stBaseButton-headerNoPadding"] span[data-testid="stIconMaterial"] {
        font-family: 'Material Symbols Rounded', sans-serif !important;
        font-size: 0 !important;
    }
    button[data-testid="stBaseButton-headerNoPadding"] span[data-testid="stIconMaterial"]::after {
        font-size: 24px !important;
        content: "«";
        font-family: 'Inter', sans-serif;
        color: #7b82a0;
    }

    [data-testid="stSidebarCollapsedControl"] button span {
        font-size: 0 !important;
    }
    [data-testid="stSidebarCollapsedControl"] button span::after {
        font-size: 24px !important;
        content: "»";
        font-family: 'Inter', sans-serif;
        color: #7b82a0;
    }

    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e1e2e 0%, #2a2a3e 100%);
        border: 1px solid #3a3a5c;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
    }

    div[data-testid="stMetric"] label {
        font-size: 0.85rem !important;
        color: #9ca3af !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }

    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1117 0%, #1a1a2e 100%);
    }

    section[data-testid="stSidebar"] .stRadio > label {
        font-weight: 600;
        font-size: 0.9rem;
    }

    h1, h2, h3 {
        font-weight: 700 !important;
    }

    .grade-excellent { color: #10b981; font-weight: 700; }
    .grade-good      { color: #3b82f6; font-weight: 600; }
    .grade-average   { color: #f59e0b; font-weight: 600; }
    .grade-poor      { color: #ef4444; font-weight: 700; }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s ease;
    }

    div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(78, 142, 247, 0.3);
    }

    .success-banner {
        background: linear-gradient(135deg, #065f46, #047857);
        color: white;
        padding: 12px 20px;
        border-radius: 10px;
        font-weight: 500;
        margin-bottom: 1rem;
    }

    .info-banner {
        background: linear-gradient(135deg, #1e3a5f, #1e40af);
        color: white;
        padding: 12px 20px;
        border-radius: 10px;
        font-weight: 500;
        margin-bottom: 1rem;
    }
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Session State Initialisation
# ---------------------------------------------------------------------------

if "initialised" not in st.session_state:
    svc.initialise()
    st.session_state.initialised = True
    st.session_state.sort_field = "id"
    st.session_state.sort_order = "asc"
    st.session_state.sort_algo = "3"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_dataframe(students: list = None) -> pd.DataFrame:
    if students is None:
        students = svc.get_all_students()
    if not students:
        return pd.DataFrame(columns=["ID", "Name", "Course", "CWA"])
    df = pd.DataFrame(students)
    df.columns = ["ID", "Name", "Course", "CWA"]
    df["CWA"] = df["CWA"].round(2)
    return df


def _grade_badge(cwa: float) -> str:
    if cwa >= 70:
        return "🟢 First Class"
    elif cwa >= 60:
        return "🔵 Second Class Upper"
    elif cwa >= 50:
        return "🟡 Second Class Lower"
    else:
        return "🔴 Below Average"


def _cwa_color(cwa: float) -> str:
    if cwa >= 70:
        return "#10b981"
    elif cwa >= 60:
        return "#3b82f6"
    elif cwa >= 50:
        return "#f59e0b"
    return "#ef4444"


# ---------------------------------------------------------------------------
# Sidebar Navigation
# ---------------------------------------------------------------------------

with st.sidebar:
    st.markdown("## 🎓 Student Records")
    st.markdown("---")

    page = st.radio(
        "Navigation",
        ["📊 Dashboard", "👥 All Students", "➕ Add Student",
         "✏️ Edit Student", "🗑️ Delete Student", "🔍 Search",
         "📈 Sort & Analyse", "📥 Export Data"],
        label_visibility="collapsed",
    )

    st.markdown("---")

    stats = svc.get_statistics()
    if stats["count"] > 0:
        st.metric("Total Students", stats["count"])
        st.metric("Average CWA", f"{stats['average_cwa']:.1f}")
    else:
        st.caption("No records yet.")

    st.markdown("---")
    st.markdown("##### Switch Interface")

    def _launch_console():
        """Launch the CLI in a new terminal window."""
        import subprocess
        project_root = os.path.join(os.path.dirname(__file__), "..")
        main_path = os.path.normpath(os.path.join(project_root, "main.py"))
        subprocess.Popen(
            f'start cmd /k python "{main_path}" --cli',
            shell=True, cwd=os.path.normpath(project_root),
        )

    def _launch_gui():
        """Launch the Tkinter GUI in a separate process."""
        import subprocess
        project_root = os.path.join(os.path.dirname(__file__), "..")
        main_path = os.path.normpath(os.path.join(project_root, "main.py"))
        subprocess.Popen(
            [sys.executable, main_path, "--gui"],
            cwd=os.path.normpath(project_root),
        )

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🖥️ Console", width="stretch", help="Open CLI in a new terminal window"):
            _launch_console()
            st.toast("Console mode launched in a new terminal window!", icon="🖥️")
    with col_b:
        if st.button("🪟 Desktop", width="stretch", help="Open Tkinter GUI window"):
            _launch_gui()
            st.toast("Desktop GUI launched!", icon="🪟")

    st.markdown("---")
    st.caption("Built with Streamlit + Python")


# ---------------------------------------------------------------------------
# Page: Dashboard
# ---------------------------------------------------------------------------

if page == "📊 Dashboard":
    st.markdown("# 📊 Dashboard")
    st.markdown("Overview of all student academic records at a glance.")
    st.markdown("")

    stats = svc.get_statistics()

    if stats["count"] == 0:
        st.info("No student records found. Add some students to see the dashboard.")
    else:
        # Metric cards row
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Total Students", stats["count"])
        c2.metric("Average CWA", f"{stats['average_cwa']:.2f}")
        c3.metric("Highest CWA", f"{stats['highest_cwa']:.2f}")
        c4.metric("Lowest CWA", f"{stats['lowest_cwa']:.2f}")
        c5.metric("Failing (<50)", stats["failing_count"],
                  delta=f"-{stats['failing_count']}" if stats["failing_count"] else "0",
                  delta_color="inverse")

        st.markdown("")

        col_left, col_right = st.columns([3, 2])

        with col_left:
            st.markdown("### 📋 CWA Distribution")
            df = _get_dataframe()
            import altair as alt

            df["Grade"] = df["CWA"].apply(
                lambda c: "First Class" if c >= 70
                else ("Second Upper" if c >= 60
                      else ("Second Lower" if c >= 50 else "Below Average"))
            )
            color_scale = alt.Scale(
                domain=["First Class", "Second Upper", "Second Lower", "Below Average"],
                range=["#10b981", "#3b82f6", "#f59e0b", "#ef4444"],
            )

            chart = alt.Chart(df).mark_bar(
                cornerRadiusTopLeft=6,
                cornerRadiusTopRight=6,
                opacity=0.85,
            ).encode(
                x=alt.X("Name:N", sort="-y", axis=alt.Axis(labelAngle=-45, labelFontSize=11)),
                y=alt.Y("CWA:Q", scale=alt.Scale(domain=[0, 100]),
                         axis=alt.Axis(labelFontSize=11)),
                color=alt.Color("Grade:N", scale=color_scale,
                                legend=alt.Legend(orient="top", title=None)),
                tooltip=["Name", "Course", "CWA", "Grade"],
            ).properties(height=380).configure_axis(
                grid=False,
            ).configure_view(
                strokeWidth=0,
            )
            st.altair_chart(chart, width="stretch")

        with col_right:
            st.markdown("### 🏆 Top 5 Students")
            top5 = svc.sort(algorithm="3", field="cwa", order="desc")[:5]
            for rank, s in enumerate(top5, 1):
                medal = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][rank - 1]
                color = _cwa_color(s["cwa"])
                st.markdown(
                    f"""<div style="background: linear-gradient(135deg, #1e1e2e, #2a2a3e);
                    border: 1px solid #3a3a5c; border-radius: 10px; padding: 12px 16px;
                    margin-bottom: 8px;">
                    <span style="font-size: 1.3rem;">{medal}</span>
                    <strong style="font-size: 1rem;">{s['name']}</strong>
                    <br><span style="color: #9ca3af; font-size: 0.85rem;">{s['course']}</span>
                    <span style="float: right; font-size: 1.2rem; font-weight: 700;
                    color: {color};">{s['cwa']:.2f}</span>
                    </div>""",
                    unsafe_allow_html=True,
                )

            st.markdown("### 📊 Grade Breakdown")
            students = svc.get_all_students()
            first_class = sum(1 for s in students if s["cwa"] >= 70)
            second_upper = sum(1 for s in students if 60 <= s["cwa"] < 70)
            second_lower = sum(1 for s in students if 50 <= s["cwa"] < 60)
            below = sum(1 for s in students if s["cwa"] < 50)

            grade_df = pd.DataFrame({
                "Grade": ["First Class (≥70)", "2nd Upper (60-69)", "2nd Lower (50-59)", "Below Avg (<50)"],
                "Count": [first_class, second_upper, second_lower, below],
                "Color": ["#10b981", "#3b82f6", "#f59e0b", "#ef4444"],
            })

            pie_chart = alt.Chart(grade_df).mark_arc(
                innerRadius=45, outerRadius=90, cornerRadius=4
            ).encode(
                theta=alt.Theta("Count:Q"),
                color=alt.Color("Grade:N", scale=alt.Scale(
                    domain=grade_df["Grade"].tolist(),
                    range=grade_df["Color"].tolist()
                ), legend=alt.Legend(orient="bottom", columns=2, labelFontSize=11)),
                tooltip=["Grade", "Count"],
            ).properties(height=260)
            st.altair_chart(pie_chart, width="stretch")


# ---------------------------------------------------------------------------
# Page: All Students
# ---------------------------------------------------------------------------

elif page == "👥 All Students":
    st.markdown("# 👥 All Students")

    students = svc.get_all_students()
    if not students:
        st.info("No student records found.")
    else:
        df = _get_dataframe(students)

        col1, col2 = st.columns([2, 1])
        with col1:
            search_text = st.text_input("🔍 Quick filter", placeholder="Type to filter by name, course, or ID...")
        with col2:
            sort_col = st.selectbox("Sort by", ["ID", "Name", "Course", "CWA"], index=0)

        if search_text:
            mask = (
                df["Name"].str.contains(search_text, case=False, na=False) |
                df["Course"].str.contains(search_text, case=False, na=False) |
                df["ID"].astype(str).str.contains(search_text, na=False)
            )
            df = df[mask]

        ascending = st.toggle("Ascending order", value=True)
        df = df.sort_values(sort_col, ascending=ascending).reset_index(drop=True)

        def highlight_cwa(row):
            cwa = row["CWA"]
            if cwa >= 70:
                bg = "background-color: rgba(16, 185, 129, 0.15); color: #10b981;"
            elif cwa >= 60:
                bg = "background-color: rgba(59, 130, 246, 0.15); color: #60a5fa;"
            elif cwa >= 50:
                bg = "background-color: rgba(245, 158, 11, 0.15); color: #f59e0b;"
            else:
                bg = "background-color: rgba(239, 68, 68, 0.15); color: #ef4444;"
            return [""] * 3 + [bg]

        styled_df = df.style.apply(highlight_cwa, axis=1).format({"CWA": "{:.2f}"})
        st.dataframe(styled_df, width="stretch", height=500)

        st.caption(f"Showing {len(df)} of {len(students)} record(s)")


# ---------------------------------------------------------------------------
# Page: Add Student
# ---------------------------------------------------------------------------

elif page == "➕ Add Student":
    st.markdown("# ➕ Add New Student")
    st.markdown("Fill in the details below to register a new student record.")
    st.markdown("")

    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            new_id = st.number_input("Student ID", min_value=1, step=1, value=None,
                                     placeholder="e.g. 1021")
            new_name = st.text_input("Full Name", placeholder="e.g. Kwame Mensah")
        with col2:
            new_course = st.text_input("Programme / Course", placeholder="e.g. Computer Science")
            new_cwa = st.number_input("CWA (0 – 100)", min_value=0.0, max_value=100.0,
                                      step=0.01, value=None, format="%.2f",
                                      placeholder="e.g. 75.50")

        st.markdown("")
        submitted = st.form_submit_button("➕  Add Student", width="stretch")

        if submitted:
            if new_id is None or not new_name or not new_course or new_cwa is None:
                st.error("All fields are required. Please fill in every field.")
            else:
                ok, msg = svc.add_student(int(new_id), new_name, new_course, new_cwa)
                if ok:
                    st.success(f"✅ {msg}")
                    st.balloons()
                else:
                    st.error(f"❌ {msg}")


# ---------------------------------------------------------------------------
# Page: Edit Student
# ---------------------------------------------------------------------------

elif page == "✏️ Edit Student":
    st.markdown("# ✏️ Edit Student Record")

    students = svc.get_all_students()
    if not students:
        st.info("No student records to edit.")
    else:
        student_options = {f"{s['id']} — {s['name']}": s for s in students}
        selected = st.selectbox("Select student to edit", list(student_options.keys()))
        student = student_options[selected]

        st.markdown(f"**Current grade:** {_grade_badge(student['cwa'])}")
        st.markdown("")

        with st.form("edit_form"):
            col1, col2 = st.columns(2)
            with col1:
                st.text_input("Student ID", value=str(student["id"]), disabled=True)
                edit_name = st.text_input("Full Name", value=student["name"])
            with col2:
                edit_course = st.text_input("Programme / Course", value=student["course"])
                edit_cwa = st.number_input("CWA (0 – 100)", min_value=0.0, max_value=100.0,
                                           step=0.01, value=float(student["cwa"]), format="%.2f")

            st.markdown("")
            submitted = st.form_submit_button("💾  Save Changes", width="stretch")

            if submitted:
                ok, msg = svc.update_student(
                    student["id"],
                    name=edit_name or None,
                    course=edit_course or None,
                    cwa=edit_cwa,
                )
                if ok:
                    st.success(f"✅ {msg}")
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")


# ---------------------------------------------------------------------------
# Page: Delete Student
# ---------------------------------------------------------------------------

elif page == "🗑️ Delete Student":
    st.markdown("# 🗑️ Delete Student Record")

    students = svc.get_all_students()
    if not students:
        st.info("No student records to delete.")
    else:
        student_options = {f"{s['id']} — {s['name']}": s for s in students}
        selected = st.selectbox("Select student to delete", list(student_options.keys()))
        student = student_options[selected]

        st.markdown("")
        st.markdown(
            f"""<div style="background: linear-gradient(135deg, #2b1a1a, #3b1a1a);
            border: 1px solid #ef4444; border-radius: 10px; padding: 20px; margin: 10px 0;">
            <h4 style="color: #ef4444; margin-top: 0;">⚠️ You are about to delete:</h4>
            <p><strong>ID:</strong> {student['id']}<br>
            <strong>Name:</strong> {student['name']}<br>
            <strong>Course:</strong> {student['course']}<br>
            <strong>CWA:</strong> {student['cwa']:.2f}</p>
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown("")
        col1, col2, _ = st.columns([1, 1, 3])
        with col1:
            if st.button("🗑️  Delete", type="primary", width="stretch"):
                ok, msg = svc.delete_student(student["id"])
                if ok:
                    st.success(f"✅ {msg}")
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")
        with col2:
            if st.button("Cancel", width="stretch"):
                st.rerun()


# ---------------------------------------------------------------------------
# Page: Search
# ---------------------------------------------------------------------------

elif page == "🔍 Search":
    st.markdown("# 🔍 Search Students")

    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        query = st.text_input("Search query", placeholder="Enter name, ID, or course...")
    with col2:
        field = st.selectbox("Search field", ["name", "id", "course"])
    with col3:
        method = st.selectbox("Algorithm", ["linear", "binary"])

    if query:
        results = svc.search(query=query, method=method, field=field)
        if results:
            st.markdown(f"### Found {len(results)} result(s)")
            df = _get_dataframe(results)

            def highlight_cwa(row):
                cwa = row["CWA"]
                if cwa >= 70:
                    bg = "background-color: rgba(16, 185, 129, 0.15); color: #10b981;"
                elif cwa >= 60:
                    bg = "background-color: rgba(59, 130, 246, 0.15); color: #60a5fa;"
                elif cwa >= 50:
                    bg = "background-color: rgba(245, 158, 11, 0.15); color: #f59e0b;"
                else:
                    bg = "background-color: rgba(239, 68, 68, 0.15); color: #ef4444;"
                return [""] * 3 + [bg]

            styled_df = df.style.apply(highlight_cwa, axis=1).format({"CWA": "{:.2f}"})
            st.dataframe(styled_df, width="stretch")

            if method == "binary":
                st.caption("🔬 Binary search used — requires exact match, O(log n) performance")
            else:
                st.caption("🔬 Linear search used — supports partial matching, O(n) performance")
        else:
            st.warning(f'No results found for "{query}" in [{field}] using {method} search.')
    else:
        st.caption("Start typing to search through student records.")


# ---------------------------------------------------------------------------
# Page: Sort & Analyse
# ---------------------------------------------------------------------------

elif page == "📈 Sort & Analyse":
    st.markdown("# 📈 Sort & Analyse")

    students = svc.get_all_students()
    if not students:
        st.info("No student records available.")
    else:
        col1, col2, col3 = st.columns(3)
        with col1:
            algo_names = {k: v[0] for k, v in SORT_ALGORITHMS.items()}
            algo_key = st.selectbox(
                "Sorting Algorithm",
                list(algo_names.keys()),
                format_func=lambda k: f"{algo_names[k]}",
                index=2,
            )
        with col2:
            sort_field = st.selectbox("Sort by field", ["cwa", "name", "id", "course"])
        with col3:
            sort_order = st.selectbox("Order", ["Ascending", "Descending"])

        order = "asc" if sort_order == "Ascending" else "desc"
        sorted_students = svc.sort(algorithm=algo_key, field=sort_field, order=order)
        df = _get_dataframe(sorted_students)

        algo_label = algo_names[algo_key]
        st.markdown(f"**Sorted by** `{sort_field}` **{sort_order.lower()}** using **{algo_label}**")
        st.markdown("")

        def highlight_cwa(row):
            cwa = row["CWA"]
            if cwa >= 70:
                bg = "background-color: rgba(16, 185, 129, 0.15); color: #10b981;"
            elif cwa >= 60:
                bg = "background-color: rgba(59, 130, 246, 0.15); color: #60a5fa;"
            elif cwa >= 50:
                bg = "background-color: rgba(245, 158, 11, 0.15); color: #f59e0b;"
            else:
                bg = "background-color: rgba(239, 68, 68, 0.15); color: #ef4444;"
            return [""] * 3 + [bg]

        styled_df = df.style.apply(highlight_cwa, axis=1).format({"CWA": "{:.2f}"})
        st.dataframe(styled_df, width="stretch", height=460)

        st.markdown("---")
        st.markdown("### ⏱️ Algorithm Complexity")
        complexity = {
            "1": ("O(n)", "O(n²)", "O(n²)", "Simple swap-based; good for educational demos"),
            "2": ("O(n)", "O(n²)", "O(n²)", "Efficient on nearly-sorted data"),
            "3": ("O(n log n)", "O(n log n)", "O(n log n)", "Best all-round choice; divide & conquer"),
        }
        best, avg, worst, note = complexity[algo_key]
        cc1, cc2, cc3 = st.columns(3)
        cc1.metric("Best Case", best)
        cc2.metric("Average Case", avg)
        cc3.metric("Worst Case", worst)
        st.caption(f"💡 {note}")


# ---------------------------------------------------------------------------
# Page: Export Data
# ---------------------------------------------------------------------------

elif page == "📥 Export Data":
    st.markdown("# 📥 Export Data")

    students = svc.get_all_students()
    if not students:
        st.info("No student records to export.")
    else:
        df = _get_dataframe(students)

        st.markdown(f"**{len(students)}** records ready for export.")
        st.markdown("")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📄 CSV Download")
            csv_data = df.to_csv(index=False)
            st.download_button(
                label="⬇️  Download CSV",
                data=csv_data,
                file_name="student_records.csv",
                mime="text/csv",
                width="stretch",
            )

        with col2:
            st.markdown("### 📊 JSON Download")
            import json
            json_data = json.dumps(students, indent=4, ensure_ascii=False)
            st.download_button(
                label="⬇️  Download JSON",
                data=json_data,
                file_name="student_records.json",
                mime="application/json",
                width="stretch",
            )

        st.markdown("---")
        st.markdown("### 👀 Preview")
        st.dataframe(df, width="stretch")


# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------

st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #6b7280; font-size: 0.85rem; padding: 10px;'>"
    "🎓 Student Record Management System &nbsp;•&nbsp; Built with Python & Streamlit"
    "</div>",
    unsafe_allow_html=True,
)
