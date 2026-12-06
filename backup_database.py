import shutil
import os
from datetime import datetime

db_path = "instance/skincare.db"

if not os.path.exists(db_path):
    print("Database not found!")
else:
    backup_name = "instance/skincare_backup_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".db"

    shutil.copy2(db_path, backup_name)

    print("Database backup created successfully!")
    print("Backup location:", backup_name)