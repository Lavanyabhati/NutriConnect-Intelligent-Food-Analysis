"""
Script to generate hashed passwords for streamlit-authenticator config.yaml
Run this to get properly hashed passwords for your users.
"""
import streamlit_authenticator as stauth

# Define your plain text passwords
passwords = {
    "admin": "admin123",
    "user1": "password1",
    "user2": "password2"
}

print("Hashed Passwords for config.yaml:")
print("=" * 60)

for username, password in passwords.items():
    hashed = stauth.Hasher([password]).generate()[0]
    print(f"\n{username}:")
    print(f"  password: {hashed}")
    print(f"  # Plain text: {password}")

print("\n" + "=" * 60)
print("Copy these hashed values into your config.yaml file")
