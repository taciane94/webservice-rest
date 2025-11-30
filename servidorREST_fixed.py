# servidorREST_fixed.py
from flask import Flask, request, jsonify, g
import sqlite3
from functools import wraps

DATABASE = 'database.db'
AUTH_TOKEN = 'meu-token-seguro-123'  # troque para algo seguro em produção

app = Flask(__name__)

# ----------------------
# Database helpers
# ----------------------


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER,
            email TEXT
        );
    ''')
    db.commit()


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

# ----------------------
# Simple token auth decorator
# ----------------------


def require_token(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.headers.get('Authorization', '')
        # expecting: "Bearer <token>"
        if not auth.startswith('Bearer '):
            return jsonify({'message': 'Missing or invalid Authorization header'}), 401
        token = auth.split(' ', 1)[1]
        if token != AUTH_TOKEN:
            return jsonify({'message': 'Invalid token'}), 403
        return f(*args, **kwargs)
    return decorated

# ----------------------
# Routes - RESTful CRUD
# Base path: /api/books
# ----------------------

# Create


@app.route('/api/books', methods=['POST'])
@require_token
def create_book():
    data = request.get_json(force=True)
    # validation: require title and author at minimum
    if not data or 'title' not in data or 'author' not in data:
        return jsonify({'message': 'title and author are required'}), 400
    title = data['title']
    author = data['author']
    year = data.get('year')
    email = data.get('email')
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO books (title, author, year, email) VALUES (?,?,?,?)',
                (title, author, year, email))
    db.commit()
    new_id = cur.lastrowid
    return jsonify({'message': 'Book created', 'id': new_id}), 201

# Read all


@app.route('/api/books', methods=['GET'])
@require_token
def list_books():
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM books')
    rows = cur.fetchall()
    books = [dict(row) for row in rows]
    return jsonify(books), 200

# Read single


@app.route('/api/books/<int:book_id>', methods=['GET'])
@require_token
def get_book(book_id):
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM books WHERE id = ?', (book_id,))
    row = cur.fetchone()
    if not row:
        return jsonify({'message': 'Book not found'}), 404
    return jsonify(dict(row)), 200

# Update


@app.route('/api/books/<int:book_id>', methods=['PUT'])
@require_token
def update_book(book_id):
    data = request.get_json(force=True)
    if not data:
        return jsonify({'message': 'No data provided'}), 400
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM books WHERE id = ?', (book_id,))
    if not cur.fetchone():
        return jsonify({'message': 'Book not found'}), 404
    # build update dynamically
    fields = []
    values = []
    for key in ('title', 'author', 'year', 'email'):
        if key in data:
            fields.append(f"{key} = ?")
            values.append(data[key])
    if not fields:
        return jsonify({'message': 'No updatable fields provided'}), 400
    values.append(book_id)
    sql = f"UPDATE books SET {', '.join(fields)} WHERE id = ?"
    cur.execute(sql, values)
    db.commit()
    return jsonify({'message': 'Book updated'}), 200

# Delete


@app.route('/api/books/<int:book_id>', methods=['DELETE'])
@require_token
def delete_book(book_id):
    db = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM books WHERE id = ?', (book_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({'message': 'Book not found'}), 404
    return jsonify({'message': 'Book deleted'}), 200

# Health check (no auth)


@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'}), 200


# Initialize DB when starting
if __name__ == '__main__':
    with app.app_context():
        init_db()
app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == '__main__':
    # Em produção: usar gunicorn/uwsgi e desabilitar debug
    app.run(host='0.0.0.0', port=5000, debug=True)
