from flask import Flask, redirect, url_for
from routes.users.users import users_bp
from routes.products.products import products_bp
from routes.orders.orders import orders_bp
import os
import pandas as pd

DATA_FILE = 'data_new.xlsx'

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'replace-with-a-secure-random-key'

app.register_blueprint(users_bp)
app.register_blueprint(products_bp)
app.register_blueprint(orders_bp)

def init_excel_file(path=DATA_FILE):
    if not os.path.exists(path):
        users = pd.DataFrame([
            {'UserID': 1, 'Username':'admin', 'Password':'adminpass', 'Email':'admin@example.com', 'Role':'Admin'},
            {'UserID': 2, 'Username':'seller', 'Password':'sellerpass', 'Email':'seller@example.com', 'Role':'Seller'}
        ], columns=['UserID','Username','Password','Email','Role'])
        products = pd.DataFrame(columns=['ProductID','Name','Price','Stock','SellerID'])
        orders = pd.DataFrame(columns=['OrderID','UserID','ProductID','Quantity','OrderDate'])
        with pd.ExcelWriter(path, engine='openpyxl') as writer:
            users.to_excel(writer, sheet_name='Users', index=False)
            products.to_excel(writer, sheet_name='Products', index=False)
            orders.to_excel(writer, sheet_name='Orders', index=False)
        print(f'Created new Excel DB at {path}')

@app.route('/')
def index():
    return redirect(url_for('users.login'))

if __name__ == '__main__':
    init_excel_file()
    app.run(debug=True)
