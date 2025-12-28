from cryptography.fernet import Fernet
import os

KEY_FILE = "secret.key"

def generate_key():
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as key_file:
        key_file.write(key)

def load_key():
    if not os.path.exists(KEY_FILE):
        generate_key()
    return open(KEY_FILE, "rb").read()

def encrypt_file(input_path, output_path=None):
    key = load_key()
    fernet = Fernet(key)
    with open(input_path, "rb") as file:
        data = file.read()
    encrypted = fernet.encrypt(data)
    with open(output_path or input_path, "wb") as file:
        file.write(encrypted)

def decrypt_file(input_path):
    key = load_key()
    fernet = Fernet(key)
    with open(input_path, "rb") as file:
        encrypted = file.read()
    return fernet.decrypt(encrypted)

def encrypt_file_content(data: bytes):
    key = load_key()
    fernet = Fernet(key)
    return fernet.encrypt(data)