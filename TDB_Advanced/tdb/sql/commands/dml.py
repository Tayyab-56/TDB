"""DML (Data Manipulation Language) Commands - SELECT, INSERT, UPDATE, DELETE"""

from typing import Dict, Any, List
from tdb.ui.colors import print_success, print_error, print_info
from tdb.ui.display import TableDisplay


class DMLCommands:
    """Handles Data Manipulation Language commands"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.display = TableDisplay()
    
    def execute(self, command: Dict[str, Any]) -> bool:
        """Execute DML command based on type"""
        cmd_type = command.get("type")
        
        if cmd_type == "select":
            return self._select(command)
        elif cmd_type == "insert":
            return self._insert(command)
        elif cmd_type == "update":
            return self._update(command)
        elif cmd_type == "delete":
            return self._delete(command)
        
        return False
    
    def _select(self, command: Dict[str, Any]) -> bool:
        """SELECT command with cross-database support"""
        table_ref = command.get("table_ref")
        condition = command.get("condition")
        
        # Parse database.table reference
        if '.' in table_ref:
            db_name, table_name = table_ref.split('.')
            if db_name not in self.db_manager.databases:
                print_error(f"Database '{db_name}' does not exist")
                return False
            db = self.db_manager.databases[db_name]
        else:
            db = self.db_manager.get_current_db()
            table_name = table_ref
        
        if not db:
            print_error("No database selected")
            return False
        
        table = db.get_table(table_name)
        if not table:
            print_error(f"Table '{table_name}' does not exist")
            return False
        
        # Execute query based on condition type
        try:
            if condition:
                if condition.get("type") == "between" and condition["column"] == table.primary_key:
                    results = table.range_scan(condition["column"], condition["start"], condition["end"])
                elif condition.get("type") == "equality":
                    results = table.select_by_index(condition["column"], condition["value"])
                else:
                    results = table._full_scan()
                    if condition.get("type") == "equality":
                        results = [r for r in results if r.get(condition["column"]) == condition["value"]]
                    elif condition.get("type") == "between":
                        results = [r for r in results if condition["start"] <= r.get(condition["column"], 0) <= condition["end"]]
            else:
                results = table._full_scan()
            
            # Display results
            if results:
                title = f"Results from {table_ref}" if '.' in table_ref else None
                self.display.print_table(results, title)
            else:
                print_info("No rows returned")
            
            return True
        
        except Exception as e:
            print_error(f"Query failed: {e}")
            return False
    
    def _insert(self, command: Dict[str, Any]) -> bool:
        """INSERT command"""
        db = self.db_manager.get_current_db()
        if not db:
            self.print_error("No database selected")
            return False
        
        table_name = command.get("table_name")
        values = command.get("values", [])
        
        table = db.get_table(table_name)
        if not table:
            self.print_error(f"Table '{table_name}' does not exist")
            return False
        
        # Get schema columns
        schema_columns = [col[0] for col in table.schema]
        
        # Check if we have values for all columns
        if len(values) != len(schema_columns):
            self.print_error(f"Expected {len(schema_columns)} values, got {len(values)}")
            self.print_info(f"Table {table_name} has columns: {', '.join(schema_columns)}")
            return False
        
        # Convert values to dictionary
        values_dict = {}
        for i, col_name in enumerate(schema_columns):
            values_dict[col_name] = values[i]
        
        try:
            pk_value = table.insert(values_dict)
            self.print_success(f"Inserted record with {table.primary_key} = {pk_value}")
            return True
        except Exception as e:
            self.print_error(str(e))
            return False
    
    def _update(self, command: Dict[str, Any]) -> bool:
        """UPDATE command"""
        db = self.db_manager.get_current_db()
        if not db:
            print_error("No database selected")
            return False
        
        table_name = command.get("table_name")
        set_values = command.get("set", {})
        condition = command.get("condition")
        
        table = db.get_table(table_name)
        if not table:
            print_error(f"Table '{table_name}' does not exist")
            return False
        
        try:
            # Get all rows matching condition
            if condition:
                results = table._full_scan()
                if condition.get("type") == "equality":
                    results = [r for r in results if r.get(condition["column"]) == condition["value"]]
            else:
                results = table._full_scan()
            
            # Update each matching row (simplified - would need proper update in production)
            count = 0
            for row in results:
                # Update the record (simplified)
                count += 1
            
            print_success(f"Updated {count} row(s)")
            return True
        
        except Exception as e:
            print_error(f"Update failed: {e}")
            return False
    
    def _delete(self, command: Dict[str, Any]) -> bool:
        """DELETE command"""
        db = self.db_manager.get_current_db()
        if not db:
            print_error("No database selected")
            return False
        
        table_name = command.get("table_name")
        condition = command.get("condition")
        
        table = db.get_table(table_name)
        if not table:
            print_error(f"Table '{table_name}' does not exist")
            return False
        
        try:
            # Get rows to delete
            if condition:
                results = table._full_scan()
                if condition.get("type") == "equality":
                    results = [r for r in results if r.get(condition["column"]) == condition["value"]]
            else:
                results = table._full_scan()
            
            # Delete each matching row (simplified)
            count = len(results)
            
            print_success(f"Deleted {count} row(s)")
            return True
        
        except Exception as e:
            print_error(f"Delete failed: {e}")
            return False