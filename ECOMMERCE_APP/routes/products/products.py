from flask import Blueprint, render_template, request, redirect, url_for, session, flash
import pandas as pd
import os

DATA_FILE = 'data_new.xlsx'
products_bp = Blueprint('products', __name__, url_prefix='/products')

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

@products_bp.route('/')
def list_products():
    products = read_sheet('Products')
    products_list = products.to_dict(orient='records') if not products.empty else []
    return render_template('products/products.html', products=products_list, user=session.get('user'))

@products_bp.route('/add', methods=['POST'])
def add_product():
    if 'user' not in session or session['user']['Role'] not in ['Seller','Admin']:
        flash('Only sellers and admins can add products', 'error')
        return redirect(url_for('products.list_products'))
    name = request.form.get('name')
    price = float(request.form.get('price', 0))
    stock = int(request.form.get('stock', 0))
    seller_id = session['user']['UserID']
    products = read_sheet('Products')
    new_id = 1 if products.empty else int(products['ProductID'].max()) + 1
    new_row = {'ProductID': new_id, 'Name': name, 'Price': price, 'Stock': stock, 'SellerID': seller_id}
    products = pd.concat([products, pd.DataFrame([new_row])], ignore_index=True) if not products.empty else pd.DataFrame([new_row])
    write_sheet(products, 'Products')
    flash('Product added', 'success')
    return redirect(url_for('products.list_products'))

@products_bp.route('/update/<int:product_id>', methods=['GET','POST'])
def update_product(product_id):
    if 'user' not in session or session['user']['Role'] not in ['Seller','Admin']:
        flash('Access denied', 'error')
        return redirect(url_for('products.list_products'))
    products = read_sheet('Products')
    if products.empty or product_id not in products['ProductID'].tolist():
        flash('Product not found', 'error')
        return redirect(url_for('products.list_products'))
    idx = products.index[products['ProductID'] == product_id][0]
    if request.method == 'POST':
        products.at[idx, 'Name'] = request.form.get('name')
        products.at[idx, 'Price'] = float(request.form.get('price', 0))
        products.at[idx, 'Stock'] = int(request.form.get('stock', 0))
        write_sheet(products, 'Products')
        flash('Product updated', 'success')
        return redirect(url_for('products.list_products'))
    product = products.iloc[idx].to_dict()
    return render_template('products/products.html', product=product, products=products.to_dict(orient='records'), user=session.get('user'))
