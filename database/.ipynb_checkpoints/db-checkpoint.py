import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = "JOSEPHRAJ143@",
        database = "smart_expense_tracker_project"
     )
    return connection    