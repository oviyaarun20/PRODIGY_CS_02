import sys
import numpy as np
from PIL import Image
import hashlib

# Convert key → numeric seed
def key_to_seed(key):
    hash_bytes = hashlib.sha256(key.encode()).digest()
    return int.from_bytes(hash_bytes[:4], "big")

# ---------------- ENCRYPT ----------------
def encrypt_image(input_file, output_file, key):
    seed = key_to_seed(key)
    np.random.seed(seed)

    img = Image.open(input_file).convert("RGB")
    arr = np.array(img).astype(np.int16)  # FIX overflow

    key_val = seed % 256
    arr_enc = (arr + key_val) % 256

    # Shuffle pixels
    flat = arr_enc.reshape(-1, 3)
    idx = np.arange(len(flat))
    np.random.shuffle(idx)
    shuffled = flat[idx]

    encrypted = shuffled.reshape(arr.shape).astype(np.uint8)
    Image.fromarray(encrypted).save(output_file)
    print("Encrypted:", output_file)

# ---------------- DECRYPT ----------------
def decrypt_image(input_file, output_file, key):
    seed = key_to_seed(key)
    np.random.seed(seed)

    img = Image.open(input_file).convert("RGB")
    arr = np.array(img).astype(np.int16)

    flat = arr.reshape(-1, 3)
    idx = np.arange(len(flat))
    np.random.shuffle(idx)

    # Reverse shuffle
    unshuffled = np.zeros_like(flat)
    unshuffled[idx] = flat
    unshuffled = unshuffled.reshape(arr.shape)

    key_val = seed % 256
    decrypted = (unshuffled - key_val) % 256

    Image.fromarray(decrypted.astype(np.uint8)).save(output_file)
    print("Decrypted:", output_file)

# ---------------- MAIN ----------------
def main():
    if len(sys.argv) != 5:
        print("Usage:")
        print("Encrypt: python image_crypto.py encrypt OIP.jpg encrypted.png mykey")
        print("Decrypt: python image_crypto.py decrypt encrypted.png output.jpg mykey")
        return

    mode = sys.argv[1]
    input_file = sys.argv[2]
    output_file = sys.argv[3]
    key = sys.argv[4]

    if mode == "encrypt":
        encrypt_image(input_file, output_file, key)
    elif mode == "decrypt":
        decrypt_image(input_file, output_file, key)
    else:
        print("Invalid mode")

if __name__ == "__main__":
    main()