"""
Generate Password Hashes for Permanent Test Users
Run this script to generate password hashes for test credentials.
Then update config/insert_test_users.sql with the generated hashes.
"""

from werkzeug.security import generate_password_hash

# Define test credentials
TEST_CREDENTIALS = [
    {
        "uid": "FORN000001",
        "email": "test.admin@kmit.edu.in",
        "password": "Test@1234",
        "full_name": "Test Admin User",
        "department": "Forensics Department",
    },
    {
        "uid": "FORN000002",
        "email": "test.user@kmit.edu.in",
        "password": "Test@5678",
        "full_name": "Test Regular User",
        "department": "Computer Science",
    },
    {
        "uid": "FORN999999",
        "email": "demo@kmit.edu.in",
        "password": "Demo@2024",
        "full_name": "Demo User Account",
        "department": "Demo Department",
    },
]


def main():
    print("=" * 80)
    print(" GENERATING PASSWORD HASHES FOR PERMANENT TEST USERS")
    print("=" * 80)
    print()

    for cred in TEST_CREDENTIALS:
        password_hash = generate_password_hash(cred["password"], method="pbkdf2:sha256")

        print(f"User:     {cred['full_name']}")
        print(f"UID:      {cred['uid']}")
        print(f"Email:    {cred['email']}")
        print(f"Password: {cred['password']}")
        print(f"Hash:     {password_hash}")
        print("-" * 80)
        print()

    print("\n" + "=" * 80)
    print(" CREDENTIALS SUMMARY")
    print("=" * 80)
    print()

    for cred in TEST_CREDENTIALS:
        print(
            f"UID: {cred['uid']:12} | Password: {cred['password']:12} | Email: {cred['email']}"
        )

    print("\n" + "=" * 80)
    print(" Copy the hashes above into config/insert_test_users.sql")
    print("=" * 80)


if __name__ == "__main__":
    main()
