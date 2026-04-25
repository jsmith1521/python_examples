# import the connect method
import mysql.connector


def get_connection():
    conn = mysql.connector.connect(
        host='localhost',
        port=3306,
        database='BudgetApp',
        user='Jsmith',
        password='Question1521!'
    )
    # verify the connection information
    print('The user ' + conn.user + ' is connected to the '
          + conn.database + ' database.')
    return conn, conn.cursor()
