from flask import Flask, render_template, request, send_file, flash, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os
import uuid
from datetime import datetime
 
from aes_utils import encrypt_file, decrypt_file
 
app = Flask(__name__)
 
# ── CONFIG ─────────────────────────────────────────────────
app.secret_key = 'enterprise-secure-fileshare-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///fileshare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
 
# ── FOLDERS (your original 3 folders — kept exactly as you had) ──
UPLOAD_FOLDER    = 'uploads'
ENCRYPTED_FOLDER = 'encrypted_files'
DECRYPTED_FOLDER = 'decrypted_files'
 
os.makedirs(UPLOAD_FOLDER,    exist_ok=True)
os.makedirs(ENCRYPTED_FOLDER, exist_ok=True)
os.makedirs(DECRYPTED_FOLDER, exist_ok=True)
 
# ── EXTENSIONS ──────────────────────────────────────────────
db           = SQLAlchemy(app)
bcrypt       = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please sign in to access this page.'
login_manager.login_message_category = 'warning'
 
 
# ── MODELS ──────────────────────────────────────────────────
class User(UserMixin, db.Model):
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80),  unique=True, nullable=False)
    email         = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    files         = db.relationship('SharedFile', backref='owner', lazy=True)
 
 
class SharedFile(db.Model):
    id             = db.Column(db.Integer, primary_key=True)
    original_name  = db.Column(db.String(200), nullable=False)
    share_token    = db.Column(db.String(36),  unique=True, default=lambda: str(uuid.uuid4()))
    upload_time    = db.Column(db.DateTime,    default=datetime.utcnow)
    owner_id       = db.Column(db.Integer, db.ForeignKey('user.id'))
    max_downloads  = db.Column(db.Integer, default=10)
    download_count = db.Column(db.Integer, default=0)
 
 
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
 
 
# ── AUTH ROUTES ─────────────────────────────────────────────
 
@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))
 
 
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
 
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']
 
        # Check duplicates
        if User.query.filter_by(email=email).first():
            flash('That email is already registered. Please sign in.', 'warning')
            return redirect(url_for('register'))
 
        if User.query.filter_by(username=username).first():
            flash('That username is already taken. Please choose another.', 'warning')
            return redirect(url_for('register'))
 
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'warning')
            return redirect(url_for('register'))
 
        # Hash password — never stored as plaintext
        pw_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        user    = User(username=username, email=email, password_hash=pw_hash)
        db.session.add(user)
        db.session.commit()
 
        flash('Account created successfully! Please sign in. 🎉', 'success')
        return redirect(url_for('login'))
 
    return render_template('register.html')
 
 
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
 
    if request.method == 'POST':
        email    = request.form['email'].strip()
        password = request.form['password']
        user     = User.query.filter_by(email=email).first()
 
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            flash(f'Welcome back, {user.username}! 👋', 'success')
            return redirect(url_for('dashboard'))
 
        flash('Invalid email or password. Please try again.', 'danger')
        return redirect(url_for('login'))
 
    return render_template('login.html')
 
 
@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    flash('You have been signed out securely. Goodbye! 🔒', 'info')
    return redirect(url_for('login'))
 
 
# ── DASHBOARD ────────────────────────────────────────────────
 
@app.route('/dashboard')
@login_required
def dashboard():
    files = SharedFile.query.filter_by(
        owner_id=current_user.id
    ).order_by(SharedFile.upload_time.desc()).all()
    return render_template('dashboard.html', files=files)
 
 
# ── UPLOAD ROUTE (your original logic — kept, just enhanced) ─
 
@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_file():
    if request.method == 'POST':
        file = request.files.get('file')
 
        # No file selected
        if not file or file.filename == '':
            flash('No file selected. Please choose a file to upload.', 'warning')
            return redirect(url_for('upload_file'))
 
        filename = file.filename
 
        # Save original file to uploads/ (your original folder)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
 
        # Encrypt into encrypted_files/ (your original folder)
        encrypted_path = os.path.join(ENCRYPTED_FOLDER, filename + '.enc')
 
        try:
            encrypt_file(filepath, encrypted_path)
        except Exception as e:
            flash(f'Encryption failed: {str(e)}', 'danger')
            return redirect(url_for('upload_file'))
 
        # Save record to database
        shared_file = SharedFile(
            original_name=filename,
            owner_id=current_user.id
        )
        db.session.add(shared_file)
        db.session.commit()
 
        # Return JSON for the upload page JS animation
        from flask import jsonify
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or \
           request.content_type and 'multipart' in request.content_type:
            # Check if AJAX request from upload.html
            accept = request.headers.get('Accept', '')
            if 'application/json' in accept or request.args.get('ajax'):
                return jsonify({
                    'share_url': f'/download/{shared_file.share_token}',
                    'token': shared_file.share_token
                })
 
        flash('Your file has been encrypted and uploaded successfully! 🔐', 'success')
        return redirect(url_for('dashboard'))
 
    return render_template('upload.html')
 
 
# ── DOWNLOAD ROUTE (your original logic — kept, just enhanced)
 
@app.route('/download/<token>')
def download_file(token):
    # Look up the file record
    shared_file = SharedFile.query.filter_by(share_token=token).first_or_404()
 
    # Check download limit
    if shared_file.download_count >= shared_file.max_downloads:
        flash('This download link has expired. Contact the file owner for a new link.', 'danger')
        return render_template('download.html', file=shared_file)
 
    filename       = shared_file.original_name
    encrypted_path = os.path.join(ENCRYPTED_FOLDER, filename + '.enc')
    decrypted_path = os.path.join(DECRYPTED_FOLDER, filename)
 
    # Decrypt (your original decrypt_file function — unchanged)
    try:
        decrypt_file(encrypted_path, decrypted_path)
    except ValueError:
        # EAX mode raises ValueError if file was tampered with
        flash('⚠️ File integrity check failed! The file may have been tampered with.', 'danger')
        return render_template('download.html', file=shared_file)
    except Exception as e:
        flash(f'Decryption failed: {str(e)}', 'danger')
        return render_template('download.html', file=shared_file)
 
    # Update download count
    shared_file.download_count += 1
    db.session.commit()
 
    flash('Decryption completed! Authentication tag verified. File download starting... ✅', 'success')
    return send_file(decrypted_path, as_attachment=True, download_name=filename)
 
 
# ── MY FILES PAGE ─────────────────────────────────────────────
 
@app.route('/my-files')
@login_required
def my_files():
    files = SharedFile.query.filter_by(
        owner_id=current_user.id
    ).order_by(SharedFile.upload_time.desc()).all()
    return render_template('dashboard.html', files=files)
 
 
# ── PROFILE PAGE ──────────────────────────────────────────────
 
@app.route('/profile')
@login_required
def profile():
    return render_template('dashboard.html', files=[])
 
 
# ── INIT DB & RUN ─────────────────────────────────────────────
 
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print("✅ Database ready!")
        print("🔐 Enterprise SecureShare running at http://localhost:5000")
    app.run(debug=True)