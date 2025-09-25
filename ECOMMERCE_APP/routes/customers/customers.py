import os
import pandas as pd
from flask import Blueprint, render_template, request, redirect, url_for, flash

customers_app = Blueprint(
    'customers',
    __name__,
    template_folder=os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'templates', 'customers')
)

excel_file = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data_new.xlsx')
sheet_name = 'customers'

def read_customers():
    if not os.path.exists(excel_file):
        return []
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    return df.to_dict(orient='records')

def write_customers(data):
    df = pd.DataFrame(data)
    df.to_excel(excel_file, sheet_name=sheet_name, index=False)

@customers_app.route('/customers')
def list_customers():
    customers = read_customers()
    return render_template('customers/details.html', customers=customers)

@customers_app.route('/customers/add', methods=['GET', 'POST'])
def add_customer():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        customers = read_customers()
        new_id = max([c['id'] for c in customers], default=0) + 1
        customers.append({'id': new_id, 'name': name, 'email': email, 'phone': phone})
        write_customers(customers)
        flash("Customer added successfully!", "success")
        return redirect(url_for('customers.list_customers'))
    return render_template('customers/add.html')
