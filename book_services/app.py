from flask import Flask, render_template, request, jsonify
import mysql.connector

app = Flask(__name__, template_folder="templates", static_folder="static")

 
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",          
    database="BOOKS_DB"
)
cursor = db.cursor(dictionary=True)


@app.route('/')
def welcome():
    return render_template('welcome.html')


@app.route('/books')
def books():
    q = request.args.get('search', '').strip()
    if q:
        cursor.execute("SELECT * FROM books WHERE title LIKE %s OR author LIKE %s", ('%'+q+'%', '%'+q+'%'))
    else:
        cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()
    return render_template('index.html', books=books, search=q)

@app.route('/api/update_stock/<int:book_id>', methods=['POST'])
def update_stock(book_id):
    data = request.get_json() or {}
    quantity = int(data.get('quantity', 0))

     
    cursor.execute("SELECT stock FROM book WHERE id = %s", (book_id,))
    book = cursor.fetchone()

    if not book or book['stock'] < quantity:
        return jsonify({"error": "Not enough stock!"}), 400
 
    cursor.execute("UPDATE book SET stock = stock - %s WHERE id = %s", (quantity, book_id))
    db.commit()

    if cursor.rowcount == 0:
        return jsonify({"error": "Unable to update stock!"}), 500

    return jsonify({"message": "Stock updated!"}), 200

if __name__ == '__main__':
    app.run(port=5001, debug=True)
