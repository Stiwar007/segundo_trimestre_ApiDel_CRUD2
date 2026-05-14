import MySQLdb


def connect():
    try:
        connection = MySQLdb.connect(
            host="localhost",
            user="root",
            passwd="Cristian606",
            db="users"
        )
        return connection
    except MySQLdb.Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        return None


conn = connect()
cursor: MySQLdb.cursors.Cursor = conn.cursor()
