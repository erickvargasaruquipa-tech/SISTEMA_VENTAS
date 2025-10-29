from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
import sqlite3, os
from werkzeug.utils import secure_filename
from datetime import datetime

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'img')
DB_PATH = os.path.join(BASE_DIR, 'database.db')

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = 'dev_secret_key'  # change in production

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute('''
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        precio REAL NOT NULL,
        stock INTEGER NOT NULL,
        categoria TEXT,
        imagen TEXT
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS clientes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        email TEXT,
        telefono TEXT
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_cliente INTEGER,
        fecha TEXT,
        total REAL,
        FOREIGN KEY(id_cliente) REFERENCES clientes(id)
    );
    ''')
    cur.execute('''
    CREATE TABLE IF NOT EXISTS detalle_venta (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        id_venta INTEGER,
        id_producto INTEGER,
        cantidad INTEGER,
        subtotal REAL,
        FOREIGN KEY(id_venta) REFERENCES ventas(id),
        FOREIGN KEY(id_producto) REFERENCES productos(id)
    );
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = get_db()
    productos = conn.execute("SELECT * FROM productos").fetchall()
    clientes = conn.execute("SELECT * FROM clientes").fetchall()
    conn.close()
    return render_template('index.html', productos=productos, clientes=clientes)

@app.route('/productos')
def productos():
    conn = get_db()
    productos = conn.execute("SELECT * FROM productos").fetchall()
    conn.close()
    return render_template('productos.html', productos=productos)

@app.route('/producto/nuevo', methods=['GET','POST'])
def producto_nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        precio = float(request.form['precio'] or 0)
        stock = int(request.form['stock'] or 0)
        categoria = request.form.get('categoria','')
        imagen = None
        file = request.files.get('imagen')
        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            imagen = filename
        conn = get_db()
        conn.execute("INSERT INTO productos (nombre, precio, stock, categoria, imagen) VALUES (?,?,?,?,?)",
                     (nombre, precio, stock, categoria, imagen))
        conn.commit()
        conn.close()
        flash('Producto creado', 'success')
        return redirect(url_for('productos'))
    return render_template('producto_form.html', producto=None)

@app.route('/producto/<int:id>')
def producto_detalle(id):
    conn = get_db()
    producto = conn.execute("SELECT * FROM productos WHERE id=?", (id,)).fetchone()
    conn.close()
    if not producto:
        flash('Producto no encontrado', 'danger')
        return redirect(url_for('productos'))
    return render_template('producto_detalle.html', producto=producto)

@app.route('/producto/editar/<int:id>', methods=['GET','POST'])
def producto_editar(id):
    conn = get_db()
    producto = conn.execute("SELECT * FROM productos WHERE id=?", (id,)).fetchone()
    if not producto:
        conn.close()
        flash('Producto no encontrado', 'danger')
        return redirect(url_for('productos'))
    if request.method == 'POST':
        nombre = request.form['nombre']
        precio = float(request.form['precio'] or 0)
        stock = int(request.form['stock'] or 0)
        categoria = request.form.get('categoria','')
        imagen = producto['imagen']
        file = request.files.get('imagen')
        if file and file.filename:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            imagen = filename
        conn.execute("UPDATE productos SET nombre=?, precio=?, stock=?, categoria=?, imagen=? WHERE id=?",
                     (nombre, precio, stock, categoria, imagen, id))
        conn.commit()
        conn.close()
        flash('Producto actualizado', 'success')
        return redirect(url_for('producto_detalle', id=id))
    conn.close()
    return render_template('producto_form.html', producto=producto)

@app.route('/producto/eliminar/<int:id>', methods=['POST'])
def producto_eliminar(id):
    conn = get_db()
    producto = conn.execute("SELECT * FROM productos WHERE id=?", (id,)).fetchone()
    if producto and producto['imagen']:
        try:
            os.remove(os.path.join(app.config['UPLOAD_FOLDER'], producto['imagen']))
        except:
            pass
    conn.execute("DELETE FROM productos WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash('Producto eliminado', 'success')
    return redirect(url_for('productos'))

@app.route('/clientes')
def clientes():
    conn = get_db()
    clientes = conn.execute("SELECT * FROM clientes").fetchall()
    conn.close()
    return render_template('clientes.html', clientes=clientes)

@app.route('/cliente/nuevo', methods=['GET','POST'])
def cliente_nuevo():
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form.get('email','')
        telefono = request.form.get('telefono','')
        conn = get_db()
        conn.execute("INSERT INTO clientes (nombre, email, telefono) VALUES (?,?,?)",
                     (nombre, email, telefono))
        conn.commit()
        conn.close()
        flash('Cliente creado', 'success')
        return redirect(url_for('clientes'))
    return render_template('cliente_form.html', cliente=None)

@app.route('/cliente/editar/<int:id>', methods=['GET','POST'])
def cliente_editar(id):
    conn = get_db()
    cliente = conn.execute("SELECT * FROM clientes WHERE id=?", (id,)).fetchone()
    if not cliente:
        conn.close()
        flash('Cliente no encontrado', 'danger')
        return redirect(url_for('clientes'))
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form.get('email','')
        telefono = request.form.get('telefono','')
        conn.execute("UPDATE clientes SET nombre=?, email=?, telefono=? WHERE id=?",
                     (nombre, email, telefono, id))
        conn.commit()
        conn.close()
        flash('Cliente actualizado', 'success')
        return redirect(url_for('clientes'))
    conn.close()
    return render_template('cliente_form.html', cliente=cliente)

@app.route('/cliente/eliminar/<int:id>', methods=['POST'])
def cliente_eliminar(id):
    conn = get_db()
    conn.execute("DELETE FROM clientes WHERE id=?", (id,))
    conn.commit()
    conn.close()
    flash('Cliente eliminado', 'success')
    return redirect(url_for('clientes'))

@app.route('/ventas')
def ventas():
    conn = get_db()
    ventas = conn.execute("SELECT v.id, v.fecha, v.total, c.nombre as cliente FROM ventas v LEFT JOIN clientes c ON v.id_cliente=c.id ORDER BY fecha DESC").fetchall()
    conn.close()
    return render_template('ventas.html', ventas=ventas)

@app.route('/venta/nuevo', methods=['GET','POST'])
def venta_nuevo():
    conn = get_db()
    productos = conn.execute("SELECT * FROM productos WHERE stock>0").fetchall()
    clientes = conn.execute("SELECT * FROM clientes").fetchall()
    if request.method == 'POST':
        id_cliente = request.form.get('id_cliente')
        fecha = datetime.now().isoformat(timespec='seconds')
        productos_ids = request.form.getlist('producto_id')
        cantidades = request.form.getlist('cantidad')
        if not productos_ids:
            flash('Agrega al menos un producto', 'danger')
            return redirect(url_for('venta_nuevo'))
        total = 0
        detalles = []
        for pid, cant in zip(productos_ids, cantidades):
            if not pid or not cant:
                continue
            pid_i = int(pid)
            cant_i = int(cant)
            prod = conn.execute("SELECT * FROM productos WHERE id=?", (pid_i,)).fetchone()
            if not prod:
                continue
            subtotal = prod['precio'] * cant_i
            total += subtotal
            detalles.append((pid_i, cant_i, subtotal))
        cur = conn.cursor()
        cur.execute("INSERT INTO ventas (id_cliente, fecha, total) VALUES (?,?,?)", (id_cliente or None, fecha, total))
        id_venta = cur.lastrowid
        for (pid_i, cant_i, subtotal) in detalles:
            cur.execute("INSERT INTO detalle_venta (id_venta, id_producto, cantidad, subtotal) VALUES (?,?,?,?)",
                        (id_venta, pid_i, cant_i, subtotal))
            cur.execute("UPDATE productos SET stock = stock - ? WHERE id=?", (cant_i, pid_i))
        conn.commit()
        conn.close()
        flash('Venta registrada', 'success')
        return redirect(url_for('ventas'))
    conn.close()
    return render_template('venta_form.html', productos=productos, clientes=clientes)

@app.route('/reportes')
def reportes():
    conn = get_db()
    ventas_dia = conn.execute("""
        SELECT date(fecha) as dia, SUM(total) as total_dia, COUNT(*) as ventas
        FROM ventas GROUP BY date(fecha) ORDER BY dia DESC
    """).fetchall()
    ventas_cliente = conn.execute("""
        SELECT c.id, c.nombre, SUM(v.total) as total_cliente, COUNT(v.id) as ventas
        FROM clientes c LEFT JOIN ventas v ON c.id = v.id_cliente
        GROUP BY c.id ORDER BY total_cliente DESC
    """).fetchall()
    conn.close()
    return render_template('reportes.html', ventas_dia=ventas_dia, ventas_cliente=ventas_cliente)

@app.route('/static/img/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0')
