from werkzeug.security import generate_password_hash
import psycopg2

DB_NAME = "pizza-service"
DB_USER = "postgres"
DB_PASSWORD = "Passw0rd" 
DB_HOST = "localhost"
DB_PORT = "5432"

new_passwords = {
    'admin': 'admin123',
    'operator': 'op123',
    'cook': 'cook123',
    'courier': 'courier123'
}

conn = psycopg2.connect(
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD,
    host=DB_HOST,
    port=DB_PORT
)
cur = conn.cursor()

for login, plain_password in new_passwords.items():
    hashed = generate_password_hash(plain_password)
    cur.execute(
        'UPDATE "User" SET password = %s WHERE login = %s',  
        (hashed, login)
    )
    print(f"Обновлён пароль для {login}")

conn.commit()
cur.close()
conn.close()
print("Готово!")