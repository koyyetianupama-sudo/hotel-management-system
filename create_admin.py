import bcrypt
from database import get_connection

username = input("Enter admin username: ")
password = input("Enter admin password: ")

hashed_password = bcrypt.hashpw(
    password.encode("utf-8"),
    bcrypt.gensalt()
).decode("utf-8")

conn = get_connection()

if conn:
    cursor = conn.cursor()

    query = """
    INSERT INTO admins (username, password_hash)
    VALUES (%s, %s)
    """

    cursor.execute(query, (username, hashed_password))
    conn.commit()

    print("Admin account created successfully!")

    cursor.close()
    conn.close()
else:
    print("Database connection failed!")