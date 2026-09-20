import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def main():
    print("Running Mutual Fund Pipeline...")
    start_time = time.time()
    
    sys.path.insert(0, str(BASE_DIR))
    from clean_data import clean_and_build_database
    
    clean_and_build_database()
    
    elapsed = time.time() - start_time
    print(f"Pipeline finished in {elapsed:.2f} seconds.")

if __name__ == "__main__":
    main()
