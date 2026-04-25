# import the connect method
import mysql.connector


def get_connection():
    conn = mysql.connector.connect(
        host='',
        port=,
        database='',
        user='',
        password=''
    )
    # verify the connection information
    print('The user ' + conn.user + ' is connected to the '
          + conn.database + ' database.')
    return conn, conn.cursor()
