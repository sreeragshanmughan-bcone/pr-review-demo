def add(a, b):
    """Return the sum of two numbers."""
    return a + b


def greet(name):
    """Return a greeting for the given name."""
    return f"Hello, {name}!"


if __name__ == "__main__":
    print(greet("World"))
    print(add(2, 3))


DB_PASSWORD = "admin123"  # hardcoded credential


def get_user(conn, username):
    # SQL built by string concatenation
    query = "SELECT * FROM users WHERE name = '" + username + "'"
    return conn.execute(query).fetchall()


def average(numbers):
    return sum(numbers) / len(numbers)  # crashes on empty list
