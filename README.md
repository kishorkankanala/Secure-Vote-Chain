# Secure Blockchain Voting System

A Flask-based secure online voting system with blockchain integration, facial recognition, and OTP verification.

## Features

✅ **User Registration & Authentication**
- Email-based OTP verification
- Age validation (must be 18+)
- Aadhar number verification
- Facial recognition capture

✅ **Voting System**
- Secure vote casting
- One vote per user
- Real-time vote counting
- Vote blockchain recording

✅ **Admin Panel**
- Static credentials (username: `admin`, password: `admin`)
- Add new parties
- View registered users with details
- Monitor blockchain ledger
- Blockchain integrity verification

✅ **Blockchain Security**
- SHA256 hashing for each vote
- Immutable vote records
- Chain linking (each block references previous)
- Blockchain integrity verification
- Tamper detection

## Prerequisites

### Required Software
- Python 3.11+
- XAMPP with MySQL (or any MySQL server)
- pip (Python package manager)

## Installation & Setup

### Step 1: Create MySQL Database

1. Start XAMPP and turn on MySQL service
2. Open PHPMyAdmin (http://localhost/phpmyadmin/)
3. Create a new database:
   ```sql
   CREATE DATABASE secure_vote_chain CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

### Step 2: Install Python Dependencies

```bash
cd f:\Secure-Vote-Chain
pip install -r requirements.txt
```

Or install packages individually:
```bash
pip install flask flask-sqlalchemy pymysql
```

### Step 3: Configure Database Connection

The application uses these environment variables for MySQL connection (defaults shown):
- `MYSQL_USER` = `root`
- `MYSQL_PASSWORD` = `` (empty)
- `MYSQL_HOST` = `localhost`
- `MYSQL_PORT` = `3306`
- `MYSQL_DB` = `secure_vote_chain`

**Option A: Using Environment Variables** (Recommended)
```bash
# On Windows PowerShell
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = ""
$env:MYSQL_HOST = "localhost"
$env:MYSQL_PORT = "3306"
$env:MYSQL_DB = "secure_vote_chain"

python main.py
```

**Option B: Modify main.py** (for testing)
Edit the database configuration section in `main.py`:
```python
MYSQL_USER = "root"
MYSQL_PASSWORD = ""
MYSQL_HOST = "localhost"
MYSQL_PORT = "3306"
MYSQL_DB = "secure_vote_chain"
```

### Step 4: Run the Application

```bash
python main.py
```

The application will:
1. Create database tables automatically
2. Populate default parties
3. Start Flask server on `http://127.0.0.1:5000`

## Usage

### User Flow

1. **Register** (http://127.0.0.1:5000/register)
   - Fill registration form
   - Capture face photo
   - Submit registration

2. **Login** (http://127.0.0.1:5000/login)
   - Enter email
   - Receive OTP
   - Verify OTP
   - Access dashboard

3. **Vote** (http://127.0.0.1:5000/dashboard)
   - View parties
   - Click vote button
   - Verify with face recognition
   - Cast vote (recorded on blockchain)

### Admin Flow

1. **Admin Login** (http://127.0.0.1:5000/admin/login)
   - Username: `admin`
   - Password: `admin`

2. **Admin Dashboard** (/admin)
   - View statistics
   - Add new parties
   - View all users
   - Monitor blockchain ledger
   - Check blockchain integrity

3. **Blockchain Ledger** (/admin/blockchain)
   - View complete blockchain
   - See all vote blocks
   - Verify block hashes
   - Check Genesis block

## Project Structure

```
Secure-Vote-Chain/
├── main.py                 # Main Flask application
├── pyproject.toml          # Python dependencies
├── templates/              # HTML templates
│   ├── index.html          # Home page
│   ├── register.html       # User registration
│   ├── login.html          # User login
│   ├── dashboard.html      # User voting dashboard
│   ├── vote.html           # Vote casting page
│   ├── admin_login.html    # Admin login
│   ├── admin.html          # Admin dashboard
│   ├── blockchain.html     # Blockchain viewer
│   ├── 404.html            # Error page
│   └── 500.html            # Server error page
└── instance/               # Database file (auto-created)
```

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email
- `aadhar`: 12-digit Aadhar number
- `dob`: Date of birth
- `full_name`: Full name
- `address`: Address
- `face_data`: Base64 encoded face image
- `has_voted`: Boolean flag
- `last_voted_at`: Timestamp of last vote

### Parties Table
- `id`: Primary key
- `name`: Party name
- `description`: Party description
- `vote_count`: Number of votes received

### Votes Table (Blockchain)
- `id`: Block index
- `user_id`: Foreign key to User
- `party_id`: Foreign key to Party
- `timestamp`: Vote timestamp
- `previous_hash`: Previous block's hash
- `block_hash`: Current block's SHA256 hash
- `nonce`: Proof of work value

### OTP Table
- `id`: Primary key
- `email`: User email
- `code`: 6-digit OTP
- `expires_at`: OTP expiration time
- `used`: Boolean flag

## Blockchain Implementation

### How it Works

1. **Genesis Block**: First vote creates the genesis block with `previous_hash = "0"*64`

2. **Block Creation**: Each subsequent vote creates a new block:
   ```
   block_hash = SHA256(index + previous_hash + timestamp + data + nonce)
   ```

3. **Chain Linking**: Each block stores the previous block's hash, creating a chain

4. **Integrity Verification**: Admin can verify blockchain by recalculating hashes

### Security Features

- **Immutability**: Changing any vote data will change the hash, breaking the chain
- **Chronological Order**: Blocks are linked in order
- **Audit Trail**: Complete record of all votes
- **Tamper Detection**: Any modification is detectable

## Admin Credentials

```
Username: admin
Password: admin
```

**Note**: These are static credentials embedded in the code for development/testing.

## Error Handling

The application handles:
- Missing or invalid OTPs
- Age verification failures
- Duplicate registrations
- Database connection errors
- Email delivery failures (with fallback OTP display)

## Environment Variables

```
SESSION_SECRET    - Flask session secret key (default: dev_secret_key_voting_2025)
MYSQL_USER        - MySQL username (default: root)
MYSQL_PASSWORD    - MySQL password (default: empty)
MYSQL_HOST        - MySQL host (default: localhost)
MYSQL_PORT        - MySQL port (default: 3306)
MYSQL_DB          - Database name (default: secure_vote_chain)
SMTP_SERVER       - Email SMTP server (default: smtp.gmail.com)
SMTP_PORT         - SMTP port (default: 587)
SENDER_EMAIL      - Sender email for OTP (default: cloudcrypt5@gmail.com)
SENDER_PASSWORD   - Email password (default: configured)
```

## Troubleshooting

### "Connection refused" or MySQL error
- Ensure XAMPP MySQL is running
- Verify database `secure_vote_chain` exists
- Check MySQL credentials in environment variables

### "Module not found" errors
```bash
pip install flask flask-sqlalchemy pymysql
```

### OTP not sending
- Check email configuration in code
- OTP will be displayed in console as fallback
- Check SMTP credentials

### Face capture not working
- Ensure webcam is enabled
- Browser must have camera permission
- Works in Chrome, Firefox, Edge (not on HTTP localhost)

## Development Notes

- Database tables are created automatically on first run
- Default parties are seeded on first run
- Flask runs in debug mode for development
- All password hashes use Werkzeug security

## License

This is an educational project for secure voting systems.

## Support

For issues or questions, check:
1. Database connection status
2. Python version (3.11+)
3. MySQL service is running
4. All dependencies are installed

---

**Last Updated**: December 2025
**Version**: 1.0
