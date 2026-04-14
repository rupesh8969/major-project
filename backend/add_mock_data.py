import sys
import os
from datetime import datetime

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.database_handler import DatabaseHandler

def add_sample_data():
    # Initialize the database handler
    db = DatabaseHandler()
    
    # Create some mock detection log entries
    mock_data = [
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "plate_number": "MH12AB1234",
            "confidence": 0.98,
            "owner_name": "Rajesh Kumar",
            "vehicle_model": "Honda City",
            "vehicle_color": "White",
            "registration_date": "2018-06-15",
            "registration_state": "Maharashtra",
            "image_path": "uploads/mock1.jpg"
        },
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "plate_number": "KA09CD5678",
            "confidence": 0.95,
            "owner_name": "Priya Sharma",
            "vehicle_model": "Hyundai Creta",
            "vehicle_color": "Black",
            "registration_date": "2020-02-10",
            "registration_state": "Karnataka",
            "image_path": "uploads/mock2.jpg"
        },
        {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "plate_number": "DL01EF9012",
            "confidence": 0.89,
            "owner_name": "Amit Singh",
            "vehicle_model": "Maruti Swift",
            "vehicle_color": "Silver",
            "registration_date": "2019-11-20",
            "registration_state": "Delhi",
            "image_path": "uploads/mock3.jpg"
        }
    ]

    print("Adding sample data to database and CSV...")
    for entry in mock_data:
        success = db.save_log(entry)
        if success:
            print(f"Added: {entry['plate_number']}")
        else:
            print(f"Failed to add: {entry['plate_number']}")
    
    print("\nSample data insertion complete!")

if __name__ == "__main__":
    add_sample_data()
