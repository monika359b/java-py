import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def check_server():
    """Check if server is running before running tests"""
    try:
        response = requests.get(BASE_URL, timeout=2)
        print("✓ Server is running\n")
        return True
    except requests.exceptions.ConnectionError:
        print("✗ Server is not running. Please start it first.\n")
        return False
    except Exception as e:
        print(f"✗ Error connecting to server: {e}\n")
        return False

def safe_json_response(response):
    """Safely parse JSON response"""
    try:
        return response.json()
    except:
        return {"raw_response": response.text, "status_code": response.status_code}

def test_home():
    print("Testing GET /")
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        print(f"Status: {response.status_code}, Response: {response.text}")
        if response.status_code != 200:
            print(f"Headers: {response.headers}\n")
        else:
            print()
    except Exception as e:
        print(f"Error: {e}\n")

def test_db_connection():
    print("Testing GET /test-db")
    try:
        response = requests.get(f"{BASE_URL}/test-db", timeout=5)
        print(f"Status: {response.status_code}, Response: {json.dumps(safe_json_response(response), indent=2)}\n")
    except Exception as e:
        print(f"Error: {e}\n")

def test_add_user():
    print("Testing POST /add-user")
    try:
        data = {"name": "John Doe", "age": 28}
        response = requests.post(f"{BASE_URL}/add-user", json=data, timeout=5)
        print(f"Status: {response.status_code}, Response: {json.dumps(safe_json_response(response), indent=2)}\n")
    except Exception as e:
        print(f"Error: {e}\n")

def test_get_users():
    print("Testing GET /users")
    try:
        response = requests.get(f"{BASE_URL}/users", timeout=5)
        print(f"Status: {response.status_code}, Response: {json.dumps(safe_json_response(response), indent=2)}\n")
    except Exception as e:
        print(f"Error: {e}\n")

def test_register():
    print("Testing POST /register")
    try:
        data = {"email": f"user{int(time.time())}@example.com", "name": "Jane Smith", "age": 25}
        response = requests.post(f"{BASE_URL}/register", json=data, timeout=5)
        print(f"Status: {response.status_code}, Response: {json.dumps(safe_json_response(response), indent=2)}\n")
    except Exception as e:
        print(f"Error: {e}\n")

if __name__ == "__main__":
    print("Starting API tests...\n")
    if check_server():
        test_home()
        test_db_connection()
        test_add_user()
        test_get_users()
        test_register()
        print("All tests completed!")
    else:
        print("Skipping tests - server unavailable")
