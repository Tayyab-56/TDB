import os
from tdb.ui.repl import REPL

# Cleanup function to remove corrupted index files
def cleanup_corrupted_files():
    data_dir = "data"
    if not os.path.exists(data_dir): # If data directory doesn't exist, nothing to clean up
        return
    for root, dirs, files in os.walk(data_dir):
        for filename in files:
            if filename.endswith('.bpt'):
                filepath = os.path.join(root, filename)
                try:
                    with open(filepath, 'rb') as f: # Check if file is at least 8 bytes (enough for a valid header)
                        if len(f.read(8)) < 8:
                            os.remove(filepath)
                except:
                    try:
                        os.remove(filepath)
                    except:
                        pass

# Main entry point function
def main():
    cleanup_corrupted_files()           # Remove any corrupted index files before starting
    os.makedirs("data", exist_ok=True)  # Ensure data folder exists
    repl = REPL()                       # Start the REPL(the command-line interface)
    repl.run()

# Entry point
if __name__ == "__main__":              # If this script is run directly, execute the main function
    main()