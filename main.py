from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import hashlib
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash, check_password_hash
import random
import string
import base64

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "dev_secret_key_voting_2025")

# Database Configuration (MySQL - XAMPP)
# Update these credentials based on your XAMPP MySQL setup
MYSQL_USER = os.environ.get("MYSQL_USER", "root")
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD", "")  # Leave empty if no password
MYSQL_HOST = os.environ.get("MYSQL_HOST", "localhost")
MYSQL_PORT = os.environ.get("MYSQL_PORT", "3306")
MYSQL_DB = os.environ.get("MYSQL_DB", "secure_vote_chain")

app.config['SQLALCHEMY_DATABASE_URI'] = f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# === Models ===

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=True)
    name = db.Column(db.String(100), nullable=False)  # First name
    full_name = db.Column(db.String(200), nullable=False)  # Full name
    address = db.Column(db.Text, nullable=False)
    aadhar = db.Column(db.String(12), unique=True, nullable=False)  # 12-digit Aadhar
    dob = db.Column(db.Date, nullable=False)  # Date of birth
    face_data = db.Column(db.Text, nullable=True)  # Base64 encoded face image
    certificate_number = db.Column(db.String(100), nullable=True)  # Graduation certificate number
    certificate_image = db.Column(db.Text, nullable=True)  # Base64 encoded certificate image
    role = db.Column(db.String(20), default='user')
    has_voted = db.Column(db.Boolean, default=False)
    last_voted_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Party(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    candidate_name = db.Column(db.String(200))
    symbol_url = db.Column(db.String(300))
    image_url = db.Column(db.String(200))
    vote_count = db.Column(db.Integer, default=0)

class Vote(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    party_id = db.Column(db.Integer, db.ForeignKey('party.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    previous_hash = db.Column(db.String(64), nullable=False)
    block_hash = db.Column(db.String(64), nullable=False)
    nonce = db.Column(db.Integer, default=0)

class OTP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    code = db.Column(db.String(6), nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False)

# === Email Configuration ===
SMTP_SERVER = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
SENDER_EMAIL = os.environ.get("SENDER_EMAIL", "cloudcrypt5@gmail.com")
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD", "uvcv ynzg wwau xwnl")

def send_otp_email(recipient_email, otp_code):
    """Send OTP to user's email"""
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = 'Your One-Time Password (OTP) for Secure Voting'
        
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background: linear-gradient(135deg, #0d6efd 0%, #0099ff 100%); color: white; padding: 20px; border-radius: 5px;">
                    <h2>Secure Voting System</h2>
                    <p>Your One-Time Password (OTP) is:</p>
                    <h1 style="letter-spacing: 5px; font-size: 32px;">{otp_code}</h1>
                    <p>This OTP is valid for 10 minutes.</p>
                    <p style="font-size: 12px; margin-top: 30px; opacity: 0.8;">
                        If you did not request this OTP, please ignore this email.
                    </p>
                </div>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Try to send email
        try:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"✓ OTP {otp_code} sent successfully to {recipient_email}")
            return True
        except smtplib.SMTPException as e:
            # If real SMTP fails, log and show fallback message
            print(f"⚠ SMTP Error: {str(e)}")
            print(f"[FALLBACK] OTP {otp_code} for {recipient_email}")
            return False
            
    except Exception as e:
        print(f"Error sending OTP: {str(e)}")
        return False

def send_vote_confirmation_email(recipient_email, user_name, party_name, timestamp):
    """Send vote confirmation email to user"""
    try:
        msg = MIMEMultipart()
        msg['From'] = SENDER_EMAIL
        msg['To'] = recipient_email
        msg['Subject'] = '✓ Vote Confirmation - Secure Voting System'
        
        formatted_time = timestamp.strftime('%Y-%m-%d %H:%M:%S')
        body = f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <div style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 20px; border-radius: 5px;">
                    <h2>✓ Vote Cast Successfully</h2>
                    <p>Dear <strong>{user_name}</strong>,</p>
                    <p>Your vote has been successfully recorded in the secure blockchain voting system.</p>
                    <hr style="border: 1px solid rgba(255,255,255,0.3); margin: 20px 0;">
                    <p><strong>Vote Details:</strong></p>
                    <p>Party: <strong>{party_name}</strong></p>
                    <p>Time: <strong>{formatted_time}</strong></p>
                    <hr style="border: 1px solid rgba(255,255,255,0.3); margin: 20px 0;">
                    <p style="font-size: 12px; margin-top: 30px; opacity: 0.9;">
                        Your vote has been securely recorded on the blockchain. Thank you for participating in the democratic process.
                    </p>
                </div>
            </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        # Try to send email
        try:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"✓ Vote confirmation sent to {recipient_email}")
            return True
        except smtplib.SMTPException as e:
            print(f"⚠ SMTP Error: {str(e)}")
            print(f"[FALLBACK] Vote confirmation for {recipient_email}")
            return False
            
    except Exception as e:
        print(f"Error sending vote confirmation: {str(e)}")
        return False

# === Blockchain Logic ===

def calculate_hash(index, previous_hash, timestamp, data, nonce):
    """Calculate SHA256 hash for blockchain"""
    value = str(index) + str(previous_hash) + str(timestamp) + str(data) + str(nonce)
    return hashlib.sha256(value.encode('utf-8')).hexdigest()

def get_blockchain_chain():
    """Get complete blockchain chain of votes"""
    votes = Vote.query.order_by(Vote.id).all()
    chain = []
    for vote in votes:
        chain.append({
            'index': vote.id,
            'user_id': vote.user_id,
            'party_id': vote.party_id,
            'timestamp': vote.timestamp.isoformat(),
            'previous_hash': vote.previous_hash,
            'block_hash': vote.block_hash,
            'nonce': vote.nonce
        })
    return chain

def verify_blockchain_integrity():
    """Verify that the blockchain is valid"""
    votes = Vote.query.order_by(Vote.id).all()
    
    for i, vote in enumerate(votes):
        # Recalculate the hash
        recalculated_hash = calculate_hash(
            vote.id,
            vote.previous_hash,
            vote.timestamp,
            f"{vote.user_id}-{vote.party_id}",
            vote.nonce
        )
        
        if recalculated_hash != vote.block_hash:
            return False
    
    return True

def calculate_age(dob):
    """Calculate age from date of birth"""
    today = datetime.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
    return age

# === Routes ===

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            username = request.form.get('username')
            email = request.form.get('email')
            name = request.form.get('name')
            full_name = request.form.get('full_name')
            address = request.form.get('address')
            aadhar = request.form.get('aadhar')
            dob_str = request.form.get('dob')
            face_data = request.form.get('face_data')
            certificate_number = request.form.get('certificate_number')
            certificate_image = None
            
            # Handle certificate image file upload
            if 'certificate_image' in request.files:
                cert_file = request.files['certificate_image']
                if cert_file and cert_file.filename != '':
                    cert_data = cert_file.read()
                    certificate_image = base64.b64encode(cert_data).decode('utf-8')
            
            if not all([username, email, name, full_name, address, aadhar, dob_str]):
                flash('All fields are required')
                return redirect(url_for('register'))
            
            # Validate certificate fields
            if not certificate_number:
                flash('Certificate number is required')
                return redirect(url_for('register'))
            
            if not certificate_image:
                flash('Certificate image upload is required')
                return redirect(url_for('register'))
            
            # Validate Aadhar (12 digits)
            if not aadhar.isdigit() or len(aadhar) != 12:
                flash('Aadhar must be 12 digits')
                return redirect(url_for('register'))
            
            # Validate DOB and check age
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            age = calculate_age(dob)
            
            if age < 18:
                flash(f'❌ You are not eligible to vote. You must be 18 or older. (Current age: {age})', 'error')
                return redirect(url_for('register'))
            
            # Check if username exists
            if User.query.filter_by(username=username).first():
                flash('Username already exists')
                return redirect(url_for('register'))
            
            # Check if email exists
            if User.query.filter_by(email=email).first():
                flash('Email already registered')
                return redirect(url_for('register'))
            
            # Check if Aadhar exists
            if User.query.filter_by(aadhar=aadhar).first():
                flash('Aadhar number already registered')
                return redirect(url_for('register'))
            
            new_user = User(
                username=username,
                email=email,
                name=name,
                full_name=full_name,
                address=address,
                aadhar=aadhar,
                dob=dob,
                face_data=face_data or "default_face_data",
                certificate_number=certificate_number,
                certificate_image=certificate_image
            )
            db.session.add(new_user)
            db.session.commit()
            flash('✓ Registration successful! Please login.')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Registration error: {str(e)}')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        otp = request.form.get('otp')
        
        # Step 1: Send OTP
        if 'send_otp' in request.form:
            if not email:
                flash('Email is required')
                return redirect(url_for('login'))
            
            user = User.query.filter_by(email=email).first()
            if not user:
                flash('User not found with this email')
                return redirect(url_for('login'))
            
            try:
                # Generate OTP
                generated_otp = ''.join(random.choices(string.digits, k=6))
                expires_at = datetime.utcnow() + timedelta(minutes=10)
                
                # Clear old OTPs
                OTP.query.filter_by(email=email, used=False).delete()
                
                # Save new OTP
                new_otp = OTP(email=email, code=generated_otp, expires_at=expires_at)
                db.session.add(new_otp)
                db.session.commit()
                
                # Send email
                email_sent = send_otp_email(email, generated_otp)
                
                if email_sent:
                    flash(f'✓ OTP sent to {email}. Check your inbox!')
                else:
                    session['test_otp'] = generated_otp
                    flash(f'✓ OTP generated: {generated_otp}')
                
                return render_template('login.html', step='verify', email=email)
            except Exception as e:
                flash(f'Error sending OTP: {str(e)}')
                return redirect(url_for('login'))
        
        # Step 2: Verify OTP & Login
        elif 'verify_otp' in request.form:
            if not email or not otp:
                flash('Email and OTP are required')
                return render_template('login.html', step='verify', email=email)
            
            try:
                otp_record = OTP.query.filter_by(email=email, code=otp, used=False).first()
                
                if not otp_record:
                    flash('Invalid OTP')
                    return render_template('login.html', step='verify', email=email)
                
                if otp_record.expires_at < datetime.utcnow():
                    flash('OTP has expired. Please request a new one.')
                    return redirect(url_for('login'))
                
                otp_record.used = True
                db.session.commit()
                
                user = User.query.filter_by(email=email).first()
                session['user_id'] = user.id
                session['role'] = user.role
                session['username'] = user.username
                
                flash('✓ Login successful!')
                
                if user.role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('dashboard'))
                
            except Exception as e:
                flash(f'Login error: {str(e)}')
                return render_template('login.html', step='verify', email=email)
    
    return render_template('login.html', step='initial')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login with static credentials: username=admin, password=admin"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Static admin credentials
        if username == 'admin' and password == 'admin':
            session['role'] = 'admin'
            session['user_id'] = None
            session['username'] = 'admin'
            session['is_admin'] = True
            flash('✓ Admin login successful!')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('❌ Invalid admin credentials')
    
    return render_template('admin_login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('login'))
    
    parties = Party.query.all()
    
    # Get user's vote if already voted
    user_vote = Vote.query.filter_by(user_id=user.id).first()
    
    return render_template('dashboard.html', parties=parties, user=user, user_vote=user_vote)

@app.route('/vote/<int:party_id>', methods=['GET', 'POST'])
def vote(party_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    if not user:
        return redirect(url_for('login'))
    
    if user.has_voted:
        flash('You have already voted!')
        return redirect(url_for('dashboard'))
    
    party = Party.query.get(party_id)
    if not party:
        flash('Party not found')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        face_data = request.form.get('face_data')
        
        if not face_data:
            flash('Face verification failed. Please try again.')
            return redirect(url_for('vote', party_id=party_id))
        
        try:
            # Blockchain Logic
            last_vote = Vote.query.order_by(Vote.id.desc()).first()
            previous_hash = last_vote.block_hash if last_vote else "0" * 64
            timestamp = datetime.utcnow()
            nonce = 0
            block_hash = calculate_hash(0, previous_hash, timestamp, f"{user.id}-{party_id}", nonce)
            
            new_vote = Vote(
                user_id=user.id,
                party_id=party_id,
                timestamp=timestamp,
                previous_hash=previous_hash,
                block_hash=block_hash,
                nonce=nonce
            )
            
            user.has_voted = True
            user.last_voted_at = timestamp
            party.vote_count += 1
            
            db.session.add(new_vote)
            db.session.commit()
            
            # Send vote confirmation email
            send_vote_confirmation_email(user.email, user.full_name, party.name, timestamp)
            
            flash('✓ Vote cast successfully and recorded on blockchain!')
            return redirect(url_for('dashboard'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error casting vote: {str(e)}')
            return redirect(url_for('vote', party_id=party_id))
    
    return render_template('vote.html', party=party)

@app.route('/admin')
def admin_dashboard():
    """Admin dashboard to manage parties, view users and blockchain votes"""
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    votes = Vote.query.all()
    parties = Party.query.all()
    users = User.query.filter(User.role == 'user').all()
    users_count = len(users)
    votes_count = len(votes)
    
    # Vote distribution
    vote_data = []
    for party in parties:
        vote_data.append({
            'name': party.name,
            'votes': party.vote_count
        })
    
    # Blockchain integrity check
    blockchain_valid = verify_blockchain_integrity()
    
    return render_template('admin.html', 
                         votes=votes, 
                         parties=parties, 
                         users=users, 
                         users_count=users_count, 
                         votes_count=votes_count, 
                         vote_data=json.dumps(vote_data),
                         blockchain_valid=blockchain_valid,
                         now=datetime.utcnow().date())

@app.route('/admin/add_party', methods=['POST'])
def add_party():
    """Add new party to voting system"""
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    try:
        name = request.form.get('name')
        description = request.form.get('description')
        candidate_name = request.form.get('candidate_name')
        symbol_url = request.form.get('symbol_url')
        
        if not name:
            flash('Party name is required')
            return redirect(url_for('admin_dashboard'))
        
        new_party = Party(name=name, description=description, candidate_name=candidate_name, symbol_url=symbol_url)
        db.session.add(new_party)
        db.session.commit()
        
        flash(f'✓ Party "{name}" added successfully')
        return redirect(url_for('admin_dashboard'))
    
    except Exception as e:
        db.session.rollback()
        flash(f'Error adding party: {str(e)}')
        return redirect(url_for('admin_dashboard'))

@app.route('/admin/blockchain')
def blockchain_view():
    """View complete blockchain ledger"""
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    chain = get_blockchain_chain()
    blockchain_valid = verify_blockchain_integrity()
    
    return render_template('blockchain.html', chain=chain, blockchain_valid=blockchain_valid)


@app.route('/admin/delete_party/<int:party_id>', methods=['POST'])
def delete_party(party_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))

    try:
        party = Party.query.get(party_id)
        if not party:
            flash('Party not found')
            return redirect(url_for('admin_dashboard'))

        # Remove votes associated with this party
        Vote.query.filter_by(party_id=party_id).delete()
        db.session.delete(party)
        db.session.commit()
        flash(f'✓ Party "{party.name}" deleted')
        return redirect(url_for('admin_dashboard'))
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting party: {str(e)}')
        return redirect(url_for('admin_dashboard'))


@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))

    try:
        user = User.query.get(user_id)
        if not user:
            flash('User not found')
            return redirect(url_for('admin_dashboard'))

        # Delete votes cast by user
        Vote.query.filter_by(user_id=user_id).delete()
        db.session.delete(user)
        db.session.commit()
        flash(f'✓ User "{user.username}" deleted')
        return redirect(url_for('admin_dashboard'))
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {str(e)}')
        return redirect(url_for('admin_dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash('✓ Logged out successfully')
    return redirect(url_for('index'))

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    db.session.rollback()
    return render_template('500.html'), 500

if __name__ == '__main__':
    with app.app_context():
        try:
            db.create_all()
            print("✓ Database tables created successfully")
            
            # Create Dummy Parties if none exist
            if Party.query.count() == 0:
                parties = [
                    Party(name="Party A", description="The People's Choice - Focus on social welfare and equality"),
                    Party(name="Party B", description="Future Forward - Innovation and economic growth"),
                    Party(name="Party C", description="Unity First - Community and tradition"),
                    Party(name="Party D", description="Green Initiative - Environment and sustainability")
                ]
                for party in parties:
                    db.session.add(party)
                db.session.commit()
                print("✓ Default parties created")
        except Exception as e:
            print(f"⚠ Database error: {str(e)}")
            print("Make sure XAMPP MySQL is running and the database exists!")
    
    print("=" * 60)
    print("🗳️  SECURE BLOCKCHAIN VOTING SYSTEM")
    print("=" * 60)
    print("📧 Email OTP Configuration:")
    print(f"   - SMTP Server: {SMTP_SERVER}:{SMTP_PORT}")
    print(f"   - Sender Email: {SENDER_EMAIL}")
    print(f"   - Status: Configured")
    print("=" * 60)
    print("🔐 Admin Credentials:")
    print("   - Username: admin")
    print("   - Password: admin")
    print("=" * 60)
    print("💾 Database Configuration:")
    print(f"   - Host: {MYSQL_HOST}:{MYSQL_PORT}")
    print(f"   - User: {MYSQL_USER}")
    print(f"   - Database: {MYSQL_DB}")
    print("=" * 60)
    print("✓ Application starting on http://127.0.0.1:5000")
    print("=" * 60)
    
    app.run(host='127.0.0.1', port=5000, debug=True)
