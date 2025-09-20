# app.py
from flask import Flask, render_template, request, redirect, url_for
import psycopg2

app = Flask(__name__)

# --- Database Operations ---

def get_db_connection():
    """Establishes and returns a connection to the PostgreSQL database."""
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
        return conn
    except psycopg2.OperationalError as e:
        print(f"Database connection failed: {e}")
        return None

def get_user_goals(user_id):
    """Fetches all goals for a specific user."""
    conn = get_db_connection()
    if conn is None:
        return []
    cur = conn.cursor()
    cur.execute(
        """
        SELECT g.*, u.first_name, u.last_name
        FROM goals g
        JOIN users u ON g.employee_id = u.user_id
        WHERE g.employee_id = %s OR g.manager_id = %s;
        """,
        (user_id, user_id)
    )
    goals = cur.fetchall()
    cur.close()
    conn.close()
    return goals

# ... (Include other database functions like update_goal_status from previous response) ...

def create_new_goal(employee_id, manager_id, description, due_date):
    """Inserts a new goal into the database."""
    conn = get_db_connection()
    if conn is None:
        return
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO goals (employee_id, manager_id, description, due_date, status)
        VALUES (%s, %s, %s, %s, 'Draft');
        """,
        (employee_id, manager_id, description, due_date)
    )
    conn.commit()
    cur.close()
    conn.close()

# --- Web Routes (Frontend Logic) ---

@app.route('/')
def dashboard():
    """Renders the main dashboard HTML page."""
    user_id = 1  # Example: In a real app, you would get this from a session
    goals = get_user_goals(user_id)
    return render_template('dashboard.html', goals=goals)

@app.route('/create_goal', methods=['GET', 'POST'])
def create_goal_page():
    """Handles goal creation form submission and displays the form HTML page."""
    if request.method == 'POST':
        employee_id = request.form.get('employee_id')
        manager_id = request.form.get('manager_id')
        description = request.form.get('description')
        due_date = request.form.get('due_date')
        
        create_new_goal(employee_id, manager_id, description, due_date)
        return redirect(url_for('dashboard'))
    
    return render_template('create_goal.html')

if __name__ == '__main__':
    app.run(debug=True)
