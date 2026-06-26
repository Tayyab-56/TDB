"""DCL (Data Control Language) Commands - USE, SHOW, EXPLAIN, SAVE"""

from typing import Dict, Any
from tdb.ui.colors import print_success, print_error, print_info
from tdb.ui.display import TableDisplay


class DCLCommands:
    """Handles Data Control Language and utility commands"""
    
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self.display = TableDisplay()
    
    def execute(self, command: Dict[str, Any]) -> bool:
        """Execute DCL/Utility command based on type"""
        cmd_type = command.get("type")
        
        if cmd_type == "use_database":
            return self._use_database(command)
        elif cmd_type == "show_databases":
            return self._show_databases()
        elif cmd_type == "show_tables":
            return self._show_tables()
        elif cmd_type == "show_indexes":
            return self._show_indexes(command)
        elif cmd_type == "explain":
            return self._explain(command)
        elif cmd_type == "save":
            return self._save()
        
        return False
    
    def _use_database(self, command: Dict[str, Any]) -> bool:
        """USE DATABASE command"""
        db_name = command.get("database_name")
        
        if not db_name:
            print_error("Database name required")
            return False
        
        return self.db_manager.use_database(db_name)
    
    def _show_databases(self) -> bool:
        """SHOW DATABASES command"""
        self.db_manager.show_databases()
        return True
    
    def _show_tables(self) -> bool:
        """SHOW TABLES command"""
        self.db_manager.show_tables()
        return True
    
    def _show_indexes(self, command: Dict[str, Any]) -> bool:
        """SHOW INDEXES FROM table command"""
        db = self.db_manager.get_current_db()
        if not db:
            print_error("No database selected")
            return False
        
        table_name = command.get("table_name")
        if not table_name:
            print_error("Table name required")
            return False
        
        table = db.get_table(table_name)
        if not table:
            print_error(f"Table '{table_name}' does not exist")
            return False
        
        self.display.print_index_info(table_name, table.secondary_indexes)
        return True
    
    def _explain(self, command: Dict[str, Any]) -> bool:
        """EXPLAIN command - Shows query execution plan"""
        query = command.get("query", "")
        
        if not query:
            print_error("No query to explain")
            return False
        
        # Parse the query to analyze
        from tdb.sql.parser import SQLParser
        parser = SQLParser()
        
        try:
            parsed = parser.parse(query)
            
            if parsed.get("type") == "select":
                table_ref = parsed.get("table_ref", "")
                condition = parsed.get("condition")
                
                # Determine if index will be used
                if '.' in table_ref:
                    db_name, table_name = table_ref.split('.')
                    if db_name in self.db_manager.databases:
                        db = self.db_manager.databases[db_name]
                    else:
                        print_error(f"Database '{db_name}' does not exist")
                        return False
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
                
                # Build execution plan
                plan = {"type": "select", "children": []}
                
                if condition:
                    cond_type = condition.get("type")
                    column = condition.get("column")
                    
                    if column == table.primary_key:
                        plan["children"].append({
                            "type": "index_scan",
                            "table": table_name,
                            "column": column,
                            "cost": "O(log n)",
                            "estimated_rows": "1 or few"
                        })
                    elif column in table.secondary_indexes:
                        plan["children"].append({
                            "type": "index_scan",
                            "table": table_name,
                            "column": column,
                            "cost": "O(log n)",
                            "estimated_rows": "few"
                        })
                    else:
                        plan["children"].append({
                            "type": "full_scan",
                            "table": table_name,
                            "cost": "O(n)",
                            "estimated_rows": "all rows"
                        })
                else:
                    plan["children"].append({
                        "type": "full_scan",
                        "table": table_name,
                        "cost": "O(n)",
                        "estimated_rows": "all rows"
                    })
                
                self.display.print_query_plan(plan)
                return True
            
            else:
                print_warning("EXPLAIN only works for SELECT queries")
                return False
        
        except Exception as e:
            print_error(f"Failed to explain query: {e}")
            return False
    
    def _save(self) -> bool:
        """SAVE command - Save all databases to disk"""
        self.db_manager.save_all()
        return True

# Helper function for warning display
def print_warning(text: str):
    """Print warning message"""
    from tdb.ui.colors import print_warning as pw
    pw(text)