from typing import Dict, Any
from tdb.utils.converters import ValueValidator

class QueryExecutor:
    """Executes SQL commands on the database manager"""
    def __init__(self, db_manager):
        self.db_manager = db_manager
        self._display = None
    
    def _get_display(self):
        if self._display is None:
            from tdb.ui.display import TableDisplay
            self._display = TableDisplay()
        return self._display
    
    def _get_colors(self):
        from tdb.ui.colors import print_success, print_error, print_info
        return {'print_success': print_success, 'print_error': print_error, 'print_info': print_info}
    
    def execute(self, command: Dict[str, Any]) -> Any:
        cmd_type = command.get("type")
        if cmd_type == "create_database":
            return self.db_manager.create_database(command.get("database_name"))
        elif cmd_type == "use_database":
            return self.db_manager.use_database(command.get("database_name"))
        elif cmd_type == "drop_database":
            return self._execute_drop_database(command)
        elif cmd_type == "drop_table":
            return self._execute_drop_table(command)
        elif cmd_type == "show_databases":
            return self.db_manager.show_databases()
        elif cmd_type == "show_tables":
            return self.db_manager.show_tables()
        elif cmd_type == "show_indexes":
            return self._execute_show_indexes(command)
        elif cmd_type == "create_table":
            return self._execute_create_table(command)
        elif cmd_type == "insert":
            return self._execute_insert(command)
        elif cmd_type == "select":
            return self._execute_select(command)
        elif cmd_type == "create_index":
            return self._execute_create_index(command)
        elif cmd_type == "explain":
            return self._execute_explain(command)
        elif cmd_type == "save":
            return self.db_manager.save_all()
        else:
            return None
    
    def _execute_create_table(self, command: Dict) -> bool:
        colors = self._get_colors()
        db = self.db_manager.get_current_db()
        if not db:
            colors['print_error']("No database selected")
            return False
        try:
            db.create_table(
                command.get("table_name"),
                command.get("columns", []),
                command.get("primary_key")
            )
            colors['print_success'](f"Table '{command.get('table_name')}' created")
            return True
        except Exception as e:
            colors['print_error'](str(e))
            return False
    
    def _execute_insert(self, command: Dict) -> bool:
        colors = self._get_colors()
        db = self.db_manager.get_current_db()# Check if a database is currently selected
        if not db:
            colors['print_error']("No database selected")
            return False
        table_name = command.get("table_name")# Get the table name from the command
        table = db.get_table(table_name)
        if not table:
            colors['print_error'](f"Table '{table_name}' does not exist")
            return False
        values = command.get("values", [])
        schema_columns = [col[0] for col in table.schema]
        if len(values) != len(schema_columns):
            colors['print_error'](f"Expected {len(schema_columns)} values, got {len(values)}")
            return False
        for i, col_name in enumerate(schema_columns):
            col_type = table.schema[i][1]
            if not ValueValidator.validate_type(values[i], col_type):
                colors['print_error'](f"Invalid type for column '{col_name}'. Expected {col_type}")
                return False
        values_dict = {}
        for i, col_name in enumerate(schema_columns):
            values_dict[col_name] = values[i]
        try:
            pk_value = table.insert(values_dict)
            colors['print_success'](f"Inserted record with {table.primary_key} = {pk_value}")
            return True
        except Exception as e:
            colors['print_error'](str(e))
            return False
    
    def _execute_select(self, command: Dict) -> bool:
        colors = self._get_colors()
        display = self._get_display()
        
        table_ref = command.get("table_ref")
        condition = command.get("condition")
        
        if '.' in table_ref:
            db_name, table_name = table_ref.split('.')
            if db_name not in self.db_manager.databases:
                colors['print_error'](f"Database '{db_name}' does not exist")
                return False
            db = self.db_manager.databases[db_name]
        else:
            db = self.db_manager.get_current_db()
            table_name = table_ref
        
        if not db:
            colors['print_error']("No database selected")
            return False
        
        table = db.get_table(table_name)
        if not table:
            colors['print_error'](f"Table '{table_name}' does not exist")
            return False
        
        try:
            # Get all rows
            all_rows = table._full_scan()
            unique_rows = {}
            
            for row in all_rows:
                pk = row.get(table.primary_key)
                if pk is not None and pk not in unique_rows:
                    unique_rows[pk] = row
            
            results = list(unique_rows.values())
            
            # Apply filter condition
            if condition:
                from tdb.utils.converters import QueryHelper
                results = [r for r in results if QueryHelper.evaluate_condition(r, condition)]
            
            if results:
                display.print_table(results)
            else:
                colors['print_info']("No rows returned")
            
            return True
        
        except Exception as e:
            colors['print_error'](f"Query failed: {e}")
            return False
    
    def _execute_drop_database(self, command: Dict) -> bool:
        colors = self._get_colors()
        db_name = command.get("database_name")
        return self.db_manager.drop_database(db_name)
    
    def _execute_drop_table(self, command: Dict) -> bool:
        colors = self._get_colors()
        
        db = self.db_manager.get_current_db()
        if not db:
            colors['print_error']("No database selected")
            return False
        
        table_name = command.get("table_name")
        
        if table_name not in db.tables:
            colors['print_error'](f"Table '{table_name}' does not exist")
            return False
        
        try:
            db.tables[table_name].close()
            del db.tables[table_name]
            colors['print_success'](f"Table '{table_name}' dropped")
            return True
        except Exception as e:
            colors['print_error'](f"Failed to drop table: {e}")
            return False
    
    def _execute_show_indexes(self, command: Dict) -> bool:
        colors = self._get_colors()
        display = self._get_display()
        
        db = self.db_manager.get_current_db()
        if not db:
            colors['print_error']("No database selected")
            return False
        
        table_name = command.get("table_name")
        table = db.get_table(table_name)
        
        if not table:
            colors['print_error'](f"Table '{table_name}' does not exist")
            return False
        
        display.print_index_info(table_name, table)
        return True
    
    def _execute_create_index(self, command: Dict) -> bool:
        colors = self._get_colors()
        
        db = self.db_manager.get_current_db()
        if not db:
            colors['print_error']("No database selected")
            return False
        
        table = db.get_table(command.get("table_name"))
        if not table:
            colors['print_error'](f"Table '{command.get('table_name')}' does not exist")
            return False
        
        try:
            table.create_secondary_index(command.get("column"), command.get("index_name"))
            colors['print_success'](f"Index '{command.get('index_name')}' created on {command.get('table_name')}({command.get('column')})")
            return True
        except Exception as e:
            colors['print_error'](str(e))
            return False
    
    def _execute_explain(self, command: Dict) -> bool:
        display = self._get_display()
        plan = {"type": "full_scan", "table": "unknown", "cost": "O(n)"}
        display.print_query_plan(plan)
        return True