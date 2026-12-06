
import shutil
import os
from datetime import datetime

db_path = os.path.join("instance", "skincare.db")

if os.path.exists(db_path):
    backup_name = "skincare_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".db"

    shutil.copy2(db_path, backup_name)

    print("Database backup created successfully!")
    print("Backup file:", backup_name)
else:
    print("Database file not found. Check your project folder.")
