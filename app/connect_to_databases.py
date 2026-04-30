# import the connect method
import mysql.connector
from app import app


def get_connection():
    conn = mysql.connector.connect(
        host=app.config['host'],
        port=app.config['port'],
        database=app.config['database'],
        user=app.config['user'],
        password=app.config['password']
    )
    # verify the connection information
    print('The user ' + conn.user + ' is connected to the '
          + conn.database + ' database.')
    return conn, conn.cursor()
