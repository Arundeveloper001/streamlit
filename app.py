import streamlit as st
from modules import analyze_task, generate_output, execute_task, visualize
from fpdf import FPDF
import sqlite3

def create_pdf(text):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.multi_cell(0, 10, text)
    return pdf.output(dest='S')

def init_db():
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT,
        role TEXT,
        name TEXT,
        email TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS task_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        input TEXT,
        output TEXT,
        rating INTEGER,
        feedback TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS staff_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task TEXT,
        assigned_by TEXT,
        status TEXT DEFAULT 'Pending'
    )''')
    conn.commit()
    conn.close()

def check_user(username, password, role):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?", (username, password, role))
    user = c.fetchone()
    conn.close()
    return user is not None

def register_user(username, password, role):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password, role, name, email) VALUES (?, ?, ?, ?, ?)", (username, password, role, username, ''))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    conn.close()
    return success

def update_profile(username, name, email):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("UPDATE users SET name=?, email=? WHERE username=?", (name, email, username))
    conn.commit()
    conn.close()

def add_task_history(username, input, output, rating, feedback):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("INSERT INTO task_history (username, input, output, rating, feedback) VALUES (?, ?, ?, ?, ?)", (username, input, output, rating, feedback))
    conn.commit()
    conn.close()

def get_task_history(username):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("SELECT input, output, rating, feedback FROM task_history WHERE username=? ORDER BY id DESC", (username,))
    rows = c.fetchall()
    conn.close()
    return [{'input': r[0], 'output': r[1], 'rating': r[2], 'feedback': r[3]} for r in rows]

def get_users():
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("SELECT username, role FROM users")
    rows = c.fetchall()
    conn.close()
    return rows

def get_staff_tasks():
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("SELECT id, task, assigned_by, status FROM staff_tasks ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def add_staff_task(task, assigned_by):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("INSERT INTO staff_tasks (task, assigned_by) VALUES (?, ?)", (task, assigned_by))
    conn.commit()
    conn.close()

def update_staff_task_status(task_id, status):
    conn = sqlite3.connect('app.db')
    c = conn.cursor()
    c.execute("UPDATE staff_tasks SET status=? WHERE id=?", (status, task_id))
    conn.commit()
    conn.close()

init_db()

# Include Bootstrap and custom CSS for animations
st.markdown("""
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
body {
    background-color: blue;
}
.fade-in {
    animation: fadeIn 1s ease-in;
}
@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}
.slide-in {
    animation: slideIn 0.5s ease-out;
}
@keyframes slideIn {
    from { transform: translateX(-100%); opacity: 0; }
    to { transform: translateX(0); opacity: 1; }
}
.bounce {
    animation: bounce 0.6s ease;
}
@keyframes bounce {
    0%, 20%, 53%, 80%, 100% { transform: translate3d(0,0,0); }
    40%, 43% { transform: translate3d(0, -30px, 0); }
    70% { transform: translate3d(0, -15px, 0); }
    90% { transform: translate3d(0, -4px, 0); }
}
</style>
""", unsafe_allow_html=True)

# Session state for auth
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.username = None
    st.session_state.profile = {}

if not st.session_state.logged_in:
    st.title("Login / Register for Generative AI Work Execution")

    tab_user, tab_staff, tab_admin = st.tabs(["User Panel Login", "Staff Panel Login", "Admin Panel Login"])

    for tab, role_name in [(tab_user, "User"), (tab_staff, "Staff"), (tab_admin, "Admin")]:
        with tab:
            st.markdown(f'<h2 class="fade-in">{role_name} Login / Register</h2>', unsafe_allow_html=True)
            sub_tab_login, sub_tab_register = st.tabs([f"{role_name} Login", f"{role_name} Register"])

            with sub_tab_login:
                username = st.text_input(f"Username for {role_name}", key=f"login_{role_name}_username")
                password = st.text_input(f"Password for {role_name}", type="password", key=f"login_{role_name}_password")
                if st.button(f"Login as {role_name}", key=f"login_{role_name}"):
                    if check_user(username, password, role_name):
                        st.session_state.logged_in = True
                        st.session_state.role = role_name
                        st.session_state.username = username
                        conn = sqlite3.connect('app.db')
                        c = conn.cursor()
                        c.execute("SELECT name, email FROM users WHERE username=?", (username,))
                        row = c.fetchone()
                        conn.close()
                        st.session_state.profile = {'name': row[0], 'email': row[1]}
                        st.success(f"Logged in as {role_name}!")
                        st.rerun()
                    else:
                        st.error("Invalid credentials")

            with sub_tab_register:
                new_username = st.text_input(f"New Username for {role_name}", key=f"reg_{role_name}_username")
                new_password = st.text_input(f"New Password for {role_name}", type="password", key=f"reg_{role_name}_password")
                if st.button(f"Register as {role_name}", key=f"reg_{role_name}"):
                    if register_user(new_username, new_password, role_name):
                        st.success(f"Registered as {role_name}! Please login.")
                    else:
                        st.error("Username already exists or empty")

else:
    st.title(f"Generative AI based Work Execution - {st.session_state.role} Panel")

    # Logout button
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.username = None
        st.session_state.profile = {}
        st.rerun()

tab1, tab2, tab3 = st.tabs(["User Panel", "Staff Panel", "Admin Panel"])

with tab1:
    st.markdown('<h1 class="fade-in">User Panel</h1>', unsafe_allow_html=True)
    st.markdown('<p class="slide-in">🤖 Enter your task in natural language and let AI handle the rest!</p>', unsafe_allow_html=True)

    user_input = st.text_area("Task Instructions:", height=100)

    uploaded_file = st.file_uploader("Upload a file (optional, text-based)", type=['txt', 'md', 'py'])

    if st.button("Execute Task"):
        full_input = user_input
        if uploaded_file is not None:
            file_content = str(uploaded_file.read(), 'utf-8')
            full_input += "\n\nUploaded File Content:\n" + file_content

        if full_input.strip():
            with st.spinner("Analyzing task..."):
                task_type, keywords = analyze_task(full_input)

            st.markdown('<h3 class="bounce">Task Analysis</h3>', unsafe_allow_html=True)
            st.write(f"**Task Type:** {task_type}")
            st.write(f"**Keywords:** {', '.join(keywords)}")

            with st.spinner("Generating output..."):
                generated = generate_output(task_type, keywords, full_input)

            with st.spinner("Executing task..."):
                result = execute_task(task_type, generated)

            output = visualize(result)

            st.markdown('<h3 class="bounce">Result</h3>', unsafe_allow_html=True)
            st.text_area("Output:", value=output, height=300, disabled=True)

            # Download buttons
            st.download_button(
                label="Download as Text",
                data=output,
                file_name="result.txt",
                mime="text/plain"
            )
            pdf_data = create_pdf(output)
            st.download_button(
                label="Download as PDF",
                data=pdf_data,
                file_name="result.pdf",
                mime="application/pdf"
            )
            st.balloons()  # Animative success

            st.markdown('<h4>Rate and Provide Feedback</h4>', unsafe_allow_html=True)
            rating = st.slider("Rate the AI response (1-5)", 1, 5, 3)
            feedback = st.text_area("Feedback (optional)", height=50)
            if st.button("Submit Feedback"):
                add_task_history(st.session_state.username, full_input, output, rating, feedback)
                st.success("Feedback submitted!")
        else:
            st.error("Please enter a task or upload a file.")

    st.markdown('<h3>Profile Management</h3>', unsafe_allow_html=True)
    name = st.text_input("Name", value=st.session_state.profile.get('name', ''))
    email = st.text_input("Email", value=st.session_state.profile.get('email', ''))
    if st.button("Update Profile"):
        update_profile(st.session_state.username, name, email)
        st.session_state.profile['name'] = name
        st.session_state.profile['email'] = email
        st.success("Profile updated!")

    st.markdown('<h3>Task History</h3>', unsafe_allow_html=True)
    task_history = get_task_history(st.session_state.username)
    if task_history:
        for i, task in enumerate(task_history):
            with st.expander(f"Task {i+1}: {task['input'][:50]}..."):
                st.write(f"**Input:** {task['input']}")
                st.write(f"**Output:** {task['output']}")
                st.write(f"**Rating:** {task['rating']}/5")
                if task['feedback']:
                    st.write(f"**Feedback:** {task['feedback']}")
    else:
        st.write("No task history yet.")

with tab2:
    st.markdown('<h1 class="fade-in">Staff Panel</h1>', unsafe_allow_html=True)
    st.markdown('<p class="slide-in">👥 Manage tasks and assignments.</p>', unsafe_allow_html=True)

    # Add new task
    st.markdown('<h3 class="bounce">Add New Task</h3>', unsafe_allow_html=True)
    new_task = st.text_input("New Task Description:")
    if st.button("Add Task"):
        if new_task.strip():
            add_staff_task(new_task, st.session_state.username)
            st.success("Task added!")
            st.rerun()
        else:
            st.error("Enter a task description.")

    # Task Assignments
    st.markdown('<h3 class="bounce">Task Assignments</h3>', unsafe_allow_html=True)
    tasks = get_staff_tasks()
    if tasks:
        for task in tasks:
            task_id, task_desc, assigned_by, status = task
            with st.expander(f"Task {task_id}: {task_desc[:50]}..."):
                st.write(f"**Assigned by:** {assigned_by}")
                st.write(f"**Status:** {status}")
                new_status = st.selectbox("Update Status", ["Pending", "In Progress", "Completed"], index=["Pending", "In Progress", "Completed"].index(status), key=f"status_{task_id}")
                if st.button("Update", key=f"update_{task_id}"):
                    update_staff_task_status(task_id, new_status)
                    st.success("Status updated!")
                    st.rerun()
    else:
        st.write("No tasks yet.")

    st.markdown('<h3 class="bounce">User Reports</h3>', unsafe_allow_html=True)
    st.write("View user activity here.")
    # Placeholder for reports

with tab3:
    st.markdown('<h1 class="fade-in">🏢 Professional Admin Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="slide-in">📈 SaaS-style dashboard with KPI cards, project management, progress tracking, and analytics.</p>', unsafe_allow_html=True)

    # KPI Cards with Icons
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("👥 **Total Users**")
        st.metric("", len(get_users()))
    with col2:
        conn = sqlite3.connect('app.db')
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM task_history")
        total_tasks = c.fetchone()[0]
        conn.close()
        st.markdown("✅ **Tasks Executed**")
        st.metric("", total_tasks)
    with col3:
        conn = sqlite3.connect('app.db')
        c = conn.cursor()
        c.execute("SELECT AVG(rating) FROM task_history WHERE rating IS NOT NULL")
        avg_rating = c.fetchone()[0]
        conn.close()
        st.markdown("⭐ **Avg Rating**")
        st.metric("", f"{avg_rating:.1f}" if avg_rating else "N/A")
    with col4:
        st.markdown("📁 **Active Projects**")
        st.metric("", 4)

    st.markdown("---")

    # Project Analytics
    with st.container():
        st.markdown('<h3 class="bounce">📊 Project Analytics</h3>', unsafe_allow_html=True)
        chart_data = {
            "Projects": ["AI Training", "UI Redesign", "DB Opt", "Security"],
            "Completion %": [75, 50, 90, 30]
        }
        st.bar_chart(chart_data, x="Projects", y="Completion %")

    st.markdown("---")

    # Task Management
    with st.container():
        st.markdown('<h3 class="bounce">📋 Task Management</h3>', unsafe_allow_html=True)
        task_data = [
            {"Task": "Review Code", "Assignee": "User1", "Status": "In Progress", "Priority": "High"},
            {"Task": "Generate Report", "Assignee": "Staff1", "Status": "Completed", "Priority": "Medium"},
            {"Task": "Update Docs", "Assignee": "Admin", "Status": "Pending", "Priority": "Low"}
        ]
        st.dataframe(task_data, use_container_width=True)

    st.markdown("---")

    # Project Tracking with Status Labels
    with st.container():
        st.markdown('<h3 class="bounce">🚀 Project Tracking</h3>', unsafe_allow_html=True)
        projects = [
            {"name": "AI Model Training", "progress": 75, "status": "In Progress", "color": "green"},
            {"name": "User Interface Redesign", "progress": 50, "status": "In Progress", "color": "green"},
            {"name": "Database Optimization", "progress": 90, "status": "Nearly Complete", "color": "blue"},
            {"name": "Security Audit", "progress": 30, "status": "Planning", "color": "orange"}
        ]
        for project in projects:
            col_a, col_b, col_c = st.columns([4, 2, 1])
            with col_a:
                st.markdown(f"**{project['name']}** - <span style='color:{project['color']};'>{project['status']}</span>", unsafe_allow_html=True)
                st.progress(project['progress'] / 100)
            with col_b:
                st.write(f"**{project['progress']}%** Complete")
            with col_c:
                if st.button("🔄", key=f"update_{project['name']}"):
                    st.success("Updated!")

    st.markdown("---")

    # User Activity Analytics
    with st.container():
        st.markdown('<h3 class="bounce">📈 User Activity Analytics</h3>', unsafe_allow_html=True)
        activity_data = {
            "Month": ["Jan", "Feb", "Mar", "Apr"],
            "Tasks Completed": [10, 15, 20, 25]
        }
        st.line_chart(activity_data, x="Month", y="Tasks Completed")

st.markdown("---")
st.markdown("**Note:** This is a demo app. AI models may take time to load on first use.")
