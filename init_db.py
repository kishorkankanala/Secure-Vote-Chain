#!/usr/bin/env python
"""
Database Initialization Script
Run this to create all tables in the database
"""

from main import app, db, Party

def create_tables():
    """Create all database tables"""
    with app.app_context():
        print("🔄 Creating database tables...")
        
        try:
            # Create all tables
            db.create_all()
            print("✅ Database tables created successfully!")
            
            # Create default parties
            if Party.query.count() == 0:
                print("📝 Adding default parties...")
                parties = [
                    Party(name="Party A", description="The People's Choice - Focus on social welfare and equality"),
                    Party(name="Party B", description="Future Forward - Innovation and economic growth"),
                    Party(name="Party C", description="Unity First - Community and tradition"),
                    Party(name="Party D", description="Green Initiative - Environment and sustainability")
                ]
                for party in parties:
                    db.session.add(party)
                db.session.commit()
                print("✅ Default parties created!")
            else:
                print("ℹ️  Parties already exist")
            
            # Show table information
            print("\n📊 Database Tables Created:")
            print("   ✓ user - User registrations")
            print("   ✓ party - Political parties")
            print("   ✓ vote - Blockchain vote records")
            print("   ✓ otp - OTP verification codes")
            
            print("\n✅ Database is ready to use!")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            print("\nTroubleshooting:")
            print("1. Ensure XAMPP MySQL is running")
            print("2. Check if database 'secure_vote_chain' exists")
            print("3. Verify MySQL connection credentials")
            return False
    
    return True

if __name__ == '__main__':
    print("=" * 60)
    print("🗳️  Database Initialization Script")
    print("=" * 60)
    
    success = create_tables()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ Ready to run: python main.py")
        print("=" * 60)
