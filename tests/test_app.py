import pytest
from unittest.mock import patch
from app import app, db, User, Task

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    with app.app_context():
        db.create_all()
        yield app.test_client()
        db.drop_all()

def create_user(username, role='member'):
    user = User(username=username, password='hashed', role=role)
    db.session.add(user)
    db.session.commit()
    return user

def test_dashboard_pagination(client):
    member = create_user('member', role='member')

    # Create 12 tasks for pagination
    for i in range(12):
        task = Task(title=f'Task {i}', description='desc', created_by=member.id, shared_with=member.id)
        db.session.add(task)
    db.session.commit()

    with patch('flask_login.utils._get_user', return_value=member):
        # Page 1
        resp = client.get('/dashboard?my_page=1&shared_page=1')
        assert resp.status_code == 200
        assert b'Task 0' in resp.data

        # Page 2
        resp = client.get('/dashboard?my_page=2&shared_page=1')
        assert resp.status_code == 200

def test_admin_dashboard_pagination(client):
    admin = create_user('admin', role='admin')

    for i in range(12):
        task = Task(title=f'Admin Task {i}', description='desc', created_by=admin.id, shared_with=admin.id)
        db.session.add(task)
    db.session.commit()

    with patch('flask_login.utils._get_user', return_value=admin):
        resp = client.get('/admin?page=1')
        assert resp.status_code == 200
        assert b'Admin Task 0' in resp.data

        resp = client.get('/admin?page=3')
        assert resp.status_code == 200

def test_admin_access_denied_for_non_admin(client):
    member = create_user('member', role='member')

    with patch('flask_login.utils._get_user', return_value=member):
        resp = client.get('/admin', follow_redirects=True)
        assert b'Access denied' in resp.data

def test_add_edit_delete_task(client):
    member = create_user('member', role='member')
    other_user = create_user('shared', role='member')

    with patch('flask_login.utils._get_user', return_value=member):
        # Add task
        resp = client.post('/add', data={
            'title': 'My Task',
            'description': 'Task description',
            'shared_with': other_user.id
        }, follow_redirects=True)
        assert b'Task added!' in resp.data

        task = Task.query.first()

        # Edit task
        resp = client.post(f'/edit/{task.id}', data={
            'title': 'Updated Task',
            'description': 'Updated description',
            'status': 'Completed'
        }, follow_redirects=True)
        assert b'Task  updated' in resp.data

        # Delete task
        resp = client.get(f'/delete/{task.id}', follow_redirects=True)
        assert b'Task deleted' in resp.data
