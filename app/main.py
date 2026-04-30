from flask import request, jsonify
import requests
from app.connect_to_databases import get_connection
from app import app
from validator import validate

conn, cursor = get_connection()


# Middleware for urls. Here, I am checking to see if an 'Authorization' token was passed with the url request.
@app.before_request
def check_authentication():
    if request.path in app.config['PUBLIC_PATHS']:
        return None
    token = request.headers.get(app.config['TOKEN_NAME'])
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401
    # Expect format: "test_key_prefix_here <token>"
    parts = token.split()
    if len(parts) != 2 or parts[0].lower() != app.config['TOKEN_PREFIX']:
        return jsonify({'error': 'Invalid Authorization format'}), 401

    return None


# Query Database to get data. The database is local
@app.route("/get_available_budget_dates", methods=['GET'])
def get_available_budget_dates():
    cursor.execute(
        "SELECT distinct name, budgetMonthYear FROM incoming_data_table where user_id = %s Order By budgetMonthYear",
        [1])
    result = cursor.fetchall()
    if not result:
        data = {
            'status': 422,
            'message': 'budget name not found'
        }
        return data, 422
    data = {
        'status': 200,
        'data': result
    }
    return data


# API call to an url and parse the data
@app.route("/get_stock_data", methods=['GET'])
def get_stock_data():
    price = rest_api_call()
    symbol = "IBM"
    if price is not None:
        return f"{symbol}: {price}"
    else:
        return "Failed to retrieve data."


# Function used with get_stock_data to get the data from a random open endpoint
def rest_api_call():
    url = ("https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol=IBM&interval=5min&outputsize=full"
           "&apikey=demo")
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        last_refreshed = data["Meta Data"]["3. Last Refreshed"]
        price = data["Time Series (5min)"][last_refreshed]["1. open"]
        return price
    else:
        return None


# Delete a database row or data
@app.route("/deleteRow", methods=['DELETE'])
def delete_row():
    # row_to_delete = request.args.get('rowToDelete')
    sql = """DELETE FROM outgoing_data_table WHERE id = %s"""
    cursor.execute(sql, [request.args.get('rowToDelete')])
    conn.commit()
    if cursor.rowcount > 0:
        data = {
            'status': 200,
            'message': 'Row deleted successfully',
        }
        return jsonify(data)
    data = {
        'status': 500,
        'message': 'There was an error deleting the row',
    }
    return jsonify(data)


# Insert into a database
@app.route("/insert_or_update_data", methods=['POST'])
def insert_or_update_data():
    posts = request.get_json()
    if not posts:
        return 'no data passed to insert'
    i = 0
    tableData = table_date_outgoing_array()
    for post in posts:
        # print(post)
        validated = validate_data(posts[post], post, 'required')
        if validated:
            match post:
                case 'budgetMonthYear':
                    tableData['budgetMonthYear'] = posts[post]
                case 'budgetName':
                    tableData['budgetName'] = posts[post]
                case 'user_id':
                    tableData['user_id'] = posts[post]
                case 'rowToUpdate':
                    tableData['rowToUpdate'] = posts[post]
                case 'NameofOutgoing':
                    tableData['nameofOutgoing'] = posts[post]
                    i += 1
                case 'TypeofOutgoing':
                    tableData['typeofOutgoing'] = posts[post]
                    i += 1
                case 'FrequencyofOutgoing':
                    tableData['frequencyofOutgoing'] = posts[post]
                    i += 1
                case 'AmountofOutgoing':
                    tableData['amountofOutgoing'] = posts[post]
                    i += 1
                case 'DueDate':
                    tableData['dueDate'] = posts[post]
                    i += 1
                case 'DatePaid':
                    tableData['datePaid'] = posts[post]
                    i += 1
            if i % 6 == 0 and i != 0:
                # return tableData
                if tableData['rowToUpdate'] == '':
                    sql = ("INSERT INTO outgoing_data_table ("
                           "nameofOutgoing, "
                           "typeofOutgoing, "
                           "frequencyofOutgoing, "
                           "amountofOutgoing, "
                           "dueDate, "
                           "datePaid, "
                           "user_id, "
                           "name, "
                           "budgetMonthYear"
                           ") "
                           "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
                           )
                    val = (
                        tableData['nameofOutgoing'],
                        tableData['typeofOutgoing'],
                        tableData['frequencyofOutgoing'],
                        tableData['amountofOutgoing'],
                        tableData['dueDate'],
                        tableData['datePaid'],
                        tableData['user_id'],
                        tableData['budgetName'],
                        tableData['budgetMonthYear'],
                    )
                else:
                    sql = ("UPDATE outgoing_data_table SET "
                           "nameofOutgoing = %s, "
                           "typeofOutgoing = %s, "
                           "frequencyofOutgoing = %s, "
                           "amountofOutgoing = %s, "
                           "dueDate = %s, "
                           "datePaid = %s "
                           "WHERE id = %s")
                    val = (
                        tableData['nameofOutgoing'],
                        tableData['typeofOutgoing'],
                        tableData['frequencyofOutgoing'],
                        tableData['amountofOutgoing'],
                        tableData['dueDate'],
                        tableData['datePaid'],
                        tableData['rowToUpdate']
                    )
                cursor.execute(sql, val)
                conn.commit()
                app.i = 0
                app.tableData = table_date_outgoing_array()
        else:
            return "Value not validated"

    data = {
        'status': 200,
        'message': 'passed info saved successfully',
    }
    return jsonify(data)


# Function used to insert data into a database
def table_date_outgoing_array():
    return {
        'outgoing_data_table': 'outgoing_data_table',
        'nameofOutgoing': '',
        'typeofOutgoing': '',
        'frequencyofOutgoing': '',
        'amountofOutgoing': '',
        'dueDate': '',
        'datePaid': '',
        'user_id': '',
        'rowToUpdate': '',
        'budgetName': '',
        'budgetMonthYear': '',
    }


# Validate user input. accepts the key, value and rule to check.
def validate_data(value, key, rule):
    rules = {key: rule, }
    return [validate({key: value}, rules)]
