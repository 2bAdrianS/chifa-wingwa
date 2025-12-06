import mysql.connector

# Configuración de conexión a XAMPP/MySQL
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # En XAMPP suele estar vacío
    'database': 'db_wingwa'
}

def init_db():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # 1. Limpiar tablas viejas (para empezar de cero)
        cursor.execute("DROP TABLE IF EXISTS T_USUARIO")
        cursor.execute("DROP TABLE IF EXISTS T_INSUMO")

        # 2. Crear Tabla USUARIO
        cursor.execute("""
            CREATE TABLE T_USUARIO (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) NOT NULL,
                password VARCHAR(50) NOT NULL,
                rol VARCHAR(20) DEFAULT 'Admin'
            )
        """)

        # 3. Crear Tabla INSUMO (Coincide con tu diagrama de clases simplificado)
        cursor.execute("""
            CREATE TABLE T_INSUMO (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nombre VARCHAR(100) NOT NULL,
                categoria VARCHAR(50),
                unidad_medida VARCHAR(20),
                stock_actual DECIMAL(10,2) DEFAULT 0,
                stock_minimo DECIMAL(10,2) DEFAULT 0
            )
        """)

        # 4. Insertar Usuario por defecto (Admin)
        cursor.execute("INSERT INTO T_USUARIO (username, password) VALUES (%s, %s)", ('admin', 'admin'))

        # 5. Insertar Insumos de prueba
        insumos_dummy = [
            ('Arroz Costeño', 'Granos', 'kg', 50.0, 10.0),
            ('Pollo Entero', 'Carnes', 'kg', 20.0, 5.0),
            ('Sillao Kikko', 'Salsas', 'lt', 15.0, 2.0),
            ('Huevos', 'Otros', 'unid', 100.0, 20.0),
            ('Aceite Vegetal', 'Liquidos', 'lt', 30.0, 5.0)
        ]
        cursor.executemany("""
            INSERT INTO T_INSUMO (nombre, categoria, unidad_medida, stock_actual, stock_minimo)
            VALUES (%s, %s, %s, %s, %s)
        """, insumos_dummy)

        conn.commit()
        print("✅ Base de datos MySQL configurada correctamente en 'db_wingwa'.")

    except mysql.connector.Error as err:
        print(f"❌ Error: {err}")
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

if __name__ == '__main__':
    init_db()