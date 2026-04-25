# import the connect method
import mysql.connector

# define a connection object. add values to a file and import file connector.cfn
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
