from flask import Flask, render_template, redirect, url_for, request, flash
# For managing the login functions
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
# For encrypting the data (security purpose)
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db
from models import User, Task
from swagger.config import init_swagger

app = Flask(__name__)
# Initiating swagger
init_swagger(app)

app.config['SECRET_KEY'] = 'gafs76d5632yugeyut1r2e6ty12ge'
# Database configurations
# /// means relative path to a file in same folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
# This will stop the tracking of all changes made in the models to save resources
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def home():
    return redirect(url_for('login'))


# Registering the user
@app.route('/register', methods= ['GET', 'POST'])
def register():
    """
    Register a new user
    ---
    tags:
      - Authentication
    consumes:
      - multipart/form-data
    parameters:
      - name: username
        in: formData
        type: string
        required: true
      - name: password
        in: formData
        type: string
        required: true
      - name: role
        in: formData
        type: string
        required: false
        default: member
    responses:
      200:
        description: Registration successful or failure message
    """
    if request.method == 'POST':
        # Fetching the data from the form
        username = request.form['username']
        password = generate_password_hash(request.form['password'])
        role = request.form.get('role', 'member')

        # Checking if user already exists
        if User.query.filter_by(username = username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        # Creating new user into db
        new_user = User(username = username, password = password, role = role )
        db.session.add(new_user)
        db.session.commit()
        flash('Registered successfully!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


# Logging in the user
@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    User login
    ---
    tags:
      - Authentication
    consumes:
      - multipart/form-data
    parameters:
      - name: username
        in: formData
        type: string
        required: true
      - name: password
        in: formData
        type: string
        required: true
    responses:
      200:
        description: Login successful or failure
    """
    if request.method == 'POST':
        # Fetching the data from the form
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username = username).first()

        # If the credentials matches
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('admin_dashboard' if user.role == 'admin' else 'dashboard'))
        # If credentials fails
        flash('Invalid credentials', 'danger')
    return render_template('login.html')


# Logging out the User
@app.route('/logout')
@login_required
def logout():
    """
    Logout the current user
    ---
    tags:
      - Authentication
    responses:
      302:
        description: Redirect to login page
    """
    logout_user()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """
    View dashboard for the logged-in user with pagination
    ---
    tags:
      - Dashboard
    parameters:
      - name: my_page
        in: query
        type: integer
        required: false
        default: 1
        description: Page number for "My Tasks" pagination
      - name: shared_page
        in: query
        type: integer
        required: false
        default: 1
        description: Page number for "Shared Tasks" pagination
    responses:
      200:
        description: HTML page of user's dashboard with paginated tasks
    """
    # Get current page from query params (default 1)
    my_page = request.args.get('my_page', 1, type=int)
    shared_page = request.args.get('shared_page', 1, type=int)
    per_page = 5  # Number of tasks per page
    
    my_tasks = Task.query.filter_by(created_by = current_user.id).paginate(page=my_page, per_page=per_page)
    shared_tasks = Task.query.filter_by(shared_with = current_user.id).paginate(page=shared_page, per_page=per_page)
    return render_template(
        'dashboard.html', 
        my_tasks=my_tasks.items, 
        my_tasks_pagination=my_tasks,
        shared_tasks=shared_tasks.items, 
        shared_tasks_pagination=shared_tasks
    )


@app.route('/admin')
@login_required
def admin_dashboard():
    """
    View admin dashboard with pagination
    ---
    tags:
      - Dashboard
    parameters:
      - name: page
        in: query
        type: integer
        required: false
        default: 1
        description: Page number for task pagination in admin view
    responses:
      200:
        description: HTML page of admin dashboard with paginated tasks
    """
    if current_user.role != 'admin':
        flash("Access denied", 'danger')
        return redirect(url_for('dashboard'))
    
    page = request.args.get('page', 1, type=int)
    per_page = 5  # Number of tasks per page

    tasks = Task.query.paginate(page=page, per_page=per_page)
    return render_template('admin_dashboard.html', tasks = tasks.items, pagination=tasks)


# Creating new tasks
@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_task():
    """
    Create a new task
    ---
    tags:
      - Tasks
    consumes:
      - multipart/form-data
    parameters:
      - name: title
        in: formData
        type: string
        required: true
      - name: description
        in: formData
        type: string
        required: true
      - name: shared_with
        in: formData
        type: integer
        required: true
    responses:
      200:
        description: Task creation success
    """
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        shared_with_id = int(request.form['shared_with'])
        new_task =  Task(
            title = title, 
            description = description, 
            created_by = current_user.id, 
            shared_with = shared_with_id
        )

        db.session.add(new_task)
        db.session.commit()

        flash('Task added!', 'success')

    users = User.query.all()
    # users = User.query.filter(User.id != current_user.id).all()
    return render_template('add_task.html', users = users)


# Editing a task
@app.route('/edit/<int:task_id>', methods = ['GET', 'POST'])
@login_required
def edit_task(task_id):
    """
    Edit an existing task
    ---
    tags:
      - Tasks
    consumes:
      - multipart/form-data
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
      - name: title
        in: formData
        type: string
        required: false
      - name: description
        in: formData
        type: string
        required: false
      - name: status
        in: formData
        type: string
        required: false
    responses:
      200:
        description: Task updated successfully
    """
    # If task id does not found
    task = Task.query.get_or_404(task_id)
    # If task was not created by logged in user or user is not admin
    if  current_user.id != task.created_by and current_user.role != 'admin':
        flash("Access denied", "danger")
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        task.title = request.form['title']
        task.description = request.form['description']
        task.status = request.form['status']

        db.session.commit()
        flash('Task  updated', 'success')
        return redirect(url_for('dashboard'))
    return render_template('edit_task.html', task=task)


# Deleting a task
@app.route('/delete/<int:task_id>')
@login_required
def delete_task(task_id):
    """
    Delete a task
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Task deleted successfully
    """
    # If task id does not found
    task = Task.query.get_or_404(task_id)
    # If task was not created by logged in user or user is not admin
    if current_user.id != task.created_by and current_user.role != 'admin':
        flash("Access denied", "danger")
        return redirect(url_for('dashboard'))
    
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted', 'success')
    return redirect(url_for('dashboard'))


# Executing the App
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)