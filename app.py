from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector

# Inicialización de Flask
app = Flask(__name__)
app.secret_key = 'wingwa_secret_key'

# Configuración de Base de Datos (MySQL - XAMPP)
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'db_wingwa'
}

def get_db_connection():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as err:
        print(f"Error de conexión: {err}")
        return None

# --- RUTA 1: LOGIN ---
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        if conn:
            cursor = conn.cursor(dictionary=True)
            # Verificar credenciales en T_USUARIO
            cursor.execute("SELECT * FROM T_USUARIO WHERE username = %s AND password = %s", (username, password))
            user = cursor.fetchone()
            conn.close()
            
            if user:
                session['loggedin'] = True
                session['id_usuario'] = user['id_usuario']
                session['username'] = user['username']
                session['rol'] = user['rol']
                session['nombre_completo'] = user.get('nombre_completo', user['username']) # Fallback si es NULL
                return redirect(url_for('welcome'))
            else:
                return render_template('login.html', error="Credenciales incorrectas.")
        else:
             return render_template('login.html', error="Error conectando a la BD.")

    return render_template('login.html')

# --- RUTA 2: BIENVENIDA ---
@app.route('/welcome')
def welcome():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    return render_template('welcome.html')

# --- RUTA 3: INVENTARIO (TODO EN UNO: LISTAR, AGREGAR, EDITAR) ---
@app.route('/inventario', methods=['GET', 'POST'])
def inventario():
    if 'loggedin' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        return "Error de conexión a la base de datos."
    
    cursor = conn.cursor(dictionary=True)
    edit_insumo = None # Variable para almacenar el insumo que se va a editar
    
    # --- LOGICA POST (AGREGAR O ACTUALIZAR) ---
    if request.method == 'POST':
        # Recoger datos del formulario
        id_insumo = request.form.get('id_insumo') # Si existe, es UPDATE. Si no, INSERT.
        nombre = request.form['nombre']
        categoria = request.form['categoria']
        unidad_medida = request.form['unidad_medida']
        stock_actual = request.form['stock_actual']
        stock_minimo = request.form['stock_minimo']
        
        if id_insumo:
            # ACTUALIZAR (UPDATE)
            query = """
                UPDATE T_INSUMO 
                SET nombre=%s, categoria=%s, unidad_medida=%s, stock_actual=%s, stock_minimo=%s 
                WHERE id_insumo=%s
            """
            cursor.execute(query, (nombre, categoria, unidad_medida, stock_actual, stock_minimo, id_insumo))
            flash(f"Insumo '{nombre}' actualizado correctamente.", 'success')
        else:
            # AGREGAR (INSERT)
            query = """
                INSERT INTO T_INSUMO (nombre, categoria, unidad_medida, stock_actual, stock_minimo) 
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(query, (nombre, categoria, unidad_medida, stock_actual, stock_minimo))
            flash(f"Insumo '{nombre}' agregado correctamente.", 'success')
            
        conn.commit()
        return redirect(url_for('inventario')) # Redirigir para limpiar el formulario (PRG Pattern)

    # --- LOGICA GET (LISTAR Y PREPARAR EDICION) ---
    
    # 1. Verificar si hay solicitud de edición (?edit_id=X)
    edit_id = request.args.get('edit_id')
    if edit_id:
        cursor.execute("SELECT * FROM T_INSUMO WHERE id_insumo = %s", (edit_id,))
        edit_insumo = cursor.fetchone()
    
    # 2. Listar todos los insumos (Puede incluir filtro de búsqueda si se desea)
    q = request.args.get('q')
    if q:
        cursor.execute("SELECT * FROM T_INSUMO WHERE nombre LIKE %s", (f"%{q}%",))
    else:
        cursor.execute("SELECT * FROM T_INSUMO")
        
    insumos = cursor.fetchall()
    conn.close()
    
    return render_template('inventario.html', insumos=insumos, edit_insumo=edit_insumo, q=q)

# --- RUTA 4: ELIMINAR ---
@app.route('/delete/<int:id>')
def delete_insumo(id):
    if 'loggedin' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM T_INSUMO WHERE id_insumo = %s", (id,))
        conn.commit()
        conn.close()
        flash("Insumo eliminado correctamente.", 'success')
        
    return redirect(url_for('inventario'))

# --- RUTA 5: LOGOUT ---
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
