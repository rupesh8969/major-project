"""
Database Handler for logging detection results
Saves data to both SQLite database and CSV file
"""

import sqlite3
import csv
import json
from datetime import datetime
from pathlib import Path
import os

class DatabaseHandler:
    """
    Handles saving and retrieving vehicle plate detection logs
    Uses SQLite for structured queries and CSV for easy export
    """
    
    def __init__(self):
        """Initialize database and CSV file"""
        
        # Set up paths
        self.data_dir = Path(__file__).parent.parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        
        self.db_path = self.data_dir / "detections.db"
        self.csv_path = self.data_dir / "detections.csv"
        
        # Initialize database
        self._init_database()
        
        # Initialize CSV
        self._init_csv()
    
    def _init_database(self):
        """
        Create SQLite database and tables if they don't exist
        
        Table structure:
        - id: Auto-increment primary key
        - timestamp: Detection timestamp
        - plate_number: Detected plate number
        - confidence: Detection confidence (0-1)
        - owner_name: Vehicle owner name
        - vehicle_model: Vehicle model/make
        - image_path: Path to saved image
        - created_at: Record creation time
        """
        
        conn = sqlite3.connect(str(self.db_path))
        cursor = conn.cursor()
        
        # Create table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                plate_number TEXT NOT NULL,
                confidence REAL,
                owner_name TEXT,
                vehicle_model TEXT,
                vehicle_color TEXT,
                registration_date TEXT,
                registration_state TEXT,
                image_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index for faster searches
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_plate_number 
            ON detections(plate_number)
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON detections(timestamp)
        ''')
        
        conn.commit()
        conn.close()
        
        print(f"✅ Database initialized at: {self.db_path}")
    
    def _init_csv(self):
        """Initialize CSV file with headers if it doesn't exist"""
        
        if not self.csv_path.exists():
            headers = [
                'timestamp',
                'plate_number',
                'confidence',
                'owner_name',
                'vehicle_model',
                'vehicle_color',
                'registration_date',
                'registration_state',
                'image_path',
                'created_at'
            ]
            
            with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(headers)
            
            print(f"✅ CSV file initialized at: {self.csv_path}")
    
    def save_log(self, log_entry):
        """
        Save detection log to both database and CSV
        
        Args:
            log_entry: Dictionary containing:
                - timestamp: Detection timestamp
                - plate_number: Detected plate number
                - confidence: Detection confidence
                - owner_name: Vehicle owner
                - vehicle_model: Vehicle model
                - image_path: Path to image
        """
        
        try:
            # Add created_at timestamp
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Save to SQLite database
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO detections (
                    timestamp, plate_number, confidence, owner_name, 
                    vehicle_model, vehicle_color, registration_date,
                    registration_state, image_path, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                log_entry.get('timestamp', ''),
                log_entry.get('plate_number', ''),
                log_entry.get('confidence', 0.0),
                log_entry.get('owner_name', ''),
                log_entry.get('vehicle_model', ''),
                log_entry.get('vehicle_color', ''),
                log_entry.get('registration_date', ''),
                log_entry.get('registration_state', ''),
                log_entry.get('image_path', ''),
                created_at
            ))
            
            conn.commit()
            conn.close()
            
            # Save to CSV file
            with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    log_entry.get('timestamp', ''),
                    log_entry.get('plate_number', ''),
                    log_entry.get('confidence', 0.0),
                    log_entry.get('owner_name', ''),
                    log_entry.get('vehicle_model', ''),
                    log_entry.get('vehicle_color', ''),
                    log_entry.get('registration_date', ''),
                    log_entry.get('registration_state', ''),
                    log_entry.get('image_path', ''),
                    created_at
                ])
            
            print(f"✅ Log saved: {log_entry.get('plate_number', 'UNKNOWN')}")
            return True
            
        except Exception as e:
            print(f"❌ Error saving log: {e}")
            return False
    
    def get_all_logs(self, limit=100):
        """
        Retrieve all detection logs from database
        
        Args:
            limit: Maximum number of records to retrieve
            
        Returns:
            List of log dictionaries
        """
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row  # Enable column access by name
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM detections 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            # Convert to list of dictionaries
            logs = []
            for row in rows:
                logs.append({
                    'id': row['id'],
                    'timestamp': row['timestamp'],
                    'plate_number': row['plate_number'],
                    'confidence': row['confidence'],
                    'owner_name': row['owner_name'],
                    'vehicle_model': row['vehicle_model'],
                    'vehicle_color': row['vehicle_color'],
                    'registration_date': row['registration_date'],
                    'registration_state': row['registration_state'],
                    'image_path': row['image_path'],
                    'created_at': row['created_at']
                })
            
            return logs
            
        except Exception as e:
            print(f"❌ Error retrieving logs: {e}")
            return []
    
    def search_by_plate(self, plate_number):
        """
        Search for specific plate number in database
        
        Args:
            plate_number: Plate number to search for
            
        Returns:
            List of matching records
        """
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Clean plate number for search
            plate_number = plate_number.upper().replace(" ", "").replace("-", "")
            
            cursor.execute('''
                SELECT * FROM detections 
                WHERE REPLACE(REPLACE(UPPER(plate_number), ' ', ''), '-', '') LIKE ?
                ORDER BY created_at DESC
            ''', (f'%{plate_number}%',))
            
            rows = cursor.fetchall()
            conn.close()
            
            # Convert to list of dictionaries
            results = []
            for row in rows:
                results.append({
                    'id': row['id'],
                    'timestamp': row['timestamp'],
                    'plate_number': row['plate_number'],
                    'confidence': row['confidence'],
                    'owner_name': row['owner_name'],
                    'vehicle_model': row['vehicle_model'],
                    'vehicle_color': row['vehicle_color'],
                    'registration_date': row['registration_date'],
                    'registration_state': row['registration_state'],
                    'image_path': row['image_path'],
                    'created_at': row['created_at']
                })
            
            return results
            
        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []
    
    def get_statistics(self):
        """
        Get statistics about detections
        
        Returns:
            Dictionary with statistics
        """
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            # Total detections
            cursor.execute('SELECT COUNT(*) FROM detections')
            total = cursor.fetchone()[0]
            
            # Average confidence
            cursor.execute('SELECT AVG(confidence) FROM detections')
            avg_confidence = cursor.fetchone()[0] or 0.0
            
            # Unique plates
            cursor.execute('SELECT COUNT(DISTINCT plate_number) FROM detections')
            unique_plates = cursor.fetchone()[0]
            
            # Recent detections (last 24 hours)
            cursor.execute('''
                SELECT COUNT(*) FROM detections 
                WHERE created_at >= datetime('now', '-1 day')
            ''')
            recent = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_detections': total,
                'average_confidence': round(avg_confidence * 100, 2),
                'unique_plates': unique_plates,
                'recent_detections_24h': recent
            }
            
        except Exception as e:
            print(f"❌ Error getting statistics: {e}")
            return {}
    
    def export_to_json(self, output_file=None):
        """
        Export all detections to JSON file
        
        Args:
            output_file: Path to output JSON file (optional)
        """
        
        if output_file is None:
            output_file = self.data_dir / "detections_export.json"
        
        try:
            logs = self.get_all_logs(limit=10000)  # Get all logs
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Exported {len(logs)} records to {output_file}")
            return True
            
        except Exception as e:
            print(f"❌ Error exporting: {e}")
            return False
    
    def clear_old_logs(self, days=30):
        """
        Delete logs older than specified days
        
        Args:
            days: Number of days to keep
        """
        
        try:
            conn = sqlite3.connect(str(self.db_path))
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM detections 
                WHERE created_at < datetime('now', '-' || ? || ' days')
            ''', (days,))
            
            deleted = cursor.rowcount
            conn.commit()
            conn.close()
            
            print(f"✅ Deleted {deleted} old logs")
            return deleted
            
        except Exception as e:
            print(f"❌ Error clearing logs: {e}")
            return 0

# Example usage and testing
if __name__ == "__main__":
    # Test the database handler
    db = DatabaseHandler()
    
    # Test saving a log
    test_log = {
        'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
        'plate_number': 'MH12AB1234',
        'confidence': 0.95,
        'owner_name': 'Test User',
        'vehicle_model': 'Test Car',
        'vehicle_color': 'White',
        'registration_date': '2020-01-01',
        'registration_state': 'Maharashtra',
        'image_path': '/uploads/test.jpg'
    }
    
    print("\n📝 Testing database operations...")
    db.save_log(test_log)
    
    # Test retrieval
    print("\n📚 All logs:")
    logs = db.get_all_logs(limit=5)
    for log in logs:
        print(f"  - {log['plate_number']} (Confidence: {log['confidence']:.2%})")
    
    # Test search
    print("\n🔍 Searching for MH12:")
    results = db.search_by_plate('MH12')
    print(f"  Found {len(results)} results")
    
    # Test statistics
    print("\n📊 Statistics:")
    stats = db.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n✅ Database tests completed!")
