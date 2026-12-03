# XAMPP MySQL Data Storage Setup Guide

## ✅ YES - All Data is Stored in XAMPP MySQL Database

This voting system stores ALL data in XAMPP MySQL database (NOT in SQLite or local files).

---

## 📊 What Data is Stored?

### 1. **Users Table** (Registration Data)
Stores all voter information:
- Username, Email, Password
- Full Name, Address, DOB
- Aadhar Number (12-digit ID)
- Facial Recognition Data (Base64 image)
- Voting Status (has_voted: true/false)
- Registration Timestamp

### 2. **Parties Table** (Election Data)
Stores all political parties:
- Party Name
- Party Description
- Vote Count (automatically updated)

### 3. **Votes Table** (Blockchain Records) ⛓️
Stores all votes with blockchain data:
- User ID (who voted)
- Party ID (which party)
- **Block Hash** (SHA256 cryptographic hash)
- **Previous Hash** (links to previous vote)
- **Nonce** (proof of work)
- Timestamp (when vote was cast)

### 4. **OTP Table** (Security)
Stores temporary OTP data:
- Email
- OTP Code
- Expiration Time
- Used Status

---

## 🗄️ XAMPP MySQL Setup Instructions

### Step 1: Verify XAMPP Installation
```
C:\xampp\
├── mysql\
├── apache\
├── php\
└── phpmyadmin\
```

### Step 2: Start XAMPP Services
1. Open **XAMPP Control Panel**
2. Click **Start** next to "MySQL"
3. MySQL should show as "Running"

### Step 3: Access phpMyAdmin
- Go to: http://localhost/phpmyadmin/
- Username: `root`
- Password: (leave empty or your configured password)

### Step 4: Create Database
In phpMyAdmin console, run:
```sql
CREATE DATABASE secure_vote_chain CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Or click "New Database" and name it: `secure_vote_chain`

### Step 5: Verify Connection
Application will automatically create tables on first run:
```
✓ Database tables created successfully
✓ Default parties created
```

---

## 📋 Database Tables (Auto-Created)

When you run `python main.py`, these tables are created:

### User Table
```sql
CREATE TABLE user (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(200),
    name VARCHAR(100) NOT NULL,
    full_name VARCHAR(200) NOT NULL,
    address TEXT NOT NULL,
    aadhar VARCHAR(12) UNIQUE NOT NULL,
    dob DATE NOT NULL,
    face_data LONGTEXT,
    role VARCHAR(20) DEFAULT 'user',
    has_voted BOOLEAN DEFAULT FALSE,
    last_voted_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Party Table
```sql
CREATE TABLE party (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    image_url VARCHAR(200),
    vote_count INT DEFAULT 0
);
```

### Vote Table (Blockchain)
```sql
CREATE TABLE vote (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    party_id INT NOT NULL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    previous_hash VARCHAR(64) NOT NULL,
    block_hash VARCHAR(64) NOT NULL,
    nonce INT DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES user(id),
    FOREIGN KEY (party_id) REFERENCES party(id)
);
```

### OTP Table
```sql
CREATE TABLE otp (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(120) NOT NULL,
    code VARCHAR(6) NOT NULL,
    expires_at DATETIME NOT NULL,
    used BOOLEAN DEFAULT FALSE
);
```

---

## 🔄 Data Flow

```
User Registration
       ↓
Stored in MySQL (user table)
       ↓
       
User Login
       ↓
OTP Generated → Stored in MySQL (otp table)
       ↓
OTP Verified → Session Created
       ↓

Vote Casting
       ↓
Vote Data + Blockchain Hash → Stored in MySQL (vote table)
       ↓
Party Vote Count Updated in MySQL (party table)
       ↓

Admin Dashboard
       ↓
Fetch Data from MySQL ← Display Users, Votes, Parties
```

---

## ✅ Verify Data Storage

### Option 1: Using phpMyAdmin

1. Go to http://localhost/phpmyadmin/
2. Select database: `secure_vote_chain`
3. You'll see all tables with data:
   - `user` - All registered voters
   - `party` - All political parties
   - `vote` - All votes with blockchain hashes
   - `otp` - Active OTPs

### Option 2: Using MySQL Command Line

```bash
# Connect to MySQL
mysql -u root

# Select database
USE secure_vote_chain;

# View users
SELECT * FROM user;

# View votes with blockchain data
SELECT id, user_id, party_id, block_hash, previous_hash FROM vote;

# View parties
SELECT * FROM party;
```

### Option 3: Check Admin Dashboard
- Admin Login: http://127.0.0.1:5000/admin/login
- Username: `admin`
- Password: `admin`
- View "👥 Registered Users" section
- View "🔗 Blockchain Ledger" section

---

## 🔗 Blockchain Data in MySQL

Each vote creates a blockchain block stored in the `vote` table:

```
Block #1 (Genesis - First Vote)
├── user_id: 1
├── party_id: 2
├── block_hash: a3f9b2c1d4e8f7a9...
├── previous_hash: 0000000000000000... (genesis)
└── timestamp: 2025-01-01 10:30:45

Block #2 (Second Vote)
├── user_id: 2
├── party_id: 1
├── block_hash: e7c2d5a8f1b9c3d6...
├── previous_hash: a3f9b2c1d4e8f7a9... (links to Block #1)
└── timestamp: 2025-01-01 10:31:20

Block #3 (Third Vote)
├── user_id: 3
├── party_id: 3
├── block_hash: 1f4b9d2c8e5a7b3c...
├── previous_hash: e7c2d5a8f1b9c3d6... (links to Block #2)
└── timestamp: 2025-01-01 10:32:15
```

Each block is **immutably linked** - changing any data breaks the chain!

---

## 🚀 Quick Start for Data Storage

```bash
# 1. Start XAMPP MySQL
#    (Use XAMPP Control Panel)

# 2. Create database in phpMyAdmin
CREATE DATABASE secure_vote_chain;

# 3. Install Python packages
cd f:\Secure-Vote-Chain
pip install -r requirements.txt

# 4. Run the application (auto-creates tables)
python main.py

# 5. Visit http://127.0.0.1:5000
#    Register → Vote → Check data in phpMyAdmin
```

---

## 📍 Database Location in XAMPP

### Windows
```
C:\xampp\mysql\data\secure_vote_chain\
├── user.ibd
├── party.ibd
├── vote.ibd
└── otp.ibd
```

### Mac/Linux
```
/Applications/XAMPP/xamppfiles/var/mysql/secure_vote_chain/
```

---

## ⚙️ Database Connection Settings

**In main.py:**
```python
MYSQL_USER = "root"           # XAMPP default user
MYSQL_PASSWORD = ""           # XAMPP default (no password)
MYSQL_HOST = "localhost"      # Your computer
MYSQL_PORT = "3306"           # Default MySQL port
MYSQL_DB = "secure_vote_chain"  # Database name
```

**Connection String:**
```
mysql+pymysql://root:@localhost:3306/secure_vote_chain
```

---

## 🔒 Data Security

✅ **What's Protected:**
- Passwords: Hashed with Werkzeug (not stored as plain text)
- Aadhar: Stored but only last 4 digits shown in admin panel
- Face Data: Base64 encoded
- Votes: Cryptographically hashed on blockchain

✅ **Blockchain Immutability:**
- If any vote data changes, the hash changes
- This breaks the chain - tampering is detected
- All votes are permanently recorded

---

## 📞 Troubleshooting

### "Can't connect to MySQL"
- ✓ Open XAMPP Control Panel
- ✓ Click "Start" for MySQL
- ✓ Wait for "Running" status

### "Database doesn't exist"
```sql
CREATE DATABASE secure_vote_chain CHARACTER SET utf8mb4;
```

### "Tables not created"
```
python main.py  # Run again - creates tables automatically
```

### "Connection refused on 3306"
- MySQL not running in XAMPP
- Or XAMPP running on different port
- Check XAMPP Control Panel

---

## Summary

| Component | Storage | Location |
|-----------|---------|----------|
| User Data | MySQL | `secure_vote_chain.user` |
| Parties | MySQL | `secure_vote_chain.party` |
| Votes (Blockchain) | MySQL | `secure_vote_chain.vote` |
| OTP Codes | MySQL | `secure_vote_chain.otp` |
| **Database Engine** | **MySQL 5.7+** | **XAMPP** |
| **Access Tool** | **phpMyAdmin** | **http://localhost/phpmyadmin** |

✅ **All data is persistently stored in XAMPP MySQL and survives application restarts!**
