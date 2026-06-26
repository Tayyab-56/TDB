import sys

class REPL:
    def __init__(self):
        # Delayed imports to avoid circular import issues which make it faster to start REPL and only load components when needed
        from tdb.core.database_manager import DatabaseManager
        from tdb.sql.parser import SQLParser
        from tdb.core.query_executor import QueryExecutor
        from tdb.ui.display import TableDisplay
        from tdb.ui.colors import Colors, colorize, print_header, print_success, print_error, print_warning, print_info
        # Initialize components after imports which will be used in REPL
        self.db_manager = DatabaseManager()
        self.parser = SQLParser()
        self.executor = QueryExecutor(self.db_manager)
        self.display = TableDisplay()
        self.Colors = Colors
        self.colorize = colorize
        self.print_header = print_header
        self.print_success = print_success
        self.print_error = print_error
        self.print_warning = print_warning
        self.print_info = print_info
        self.running = True
    
    def show_banner(self):              # Display a colorful banner when REPL starts
        banner = f"""
                {self.Colors.CYAN}{self.Colors.BOLD}
                    ╔═══════════════════════════════════════════════════════════╗
                    ║                                                           ║
                    ║   ████████╗██████╗ ██████╗                                ║
                    ║   ╚══██╔══╝██╔══██╗██╔══██╗                               ║
                    ║      ██║   ██║  ██║██████╔╝                               ║
                    ║      ██║   ██║  ██║██╔══██╗                               ║
                    ║      ██║   ██████╔╝██████╔╝                               ║
                    ║      ╚═╝   ╚═════╝ ╚═════╝                                ║
                    ║                                                           ║
                    ║         Advanced Database with B+ Tree Indexing           ║
                    ║                     Version 3.0                           ║
                    ║              (Real SQL Database Syntax)                   ║
                    ║                                                           ║
                    ╚═══════════════════════════════════════════════════════════╝
                {self.Colors.RESET}
                """
        print(banner)               # Display banner with colors and formatting
        self.print_info("Database engine with B+ Tree persistent storage")
        self.print_info("Real SQL syntax: CREATE/USE/DROP DATABASE, SELECT * FROM db.table\n")
        self.db_manager.show_databases()  # Show existing databases on startup
        current_db = self.db_manager.get_current_db_name() # Show current database or prompt to create/use one
        if not current_db:
            self.print_info("💡 Type 'CREATE DATABASE <name>;' to create a database")
            self.print_info("💡 Type 'USE DATABASE <name>;' to use an existing database\n")
        else:
            self.print_info(f"💡 Current database: {current_db}\n")
    
    def show_help(self):                # Display help information about supported SQL commands
        self.print_header("SQL Commands Reference")
        commands = [
            ("CREATE DATABASE school;", "Create a new database"),
            ("USE DATABASE school;", "Switch to a database"),
            ("DROP DATABASE school;", "Delete a database"),
            ("SHOW DATABASES;", "List all databases"),
            ("CREATE TABLE students (id INT PRIMARY KEY, name TEXT, age INT);", "Create table"),
            ("SHOW TABLES;", "List tables in current DB"),
            ("DROP TABLE students;", "Delete a table"),
            ("INSERT INTO students VALUES (1, 'Alice', 25);", "Insert a record"),
            ("SELECT * FROM students;", "Select all records"),
            ("SELECT * FROM students WHERE age = 25;", "Select with condition"),
            ("SELECT * FROM students WHERE id BETWEEN 1 AND 10;", "Range scan"),
            ("SELECT * FROM school.students;", "Cross-database query"),
            ("CREATE INDEX idx_name ON students(name);", "Create secondary index"),
            ("SHOW INDEXES FROM students;", "Show table indexes"),
            ("EXPLAIN SELECT * FROM students;", "Show query execution plan"),
            ("SAVE;", "Save all databases to disk"),
            ("HELP;", "Show this help"),
            ("EXIT;", "Exit TDB"),
        ]
        for syntax, desc in commands:
            print(f"  {self.colorize(syntax.ljust(45), self.Colors.CYAN)} {self.colorize(desc, self.Colors.DIM)}")
        print("\n" + self.colorize("💡 Tips:", self.Colors.BOLD_YELLOW)) # showing Tips for TDB Query
        print(self.colorize("  • Always end SQL statements with semicolon (;)", self.Colors.DIM))
        print(self.colorize("  • Use 'database.table' for cross-database queries", self.Colors.DIM))
        print(self.colorize("  • PRIMARY KEY automatically creates B+ Tree index", self.Colors.GREEN))
        print(self.colorize("  • Use EXPLAIN to see if index is being used", self.Colors.CYAN))
        print()
    
    def run(self):                      # Main REPL loop to read user input, parse, execute and display results
        self.show_banner()
        while self.running:
            try:
                current_db = self.db_manager.get_current_db_name()
                if current_db:
                    prompt = (self.colorize(f"{current_db}", self.Colors.BOLD_MAGENTA) + 
                             self.colorize("@", self.Colors.CYAN) + 
                             self.colorize("tdb", self.Colors.BOLD_GREEN) + 
                             self.colorize("> ", self.Colors.CYAN))
                else:
                    prompt = self.colorize("tdb", self.Colors.BOLD_GREEN) + self.colorize("> ", self.Colors.CYAN)
                cmd = input(prompt).strip()             # Show "tdb> " prompt and read user input
                if not cmd:
                    continue
                if cmd.lower() in ['exit', 'quit']:     # Allow user to exit with 'EXIT' or 'QUIT' command
                    self._save_and_exit()
                    break
                elif cmd.lower() == 'help':             # If user types 'help' without semicolon, show help immediately
                    self.show_help()
                    continue
                if not cmd.endswith(';'):               # Ensure SQL statements end with semicolon
                    self.print_error("SQL statements must end with semicolon (;)")
                    continue
                try:
                    command = self.parser.parse(cmd)
                    result = self.executor.execute(command)
                    if command.get("type") == "help":
                        self.show_help()
                except Exception as e:
                    self.print_error(str(e))
            except KeyboardInterrupt:    # Handle Ctrl+C gracefully to allow user to exit or continue
                print("\n")
                self.print_warning("Press Ctrl+C again or type 'EXIT;' to quit")
            except EOFError:
                self._save_and_exit()
                break
    
    def _save_and_exit(self):           # Function to save all databases before exiting the REPL
        self.print_info("Saving all databases...")
        self.db_manager.save_all()
        self.print_success("Goodbye! 👋")
        self.running = False