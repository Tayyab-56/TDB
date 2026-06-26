import os
import json
from typing import List, Dict, Any, Optional, Tuple
from .record import RecordManager
from tdb.bplustree.tree import BPlusTree

class Table:
    def __init__(self, name: str, schema: List[tuple], primary_key: str, data_path: str = "data"):
        self.name = name
        self.schema = schema
        self.primary_key = primary_key
        self.data_path = data_path
        self.secondary_indexes: Dict[str, BPlusTree] = {}
        self.index_names: Dict[str, str] = {}
        rec_path = os.path.join(data_path, f"{name}.rec")
        self.record_manager = RecordManager(rec_path)
        pk_index_path = os.path.join(data_path, f"{name}_pk")
        self.index = BPlusTree(pk_index_path)
        self._load_secondary_indexes()
        self._rebuild_if_needed()
    
    def _rebuild_if_needed(self):
        """Rebuild indexes if they are empty but records exist"""
        first_record = self.record_manager.read_record(0, self.schema)
        if first_record:
            pk_value = first_record.get(self.primary_key)
            if pk_value:
                existing = self.index.search(pk_value)
                if not existing:
                    self._rebuild_indexes()
    
    def _rebuild_indexes(self):
        """Rebuild all indexes from existing records"""
        offset = 0
        while True:
            record = self.record_manager.read_record(offset, self.schema)
            if record is None:
                break
            pk_value = record.get(self.primary_key)
            if pk_value is not None:
                existing = self.index.search(pk_value)
                if not existing:
                    self.index.insert(pk_value, offset)
            for col_name, idx in self.secondary_indexes.items():
                col_value = record.get(col_name)
                if col_value is not None:
                    idx.insert(col_value, offset)
            offset = self.record_manager.get_next_offset(offset)
    
    def _load_secondary_indexes(self):
        """Load existing secondary indexes from disk"""
        for filename in os.listdir(self.data_path):
            if filename.startswith(f"{self.name}_idx_") and filename.endswith('.bpt'):
                column = filename.replace(f"{self.name}_idx_", "").replace('.bpt', "")
                try:
                    idx = BPlusTree(os.path.join(self.data_path, filename.replace('.bpt', '')))
                    self.secondary_indexes[column] = idx
                    self.index_names[column] = f"idx_{column}"
                except Exception as e:
                    pass
    
    def insert(self, values: Dict[str, Any]) -> int:
        """Insert a record into the table"""
        pk_value = values.get(self.primary_key)
        if pk_value is None:
            raise ValueError(f"Primary key '{self.primary_key}' is required")
        existing = self.index.search(pk_value)
        if existing:
            raise ValueError(f"Duplicate primary key: {pk_value}")
        record_id = self.record_manager.insert_record(values, self.schema)
        self.index.insert(pk_value, record_id)
        for col_name, idx in self.secondary_indexes.items():
            col_value = values.get(col_name)
            if col_value is not None:
                try:
                    idx.insert(col_value, record_id)
                except:
                    pass
        return pk_value
    
    def select_by_pk(self, pk_value: Any) -> Optional[Dict[str, Any]]:
        """Select a record by primary key"""
        offsets = self.index.search(pk_value)
        if not offsets:
            return None
        return self.record_manager.read_record(offsets[0], self.schema)
    
    def select_by_index(self, column: str, value: Any) -> List[Dict[str, Any]]:
        """Select records using an index"""
        if column == self.primary_key:
            result = self.select_by_pk(value)
            return [result] if result else []
        if column not in self.secondary_indexes:
            return self._full_scan({column: value})
        idx = self.secondary_indexes[column]
        offsets = idx.search(value)
        results = []
        for offset in offsets:
            record = self.record_manager.read_record(offset, self.schema)
            if record:
                results.append(record)
        return results
    
    def range_scan(self, column: str, start: Any, end: Any) -> List[Dict[str, Any]]:
        """Perform a range scan"""
        if column != self.primary_key:
            if column in self.secondary_indexes:
                idx = self.secondary_indexes[column]
                key_values = idx.range_search(start, end)
                results = []
                for key, offset in key_values:
                    record = self.record_manager.read_record(offset, self.schema)
                    if record:
                        results.append(record)
                return results
            else:
                return self._full_scan_range(column, start, end)
        key_values = self.index.range_search(start, end)
        results = []
        for pk, offset in key_values:
            record = self.record_manager.read_record(offset, self.schema)
            if record:
                results.append(record)
        return results
    
    def _full_scan(self, filter_by: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Full table scan"""
        results = []
        offset = 0
        while True:
            record = self.record_manager.read_record(offset, self.schema)
            if record is None:
                break
            if filter_by:
                match = True
                for col, val in filter_by.items():
                    if record.get(col) != val:
                        match = False
                        break
                if match:
                    results.append(record)
            else:
                results.append(record)
            offset = self.record_manager.get_next_offset(offset)
        return results
    
    def _full_scan_range(self, column: str, start: Any, end: Any) -> List[Dict[str, Any]]:
        """Full scan with range filter"""
        results = []
        offset = 0
        while True:
            record = self.record_manager.read_record(offset, self.schema)
            if record is None:
                break
            value = record.get(column)
            if value is not None and start <= value <= end:
                results.append(record)
            offset = self.record_manager.get_next_offset(offset)
        return results
    
    def create_secondary_index(self, column: str, index_name: str = None):
        """Create a secondary B+ Tree index on a column"""
        if column in self.secondary_indexes:
            return
        if index_name is None:
            index_name = f"idx_{column}"
        idx_path = os.path.join(self.data_path, f"{self.name}_idx_{column}")
        idx = BPlusTree(idx_path)
        offset = 0
        while True:
            record = self.record_manager.read_record(offset, self.schema)
            if record is None:
                break
            
            value = record.get(column)
            if value is not None:
                try:
                    idx.insert(value, offset)
                except:
                    pass
            offset = self.record_manager.get_next_offset(offset)
        self.secondary_indexes[column] = idx
        self.index_names[column] = index_name
    
    def get_indexes(self) -> Dict[str, str]:
        """Get all indexes with their names"""
        indexes = {}
        indexes[self.primary_key] = "PRIMARY KEY"
        for col, name in self.index_names.items():
            indexes[col] = name
        return indexes
    
    def save_metadata(self):
        """Save table metadata"""
        metadata = {
            "name": self.name,
            "schema": self.schema,
            "primary_key": self.primary_key,
            "secondary_indexes": list(self.secondary_indexes.keys()),
            "index_names": self.index_names
        }
        meta_file = os.path.join(self.data_path, f"{self.name}.meta")
        with open(meta_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def close(self):
        """Close all resources"""
        try:
            self.record_manager.close()
        except:
            pass
        try:
            self.index.close()
        except:
            pass
        for idx in self.secondary_indexes.values():
            try:
                idx.close()
            except:
                pass
    
    def __repr__(self):
        return f"Table('{self.name}', cols={len(self.schema)})"