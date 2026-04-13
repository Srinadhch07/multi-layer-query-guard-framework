from cryptography.fernet import Fernet
import aiofiles
import base64
import os


KEY_FILE = "encryption.key"

def get_encryption_key():
    if not os.path.exists(KEY_FILE):
        key = Fernet.generate_key()
        with open(KEY_FILE, "wb") as f:
            f.write(key)
    else:
        with open(KEY_FILE, "rb") as f:
            key = f.read()
    return key

cipher = Fernet(get_encryption_key())

async def encrypt_file(file, encrypted_path: str):
    content = await file.read()
    encrypted_data = cipher.encrypt(content)
    async with aiofiles.open(encrypted_path, "wb") as f:
        await f.write(encrypted_data)
    return encrypted_path

async def decrypt_file(encrypted_path: str):
    async with aiofiles.open(encrypted_path, "rb") as f:
        encrypted_data = await f.read()
    decrypted_data = cipher.decrypt(encrypted_data)
    return decrypted_data
