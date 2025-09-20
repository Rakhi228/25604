# app.py
from flask import Flask, render_template, request, redirect, url_for
import psycopg2

app = Flask(__name__)

# Replace with your PostgreSQL connection details
DB_HOST = "localhost"
DB_NAME = "PMS"
DB_USER = "postgres"
DB_PASS = "Rakhi@224"

# --- Database Operations ---

def get_db_connection():
    """Establishes and returns a connection to the PostgreSQL database."""
    conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
    return conn

def get_user_goals(user_id):
    """Fetches all goals for a specific user."""
    conn = get_db_connection()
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

def create_new_goal(employee_id, manager_id, description, due_date):
    """Inserts a new goal into the database."""
    conn = get_db_connection()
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

def update_goal_status(goal_id, status):
    """Updates the status of a goal."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE goals SET status = %s WHERE goal_id = %s;
        """,
        (status, goal_id)
    )
    conn.commit()
    cur.close()
    conn.close()

# --- Web Routes ---

@app.route('/')
def dashboard():
    """Renders the main dashboard showing goals.
       For this example, we assume user ID 1 is logged in."""
    user_id = 1
    goals = get_user_goals(user_id)
    return render_template('dashboard.html', goals=goals)

@app.route('/create_goal', methods=['GET', 'POST'])
def create_goal_page():
    """Handles goal creation form submission and displays the form."""
    if request.method == 'POST':
        employee_id = request.form['employee_id']
        manager_id = request.form['manager_id']
        description = request.form['description']
        due_date = request.form['due_date']
        
        create_new_goal(employee_id, manager_id, description, due_date)
        return redirect(url_for('dashboard'))
    
    return render_template('create_goal.html')

@app.route('/update_status/<int:goal_id>/<string:status>')
def update_status_route(goal_id, status):
    """Endpoint to update a goal's status directly from a link."""
    update_goal_status(goal_id, status)
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
