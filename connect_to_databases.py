# import the connect method
import mysql.connector

# define a connection object. add values to a file and import file connector.cfn
conn = mysql.connector.connect(
    host='',
    port='',
    database='',
    user='',
    password='!'
)

# verify the connection information
print('The user ' + conn.user + ' is connected to the '
      + conn.database + ' database.')
