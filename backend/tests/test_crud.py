"""
Quick test to verify database operations work end-to-end.
"""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal, engine
from app.db.models.trust_event import TrustEvent
from app.db.models.output_event import OutputEvent
from app.db.base import Base
from app.db import models  # Import all models


def test_database_operations():
    """Test create, read, update, delete operations."""
    print("🧪 Testing Database CRUD Operations\n")
    
    # Create a session
    db: Session = SessionLocal()
    
    try:
        # Test 1: Create a trust event
        print("1. Creating trust event...")
        trust_event = TrustEvent(
            model_name="gemini-3-flash",
            domain="test",
            error_type="overclaim",
            signal_source="baseline_detector",
            request_id="test-001"
        )
        db.add(trust_event)
        db.commit()
        db.refresh(trust_event)
        print(f"   ✅ Created trust_event with ID: {trust_event.id}")
        
        # Test 2: Create an output event
        print("\n2. Creating output event...")
        output_event = OutputEvent(
            project_id=1,
            model="gemini-3-flash",
            domain="test"
        )
        db.add(output_event)
        db.commit()
        db.refresh(output_event)
        print(f"   ✅ Created output_event with ID: {output_event.id}")
        
        # Test 3: Query data
        print("\n3. Querying data...")
        trust_count = db.query(TrustEvent).count()
        output_count = db.query(OutputEvent).count()
        print(f"   ✅ Total trust events: {trust_count}")
        print(f"   ✅ Total output events: {output_count}")
        
        # Test 4: Update data
        print("\n4. Updating trust event...")
        trust_event.error_type = "updated_overclaim"
        db.commit()
        print(f"   ✅ Updated trust_event error_type to: {trust_event.error_type}")
        
        # Test 5: Delete data (cleanup)
        print("\n5. Cleaning up test data...")
        db.delete(trust_event)
        db.delete(output_event)
        db.commit()
        print(f"   ✅ Deleted test records")
        
        print("\n🎉 All CRUD operations successful!")
        return True
        
    except Exception as e:
        print(f"\n❌ Error during database operations: {e}")
        db.rollback()
        return False
        
    finally:
        db.close()


if __name__ == "__main__":
    success = test_database_operations()
    exit(0 if success else 1)
