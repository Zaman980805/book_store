from flask import Flask, render_template, request
import mysql.connector
import requests
from datetime import datetime

app = Flask(__name__, template_folder="templates", static_folder="static")
 
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",        
    database="ORDER_DB"
)
cursor = db.cursor(dictionary=True)

BOOK_API_BASE = "http://127.0.0.1:5001/api/update_stock/" 

@app.route('/order/<int:book_id>')
def order_page(book_id):
     
    try:
        r = requests.get(BOOK_API_BASE + str(book_id), timeout=3)
    except requests.RequestException as e:
        return f"Error connecting to Book Service: {e}", 500

    if r.status_code != 200:
        return "Book not found in Book Service", 404

    book = r.json()
    return render_template('order.html', book=book)

 
@app.route('/place', methods=['POST'])
def place_order():
    book_id = request.form.get('book_id')
    customer_name = request.form.get('customer_name')
    quantity = int(request.form.get('quantity', '1'))
    price = float(request.form.get('price', '0'))
    total_price = price * quantity
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')


    try:
        update = requests.post(BOOK_API_BASE + str(book_id), json={'quantity': quantity}, timeout=3)
    except requests.RequestException:
        return render_template('order_failed.html', message="Error contacting Book Service.")

    if update.status_code != 200:
        try:
            msg = update.json().get('error', 'Not enough stock.')
        except:
            msg = 'Not enough stock.'
        return render_template('order_failed.html', message=msg)

    cursor.execute(
        "INSERT INTO orders (book_id, customer_name, quantity, total_price, created_at) VALUES (%s, %s, %s, %s, %s)",
        (book_id, customer_name, quantity, total_price, created_at)
    )
    db.commit()

    return render_template('order_success.html', customer_name=customer_name, total_price=total_price)


@app.route('/orders')
def orders_list():
    cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
    orders = cursor.fetchall()
    return render_template('orders_list.html', orders=orders)


if __name__ == '__main__':
    app.run(port=5002, debug=True)
