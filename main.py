import os
import sys
import json

from config import OUTPUT_FORMATS
from db_ops import init_db
from file_processing import process_file
from ui import create_gui


if __name__ == "__main__":
    init_db()

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        output_format = sys.argv[2] if len(sys.argv) > 2 else 'txt'
        custom_name = sys.argv[3] if len(sys.argv) > 3 else ""
        tags = sys.argv[4] if len(sys.argv) > 4 else ""
        description = sys.argv[5] if len(sys.argv) > 5 else ""
        force_ocr = len(sys.argv) > 6 and sys.argv[6].lower() == 'true'

        if not os.path.exists(file_path):
            print("File not found")
            sys.exit(1)

        result = process_file(file_path, output_format, custom_name, tags, description, force_ocr)
        print(json.dumps(result, indent=2))

    else:
        create_gui()