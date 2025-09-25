from flask import Flask, render_template
from routes.users.users import users_app
from routes.customers.customers import customers_app
from routes.products.products import products_app
from routes.orders.orders import orders_app

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Register blueprints
app.register_blueprint(users_app)
app.register_blueprint(customers_app)
app.register_blueprint(products_app)
app.register_blueprint(orders_app)

# Homepage
@app.route("/")
def home():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
