"""Database Manager - Handles multiple databases"""

import os
import shutil
from typing import Dict, Optional, List
from tdb.storage.database import Database


class DatabaseManager:
    """Manages multiple database instances"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.databases: Dict[str, Database] = {}
        self.current_database: Optional[Database] = None
        self.current_db_name: Optional[str] = None
        
        os.makedirs(self.data_dir, exist_ok=True)
        self._load_all_databases()
    
    def _load_all_databases(self):
        """Load all existing databases from disk"""
        if not os.path.exists(self.data_dir):
            return
        
        for item in os.listdir(self.data_dir):
            db_path = os.path.join(self.data_dir, item)
            if os.path.isdir(db_path) and not item.startswith('.'):
                try:
                    db = Database(item, data_path=db_path)
                    self.databases[item] = db
                except Exception as e:
                    pass
    
    def _get_colors(self):
        from tdb.ui.colors import print_success, print_error, print_warning, print_info, colorize, Colors
        return {
            'print_success': print_success,
            'print_error': print_error,
            'print_warning': print_warning,
            'print_info': print_info,
            'colorize': colorize,
            'Colors': Colors
        }
    
    def create_database(self, db_name: str) -> bool:
        """Create a new database"""
        colors = self._get_colors()
        
        if db_name in self.databases:
            colors['print_error'](f"Database '{db_name}' already exists")
            return False
        
        db_path = os.path.join(self.data_dir, db_name)
        
        try:
            os.makedirs(db_path, exist_ok=True)
            db = Database(db_name, data_path=db_path)
            db.save()
            self.databases[db_name] = db
            colors['print_success'](f"Database '{db_name}' created")
            return True
        except Exception as e:
            colors['print_error'](f"Failed to create database: {e}")
            return False
    
    def use_database(self, db_name: str) -> bool:
        """Switch to a database"""
        colors = self._get_colors()
        
        if db_name not in self.databases:
            colors['print_error'](f"Database '{db_name}' does not exist")
            return False
        
        self.current_database = self.databases[db_name]
        self.current_db_name = db_name
        colors['print_success'](f"Switched to database: {db_name}")
        return True
    
    def drop_database(self, db_name: str) -> bool:
        """Delete a database"""
        colors = self._get_colors()
        
        if db_name not in self.databases:
            colors['print_error'](f"Database '{db_name}' does not exist")
            return False
        
        if db_name == self.current_db_name:
            colors['print_warning'](f"You are currently using database '{db_name}'")
            confirm = input("Are you sure you want to delete it? (yes/no): ").strip().lower()
            if confirm != 'yes':
                colors['print_info']("DROP DATABASE cancelled")
                return False
        
        db_path = os.path.join(self.data_dir, db_name)
        
        try:
            shutil.rmtree(db_path)
            del self.databases[db_name]
            
            if self.current_db_name == db_name:
                self.current_database = None
                self.current_db_name = None
            
            colors['print_success'](f"Database '{db_name}' dropped")
            return True
        except Exception as e:
            colors['print_error'](f"Failed to drop database: {e}")
            return False
    
    def show_databases(self):
        """List all databases"""
        colors = self._get_colors()
        
        if not self.databases:
            from tdb.ui.colors import print_warning
            print_warning("No databases found")
            return
        
        from tdb.ui.colors import print_header
        print_header("Databases")
        
        for db_name in self.databases:
            current_mark = " (current)" if db_name == self.current_db_name else ""
            print(f"  {colors['colorize']('🗄️', colors['Colors'].GREEN)} {colors['colorize'](db_name, colors['Colors'].BOLD_WHITE)}{colors['colorize'](current_mark, colors['Colors'].CYAN)}")
    
    def show_tables(self):
        """Show tables in current database"""
        colors = self._get_colors()
        
        if not self.current_database:
            colors['print_error']("No database selected. Use 'USE DATABASE' first.")
            return
        
        tables = self.current_database.list_tables()
        
        if not tables:
            colors['print_warning'](f"No tables in database '{self.current_db_name}'")
            return
        
        from tdb.ui.colors import print_header
        print_header(f"Tables in {self.current_db_name}")
        
        for table_name in tables:
            table = self.current_database.get_table(table_name)
            if table:
                print(f"  {colors['colorize']('📊', colors['Colors'].GREEN)} {colors['colorize'](table_name, colors['Colors'].BOLD_WHITE)} "
                      f"({len(table.schema)} columns, PK: {table.primary_key})")
    
    def get_table_for_query(self, table_ref: str):
        """Get table for query, supporting database.table syntax"""
        if '.' in table_ref:
            db_name, table_name = table_ref.split('.')
            if db_name not in self.databases:
                from tdb.ui.colors import print_error
                print_error(f"Database '{db_name}' does not exist")
                return None, None
            db = self.databases[db_name]
            table = db.get_table(table_name)
            return db, table
        else:
            if not self.current_database:
                from tdb.ui.colors import print_error
                print_error("No database selected")
                return None, None
            table = self.current_database.get_table(table_ref)
            return self.current_database, table
    
    def save_all(self):
        """Save all databases"""
        colors = self._get_colors()
        
        for db_name, db in self.databases.items():
            try:
                db.save()
            except Exception as e:
                colors['print_error'](f"Failed to save '{db_name}': {e}")
        
        colors['print_success']("All databases saved")
    
    def get_current_db_name(self) -> Optional[str]:
        return self.current_db_name
    
    def get_current_db(self) -> Optional[Database]:
        return self.current_database