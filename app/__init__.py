from flask import Flask

app = Flask(__name__)
app.config['TOKEN_NAME'] = 'Authorization'
app.config['TOKEN_PREFIX'] = 'bearer'
app.config['PUBLIC_PATHS'] = ['/get_available_budget_dates', '/home', '/contacts']
app.config['SECRET_KEY'] = 'e4bue6ub$GV#B*$BEEV454qv32qlo$%BYV&$NBV#%QVB%&#BWm'
app.config['host'] = 'localhost'
app.config['port'] = '3306'
app.config['database'] = 'BudgetApp'
app.config['user'] = 'Jsmith'
app.config['password'] = 'Question1521!'
