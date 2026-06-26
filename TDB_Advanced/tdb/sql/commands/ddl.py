"""DDL (Data Definition Language) Commands - CREATE, ALTER, DROP"""

from typing import Dict, Any, List, Tuple
from tdb.ui.colors import print_success, print_error


class DDLCommands:
    """Handles Data Definition Language commands"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
    
    def execute(self, command: Dict[str, Any]) -> bool:
        """Execute DDL command based on type"""
        cmd_type = command.get("type")
        
        if cmd_type == "create_database":
            return self._create_database(command)
        elif cmd_type == "create_table":
            return self._create_table(command)
        elif cmd_type == "drop_database":
            return self._drop_database(command)
        elif cmd_type == "create_index":
            return self._create_index(command)
        
        return False
    
    def _create_database(self, command: Dict[str, Any]) -> bool:
        """CREATE DATABASE command"""
        db_name = command.get("database_name")
        
        if not db_name:
            print_error("Database name required")
            return False
        
        return self.db_manager.create_database(db_name)
    
    def _create_table(self, command: Dict[str, Any]) -> bool:
        """CREATE TABLE command"""
        db = self.db_manager.get_current_db()
        if not db:
            print_error("No database selected. Use USE DATABASE first.")
            return False
        
        table_name = command.get("table_name")
        columns = command.get("columns", [])
        primary_key = command.get("primary_key")
        
        if not table_name or not columns:
            print_error("Invalid CREATE TABLE syntax")
            return False
        
        try:
            db.create_table(table_name, columns, primary_key)
            print_success(f"Table '{table_name}' created")
            return True
        except Exception as e:
            print_error(str(e))
            return False
    
    def _drop_database(self, command: Dict[str, Any]) -> bool:
        """DROP DATABASE command"""
        db_name = command.get("database_name")
        
        if not db_name:
            print_error("Database name required")
            return False
        
        return self.db_manager.drop_database(db_name)
    
    def _create_index(self, command: Dict[str, Any]) -> bool:
        """CREATE INDEX command"""
        db = self.db_manager.get_current_db()
        if not db:
            print_error("No database selected")
            return False
        
        table_name = command.get("table_name")
        column = command.get("column")
        index_name = command.get("index_name")
        
        table = db.get_table(table_name)
        if not table:
            print_error(f"Table '{table_name}' does not exist")
            return False
        
        try:
            table.create_secondary_index(column)
            print_success(f"Index '{index_name}' created on {table_name}({column})")
            return True
        except Exception as e:
            print_error(str(e))
            return False
    
    def _drop_table(self, command: Dict[str, Any]) -> bool:
        """DROP TABLE command"""
        db = self.db_manager.get_current_db()
        if not db:
            print_error("No database selected")
            return False
        
        table_name = command.get("table_name")
        
        try:
            db.drop_table(table_name)
            print_success(f"Table '{table_name}' dropped")
            return True
        except Exception as e:
            print_error(str(e))
            return False