from flask import Flask, request, g, jsonify
import requests
from connect_to_databases import conn
from google import genai
from markupsafe import escape

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
PUBLIC_PATHS = ['/get_available_budget_dates', '/health,' '/docs']


# Middleware
@app.before_request
def check_authentication():
    if request.path in PUBLIC_PATHS:
        return None
    token = request.headers.get("Authorization")
    if not token:
        return jsonify({'error': 'Missing Authorization header'}), 401
    # Expect format: "Bearer <token>"
    parts = token.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return jsonify({'error': 'Invalid Authorization format'}), 401

    return None


# Query Database to get data
@app.route("/get_available_budget_dates", methods=['GET'])
def get_available_budget_dates():
    cursor = conn.cursor()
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


# Function used with get_stock_data to get the data
def rest_api_call():
    url = "https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol=IBM&interval=5min&outputsize=full&apikey=demo"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        last_refreshed = data["Meta Data"]["3. Last Refreshed"]
        price = data["Time Series (5min)"][last_refreshed]["1. open"]
        return price
    else:
        return None


# Integrating/using Gemini AI
@app.route("/genai", methods=['GET'])
def genai_function():
    # The client gets the API key from the environment variable `GEMINI_API_KEY`.
    client = genai.Client()

    response = client.models.generate_content(
        model="gemini-3-flash-preview", contents="Explain how AI works in a few words"
    )
    return response.text


# Delete a database row or data
@app.route("/deleteRow", methods=['DELETE'])
def delete_row():
    row_to_delete = request.args.get('rowToDelete')
    table_name = request.args.get('tableName')
    cursor = conn.cursor()
    sql = "DELETE FROM %s WHERE id = %s"
    prams = (table_name, row_to_delete)
    cursor.execute(sql, prams)
    conn.commit()
    if conn.rowcount > 0:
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
@app.route("/insert_or_update_data", methods=['get'])
def insert_or_update_data(data):
    posts = request.args.get(data)
    i = 0
    rowToUpdate = 0
    tableData = tableDateOutgoingArray()
    for post in posts:
        validated = validateData(post, 'required')
        if validated:
            match post[i]:
                case 'budgetMonthYear':
                    budgetMonthYear = str(posts[post])
                case 'budgetName':
                    budgetName = str(posts[post])
                case 'user_id':
                    user_id = str(posts[post])
                case 'rowToUpdate':
                    rowToUpdate = str(posts[post])
                case 'NameofOutgoing':
                    tableData['nameofOutgoing'] = str(posts[post])
                    i += 1
                case 'TypeofOutgoing':
                    tableData['typeofOutgoing'] = str(posts[post])
                    i += 1
                case 'FrequencyofOutgoing':
                    tableData['frequencyofOutgoing'] = str(posts[post])
                    i += 1
                case 'AmountofOutgoing':
                    tableData['amountofOutgoing'] = str(posts[post])
                    i += 1
                case 'DueDate':
                    tableData['dueDate'] = str(posts[post])
                    i += 1
                case 'DatePaid':
                    tableData['datePaid'] = str(posts[post])
                    i += 1
            if i % 6 == 0 & i != 0:
                cursor = conn.cursor()
                if rowToUpdate == 0:
                    sql = ("INSERT INTO %s "
                           "("
                           "nameofOutgoing, "
                           "typeofOutgoing, "
                           "frequencyofOutgoing, "
                           "amountofOutgoing, "
                           "dueDate, "
                           "datePaid, "
                           "user_id, "
                           "name, "
                           "budgetMonthYear"
                           ")"
                           "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
                           )
                    val = (
                        tableData['nameofOutgoing'],
                        tableData['typeofOutgoing'],
                        tableData['frequencyofOutgoing'],
                        tableData['amountofOutgoing'],
                        tableData['dueDate'],
                        tableData['datePaid'],
                        user_id,
                        budgetName,
                        budgetMonthYear,
                    )
                else:
                    sql = ("Update %s set "
                           "nameofOutgoing = %s "
                           "typeofOutgoing = %s "
                           "frequencyofOutgoing = %s "
                           "amountofOutgoing = %s "
                           "dueDate = %s "
                           "datePaid = %s "
                           "WHERE id = %s")
                    val = ('outgoing_data_table',
                           tableData['nameofOutgoing'],
                           tableData['typeofOutgoing'],
                           tableData['frequencyofOutgoing'],
                           tableData['amountofOutgoing'],
                           tableData['dueDate'],
                           tableData['datePaid'],
                           rowToUpdate
                           )
                cursor.execute(sql, val)
                conn.commit()
                i = 0
                rowToUpdate = 0
                tableData = tableDateOutgoingArray()
        data = {
            'status': 200,
            'message': 'saveEditOutgoingInfo saved successfully',
        }
        return jsonify(data)


def tableDateOutgoingArray():
    return {

    }


def validateData(posts, required):
    return {

    }


# File handing
# @app.route("/saveProfileImage", methods=['get'])
# def save_profile_image():
    # uploads_dir = profilepictures/;
    # posts = Request->all();
    # profilePicture = (string) posts[profilePicture];
    # tmp_name = time().
    # .. Request->file(profilePicture)->getClientOriginalExtension();
    # Request->file(profilePicture)->storeAs(uploads_dir, tmp_name, azure);
    # DB::table(users)
    # ->where(id, =, Request->user()->id)
    # ->update([profile_picture = > profilePicture]);
    # data = [
    #     message = > Saved profile picture successfully,
    # profile_picture = > tmp_name,
    # ];
    # return response()->json(data);
    # name = request.args.get("name", "save_profile_image")
    # return f"Hello, {escape(name)}!"
