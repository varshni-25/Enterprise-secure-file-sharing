from Crypto.Random import get_random_bytes

key = get_random_bytes(16)

with open("secret.key", "wb") as file:
    file.write(key)

print("Secret Key Generated")