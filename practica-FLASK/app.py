from flask import Flask, jsonify, render_template
from flask_mysqldb import MySQL

app = Flask(__name__)

# conexion a la base de datos tiendadb en mysql
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'tienda_db'

mysql = MySQL(app)

# 🔧 CORRECCIÓN: dejamos solo UNA ruta '/'
@app.route('/')
def inicio():
    return render_template("index.html")


# 🔧 NUEVO: endpoint para probar conexión a la BD
@app.route('/testdb')
def test():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT 1")
    return "conexion exitosa a la base de datos"


@app.route('/productos_categoria', methods=['GET'])
def productos_por_categoria():
    cursor = mysql.connection.cursor()
    sql = """select p.id, p.nombre, p.precio, p.stock, c.nombre 
             from producto p 
             join categoria c on p.categoria_id = c.id"""
    cursor.execute(sql)
    data = cursor.fetchall()

    productos = []
    for fila in data:
        productos.append({
            "id": fila[0],
            "nombre": fila[1],
            "precio": fila[2],
            "stock": fila[3],
            "categoria": fila[4]
        })

    cursor.close()
    return jsonify(productos)


@app.route('/prod/cate/<int:id>', methods=['GET'])
def productos_categoria_id(id):
    cursor = mysql.connection.cursor()

    sql = """select p.id, p.nombre, p.precio, p.stock, c.nombre 
             from producto p 
             join categoria c on p.categoria_id = c.id 
             where c.id = %s"""

    cursor.execute(sql, (id,))
    data = cursor.fetchall()

    productos = []
    for fila in data:
        productos.append({
            "id": fila[0],
            "nombre": fila[1],
            "precio": fila[2],
            "stock": fila[3],
            "categoria": fila[4]
        })

    cursor.close()
    return jsonify(productos)


@app.route('/categoria', methods=['GET'])
def listar_categorias():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre FROM categoria")
    data = cursor.fetchall()

    categorias = []
    for fila in data:
        categorias.append({
            "id": fila[0],
            "nombre": fila[1]
        })

    cursor.close()
    return jsonify(categorias)


@app.route('/productos', methods=['GET'])
def listar_productos():
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre, precio, stock FROM producto")
    data = cursor.fetchall()

    productos = []
    for fila in data:
        productos.append({
            "id": fila[0],
            "nombre": fila[1],
            "precio": fila[2],
            "stock": fila[3]
        })

    cursor.close()
    return jsonify(productos)


@app.route('/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre, precio FROM producto WHERE id = %s", (id,))
    data = cursor.fetchone()
    cursor.close()

    if data:
        return jsonify({
            "id": data[0],
            "nombre": data[1],
            "precio": data[2]
        })

    return jsonify({"error": "Producto no encontrado"}), 404


#   PRODUCTO MÁS CARO

@app.route('/productos/mas-caro', methods=['GET'])
def producto_mas_caro():
    cursor = mysql.connection.cursor()

    sql = "SELECT id, nombre, precio, stock FROM producto ORDER BY precio DESC LIMIT 1"
    cursor.execute(sql)

    data = cursor.fetchone()
    cursor.close()

    if data:
        return jsonify({
            "id": data[0],
            "nombre": data[1],
            "precio": data[2],
            "stock": data[3]
        })

    return jsonify({"mensaje": "No hay productos"})

#  PRODUCTOS CON POCO STOCK

@app.route('/productos/poco-stock', methods=['GET'])
def productos_poco_stock():
    cursor = mysql.connection.cursor()

    # 🔥 Filtra productos con stock menor a 10
    sql = "SELECT id, nombre, precio, stock FROM producto WHERE stock < 10"
    cursor.execute(sql)

    data = cursor.fetchall()
    productos = []

    for fila in data:
        productos.append({
            "id": fila[0],
            "nombre": fila[1],
            "precio": fila[2],
            "stock": fila[3]
        })

    cursor.close()
    return jsonify(productos)


#  CANTIDAD DE PRODUCTOS POR CATEGORÍA

@app.route('/categorias/cantidad-productos', methods=['GET'])
def cantidad_productos_categoria():
    cursor = mysql.connection.cursor()

    # 🔥 COUNT + GROUP BY para contar productos por categoría
    sql = """
        SELECT c.nombre, COUNT(p.id)
        FROM categoria c
        LEFT JOIN producto p ON p.categoria_id = c.id
        GROUP BY c.id, c.nombre
    """
    cursor.execute(sql)

    data = cursor.fetchall()
    resultado = []

    for fila in data:
        resultado.append({
            "categoria": fila[0],
            "cantidad_productos": fila[1]
        })

    cursor.close()
    return jsonify(resultado)


if __name__ == "__main__":
    app.run(debug=True)