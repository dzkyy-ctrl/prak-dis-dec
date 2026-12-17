import hashlib

for text in ["UTDI", "Fakultas Teknologi Informasi"]:
    hex_dig = hashlib.sha256(text.encode("utf-8")).hexdigest()
    print(f"{text}\nSHA-256 Hash: {hex_dig}")
