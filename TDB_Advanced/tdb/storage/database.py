"""Database - Manages a single database with multiple tables"""

import os
from typing import Dict, Optional, List
from .table import Table
from tdb.utils.helpers import load_json, save_json, ensure_dir


class Database:
    """Represents a single database with multiple tables"""
    
    def __init__(self, name: str, data_path: str = None):
        self.name = name
        self.tables: Dict[str, Table] = {}
        
        if data_path:
            self.data_path = data_path
        else:
            self.data_path = os.path.join("data", name)
        
        ensure_dir(self.data_path)
        self._load_tables()
    
    def _load_tables(self):
        """Load all existing tables from disk"""
        if not os.path.exists(self.data_path):
            return
        
        for filename in os.listdir(self.data_path):
            if filename.endswith('.rec'):
                table_name = filename[:-4]
                meta_file = os.path.join(self.data_path, f"{table_name}.meta")
                
                metadata = load_json(meta_file)
                if metadata:
                    schema = metadata.get('schema', [])
                    primary_key = metadata.get('primary_key', 'id')
                    table = Table(table_name, schema, primary_key, self.data_path)
                    self.tables[table_name] = table
    
    def create_table(self, name: str, schema: List[tuple], primary_key: str) -> Table:
        """Create a new table"""
        if name in self.tables:
            raise ValueError(f"Table '{name}' already exists")
        
        table = Table(name, schema, primary_key, data_path=self.data_path)
        self.tables[name] = table
        table.save_metadata()
        return table
    
    def get_table(self, name: str) -> Optional[Table]:
        return self.tables.get(name)
    
    def list_tables(self) -> List[str]:
        return list(self.tables.keys())
    
    def drop_table(self, name: str) -> bool:
        """Delete a table"""
        if name not in self.tables:
            return False
        
        try:
            self.tables[name].close()
            # Delete table files
            base_path = os.path.join(self.data_path, name)
            for ext in ['.rec', '.meta', '_pk.bpt']:
                file_path = f"{base_path}{ext}"
                if os.path.exists(file_path):
                    os.remove(file_path)
            
            # Delete index files
            for filename in os.listdir(self.data_path):
                if filename.startswith(f"{name}_idx_") and filename.endswith('.bpt'):
                    os.remove(os.path.join(self.data_path, filename))
            
            del self.tables[name]
            return True
        except:
            return False
    
    def save(self):
        """Save all tables using JSON helper"""
        for table in self.tables.values():
            try:
                table.save_metadata()
            except Exception as e:
                print(f"Warning: Could not save table {table.name}: {e}")
    
    def load(self):
        """Load - already handled in __init__"""
        pass
    
    def close(self):
        for table in self.tables.values():
            try:
                table.close()
            except:
                pass
    
    def __repr__(self):
        return f"Database('{self.name}', tables={len(self.tables)})"