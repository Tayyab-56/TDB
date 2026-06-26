import os
import shutil

def cleanup():
    print("=" * 60)
    print("TDB Advanced - Cleanup Tool")
    print("=" * 60)
    print()
    # Delete data directory
    if os.path.exists("data"):
        print("Deleting data directory...")
        shutil.rmtree("data")
        print("  ✓ Removed data/")
    # Delete any stray database files in current directory
    deleted = 0
    for filename in os.listdir("."):
        if filename.endswith(('.bpt', '.rec', '.meta', '.db')):
            try:
                os.remove(filename)
                print(f"  ✓ Removed {filename}")
                deleted += 1
            except:
                pass
    if deleted == 0:
        print("  No stray files found")
    # Create fresh data directory
    os.makedirs("data", exist_ok=True)
    print("\n✓ Created fresh data directory")
    print("\n" + "=" * 60)
    print("Cleanup complete! You can now run TDB.")
    print("=" * 60)

if __name__ == "__main__":
    cleanup()