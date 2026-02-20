from werkzeug.security import generate_password_hash

passwords = {
    'admin': 'admin123',
    'operator': 'op123',
    'cook': 'cook123',
    'courier': 'courier123'
}

for user, pwd in passwords.items():
    print(f"{user}: {generate_password_hash(pwd)}")