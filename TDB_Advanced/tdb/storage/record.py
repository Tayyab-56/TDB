import struct
import os
from typing import Dict, Any, List, Optional, Tuple
from tdb.utils.converters import TypeConverter, ValueValidator

class Record:
    """Represents a single database record"""
    def __init__(self, offset: int, values: Dict[str, Any]):
        self.offset = offset
        self.values = values
    
    def get(self, key: str, default=None):
        return self.values.get(key, default)
    
    def __repr__(self):
        return f"Record(offset={self.offset}, values={self.values})"

class RecordManager:
    """Manages record storage on disk"""
    def __init__(self, filename: str):
        self.filename = filename
        self.file = None
        self._open_file()
    
    def _open_file(self):
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)
        self.file = open(self.filename, 'a+b')
    
    def insert_record(self, values: Dict[str, Any], schema: List[Tuple[str, str]]) -> int:
        """Insert a record and return its offset"""
        converted_values = {}
        for col_name, col_type in schema:
            value = values.get(col_name)
            converted_values[col_name] = TypeConverter.to_db_type(value, col_type)
        data = self._serialize_record(converted_values, schema)
        self.file.seek(0, 2)
        offset = self.file.tell()
        self.file.write(struct.pack('>I', len(data)))
        self.file.write(data)
        self.file.flush()
        return offset
    
    def read_record(self, offset: int, schema: List[Tuple[str, str]]) -> Optional[Dict[str, Any]]:
        """Read a record from disk"""
        if offset is None or offset < 0:
            return None
        try:
            self.file.seek(offset)
            length_data = self.file.read(4)
            if not length_data or len(length_data) < 4:
                return None
            length = struct.unpack('>I', length_data)[0]
            if length == 0 or length > 10000:
                return None
            data = self.file.read(length)
            if len(data) < length:
                return None
            return self._deserialize_record(data, schema)
        except Exception:
            return None
    
    def _serialize_record(self, values: Dict[str, Any], schema: List[Tuple[str, str]]) -> bytes:
        """Convert record to bytes for disk storage"""
        data = bytearray()
        for col_name, col_type in schema:
            value = values.get(col_name)
            if col_type == 'int':
                data.extend(struct.pack('>q', value if value is not None else 0))
            elif col_type == 'str':
                val_str = value if value is not None else ''
                encoded = val_str.encode('utf-8')
                data.extend(struct.pack('>H', len(encoded)))
                data.extend(encoded)
            elif col_type == 'float':
                data.extend(struct.pack('>d', value if value is not None else 0.0))
            elif col_type == 'bool':
                data.extend(struct.pack('>?', value if value is not None else False))
            else:
                val_str = str(value) if value is not None else ''
                encoded = val_str.encode('utf-8')
                data.extend(struct.pack('>H', len(encoded)))
                data.extend(encoded)
        return bytes(data)
    
    def _deserialize_record(self, data: bytes, schema: List[Tuple[str, str]]) -> Dict[str, Any]:
        """Convert bytes back to record dictionary"""
        offset = 0
        values = {}
        for col_name, col_type in schema:
            if offset >= len(data):
                values[col_name] = None
                continue
            if col_type == 'int':
                if offset + 8 <= len(data):
                    value = struct.unpack('>q', data[offset:offset+8])[0]
                    offset += 8
                else:
                    value = 0
                values[col_name] = value
            elif col_type == 'str':
                if offset + 2 <= len(data):
                    length = struct.unpack('>H', data[offset:offset+2])[0]
                    offset += 2
                    if offset + length <= len(data):
                        value = data[offset:offset+length].decode('utf-8')
                        offset += length
                    else:
                        value = ''
                else:
                    value = ''
                values[col_name] = value
            elif col_type == 'float':
                if offset + 8 <= len(data):
                    value = struct.unpack('>d', data[offset:offset+8])[0]
                    offset += 8
                else:
                    value = 0.0
                values[col_name] = value
            elif col_type == 'bool':
                if offset + 1 <= len(data):
                    value = struct.unpack('>?', data[offset:offset+1])[0]
                    offset += 1
                else:
                    value = False
                values[col_name] = value
            else:
                if offset + 2 <= len(data):
                    length = struct.unpack('>H', data[offset:offset+2])[0]
                    offset += 2
                    if offset + length <= len(data):
                        value = data[offset:offset+length].decode('utf-8')
                        offset += length
                    else:
                        value = ''
                else:
                    value = ''
                values[col_name] = value
        for col_name, col_type in schema:
            if values.get(col_name) is not None:
                values[col_name] = TypeConverter.from_db_type(values[col_name], col_type)
        return values
    
    def get_next_offset(self, current_offset: int) -> int:
        """Get the offset of the next record"""
        try:
            self.file.seek(current_offset)
            length_data = self.file.read(4)
            if not length_data or len(length_data) < 4:
                return -1
            length = struct.unpack('>I', length_data)[0]
            if length == 0:
                return self.get_next_offset(current_offset + 4)
            return current_offset + 4 + length
        except Exception:
            return -1
    
    def close(self):
        if self.file and not self.file.closed:
            self.file.flush()
            self.file.close()
    
    def __del__(self):
        try:
            self.close()
        except:
            pass