# 🔐 Enterprise Secure File Sharing System

A secure, web-based file sharing platform built with **Flask** and **AES-256-EAX encryption**, designed to provide enterprise-grade confidentiality, integrity, and access control for sensitive files.

> 🎓 MCA Final Year Project — built to demonstrate practical implementation of cryptography and secure web application design.

---

## 🚀 Features

- 🔒 **AES-256-EAX Encryption** — every uploaded file is encrypted before storage, providing both confidentiality and tamper detection
- 👤 **Secure Authentication** — passwords hashed with **bcrypt**, session management via **Flask-Login**
- 🔗 **Unique Share Tokens** — UUID-based tokens for controlled, shareable download links
- 📊 **Download Limit Control** — configurable maximum downloads per file, link auto-expires after limit
- 💾 **In-Memory Decryption** — decrypted files are never permanently written to disk
- 🛡️ **Tamper Detection** — EAX authentication tag verifies file integrity on every download
- 🎨 **Professional UI** — responsive dark-themed interface built with Bootstrap 5

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3, Flask 3.x |
| **Encryption** | PyCryptodome (AES-256-EAX) |
| **Authentication** | Flask-Login, Flask-Bcrypt |
| **Database** | SQLite + SQLAlchemy ORM |
| **Frontend** | HTML5, Bootstrap 5, Jinja2 |

---

## 🔐 How the Encryption Works

1. A random **256-bit AES key** is stored securely on the server (`secret.key`)
2. On upload, the file is encrypted using **AES-256-EAX mode**, producing:
   - A 16-byte **nonce** (random, unique per file)
   - A 16-byte **authentication tag** (for integrity verification)
   - The **ciphertext** (encrypted file data)
3. These three components are stored together as a `.enc` file
4. On download, the system verifies the authentication tag — if the file was tampered with, decryption fails immediately
5. The original file is decrypted **in memory** and streamed directly to the user — no plaintext ever touches the disk

---

## 📂 Project Structure

```
Enterprise-secure-file-sharing/
├── app.py                # Main Flask application — routes, auth, upload/download logic
├── aes_utils.py           # AES-256-EAX encryption/decryption module
├── generate_key.py        # Generates the AES secret key
├── requirements.txt        # Python dependencies
├── templates/              # HTML templates (Jinja2 + Bootstrap 5)
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── upload.html
│   └── download.html
└── .gitignore
```

---

## ⚙️ Setup & Installation

```bash
# 1. Clone the repository
git clone https://github.com/varshni-25/Enterprise-secure-file-sharing.git
cd Enterprise-secure-file-sharing

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate    # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate your AES secret key
python generate_key.py

# 5. Run the application
python app.py
```

Then open your browser at **http://127.0.0.1:5000**

---

## 🛡️ Security Highlights

| Threat | Mitigation |
|---|---|
| SQL Injection | SQLAlchemy ORM with parameterized queries |
| XSS | Jinja2 auto-escaping of template variables |
| Weak Passwords | bcrypt adaptive hashing with salt |
| File Tampering | AES-EAX authentication tag verification |
| Path Traversal | Werkzeug `secure_filename()` |
| Unauthorized Access | Flask-Login `@login_required` decorators |
| Unlimited Sharing | UUID share tokens with configurable download limits |

---

## 👩‍💻 Author

**Varshni M**
MCA Final Year Project

---

## 📄 License

This project is open-source and available for educational purposes.
