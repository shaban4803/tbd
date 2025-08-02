



def get_connection(
dbname = "BusinesssDevelopmentWarehouse",
use = "postgres",
password = "",
host = "192.168.99.72",
port = "5432",

):
    


    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()