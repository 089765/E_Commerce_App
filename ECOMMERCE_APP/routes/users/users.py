from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import pandas as pd
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

DATA_FILE = 'data_new.xlsx'
users_bp = Blueprint('users', __name__, url_prefix='/users')

def read_sheet(sheet):
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame()
    try:
        df = pd.read_excel(DATA_FILE, sheet_name=sheet)
    except Exception:
        df = pd.DataFrame()
    return df

def write_sheet(df, sheet):
    with pd.ExcelWriter(DATA_FILE, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
        df.to_excel(writer, sheet_name=sheet, index=False)

@users_bp.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password']
        role = 'Customer'  # open registration only for Customers

        users = read_sheet('Users')
        if not users.empty and username in users['Username'].astype(str).tolist():
            flash('Username already exists', 'error')
            return redirect(url_for('users.register'))

        new_id = 1 if users.empty else int(users['UserID'].max()) + 1
        hashed = generate_password_hash(password)
        new_row = {'UserID': new_id, 'Username': username, 'Password': hashed, 'Email': email, 'Role': role}
        users = pd.concat([users, pd.DataFrame([new_row])], ignore_index=True) if not users.empty else pd.DataFrame([new_row])
        write_sheet(users, 'Users')
        flash('Registration successful. Please login.', 'success')
        return redirect(url_for('users.login'))

    return render_template('users/register.html')

@users_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        users = read_sheet('Users')
        if users.empty:
            flash('No users found. Please register or ask admin to create accounts.', 'error')
            return redirect(url_for('users.login'))
        user_row = users[users['Username'] == username]
        if user_row.empty:
            flash('Invalid username or password', 'error')
            return redirect(url_for('users.login'))
        user = user_row.iloc[0]
        stored_pw = user['Password']
        # allow both hashed and plaintext default passwords for demo
        valid = False
        try:
            if check_password_hash(str(stored_pw), password):
                valid = True
        except Exception:
            valid = False
        if not valid:
            if str(stored_pw) == password:
                valid = True

        if valid:
            session['user'] = {'UserID': int(user['UserID']), 'Username': user['Username'], 'Role': user['Role']}
            flash('Logged in successfully', 'success')
            return redirect(url_for('users.dashboard'))
        else:
            flash('Invalid username or password', 'error')
            return redirect(url_for('users.login'))

    return render_template('users/login.html')

@users_bp.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('users.login'))
    user = session.get('user')
    # For admin view to list users, products etc, templates can render based on query args or context
    return render_template('users/dashboard.html', user=user)

@users_bp.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out', 'info')
    return redirect(url_for('users.login'))

@users_bp.route('/admin/users')
def admin_users():
    if 'user' not in session or session['user']['Role'] != 'Admin':
        flash('Access denied', 'error')
        return redirect(url_for('users.login'))
    users = read_sheet('Users')
    users_list = users.to_dict(orient='records') if not users.empty else []
    return render_template('users/dashboard.html', user=session.get('user'), admin_view='users', users=users_list)
