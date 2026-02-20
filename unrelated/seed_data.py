import requests
import json
from faker import Faker

BASE_URL = "http://localhost:5000"
fake = Faker()

def register_fake_user():
    """Register a single fake user"""
    email = fake.email()
    name = fake.name()
    age = fake.random_int(min=18, max=80)
    
    data = {
        "email": email,
        "name": name,
        "age": age
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register", json=data, timeout=5)
        if response.status_code == 200:
            print(f"✓ Registered: {name} ({email}) - Age: {age}")
            return True
        else:
            print(f"✗ Failed to register {name}: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def add_fake_user():
    """Add a single fake user to users table"""
    name = fake.name()
    age = fake.random_int(min=18, max=80)
    
    data = {
        "name": name,
        "age": age
    }
    
    try:
        response = requests.post(f"{BASE_URL}/add-user", json=data, timeout=5)
        if response.status_code == 200:
            print(f"✓ Added user: {name} - Age: {age}")
            return True
        else:
            print(f"✗ Failed to add {name}: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    print("Seeding fake data...\n")
    
    # Register 5 fake users
    print("Registering 5 users to 'registered' table:")
    for i in range(5):
        register_fake_user()
    
    print("\nAdding 5 users to 'users' table:")
    for i in range(5):
        add_fake_user()
    
    print("\nSeeding completed!")
