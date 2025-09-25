from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import pandas as pd
from datetime import datetime
import os

DATA_FILE = 'data_new.xlsx'
orders_bp = Blueprint('orders', __name__, url_prefix='/orders')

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

@orders_bp.route('/place/<int:product_id>', methods=['POST'])
def place_order(product_id):
    if 'user' not in session or session['user']['Role'] != 'Customer':
        flash('Only customers can place orders', 'error')
        return redirect(url_for('products.list_products'))
    qty = int(request.form.get('quantity', 1))
    products = read_sheet('Products')
    if products.empty or product_id not in products['ProductID'].tolist():
        flash('Product not found', 'error')
        return redirect(url_for('products.list_products'))
    idx = products.index[products['ProductID'] == product_id][0]
    if int(products.at[idx, 'Stock']) < qty:
        flash('Not enough stock', 'error')
        return redirect(url_for('products.list_products'))
    products.at[idx, 'Stock'] = int(products.at[idx, 'Stock']) - qty
    write_sheet(products, 'Products')

    orders = read_sheet('Orders')
    new_id = 1 if orders.empty else int(orders['OrderID'].max()) + 1
    new_row = {'OrderID': new_id, 'UserID': session['user']['UserID'], 'ProductID': product_id, 'Quantity': qty, 'OrderDate': datetime.now()}
    orders = pd.concat([orders, pd.DataFrame([new_row])], ignore_index=True) if not orders.empty else pd.DataFrame([new_row])
    write_sheet(orders, 'Orders')
    flash('Order placed successfully', 'success')
    return redirect(url_for('products.list_products'))

@orders_bp.route('/history')
def order_history():
    if 'user' not in session:
        return redirect(url_for('users.login'))
    orders = read_sheet('Orders')
    if orders.empty:
        orders_list = []
    else:
        if session['user']['Role'] == 'Customer':
            orders = orders[orders['UserID'] == session['user']['UserID']]
        orders_list = orders.to_dict(orient='records')
    return render_template('orders/orders.html', orders=orders_list, user=session.get('user'))
