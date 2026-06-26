from typing import Any, Optional
import datetime

class TypeConverter:
    @staticmethod
    def to_db_type(value: Any, target_type: str) -> Any:
        """Convert Python value to database type"""
        if value is None:
            return None
        converters = {
            'int': TypeConverter.to_int,
            'str': TypeConverter.to_str,
            'float': TypeConverter.to_float,
            'bool': TypeConverter.to_bool,
            'date': TypeConverter.to_date
        }
        converter = converters.get(target_type, str)
        return converter(value)
    
    @staticmethod
    def from_db_type(value: Any, source_type: str) -> Any:
        """Convert database value to Python type"""
        if value is None:
            return None
        converters = {
            'int': lambda v: int(v) if v is not None else 0,
            'str': lambda v: str(v) if v is not None else '',
            'float': lambda v: float(v) if v is not None else 0.0,
            'bool': lambda v: bool(v) if v is not None else False,
            'date': TypeConverter.parse_date
        }
        converter = converters.get(source_type, lambda v: v)
        return converter(value)
    
    @staticmethod
    def to_int(value: Any) -> int:
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        if isinstance(value, str):
            try:
                return int(value)
            except ValueError:
                return 0
        if isinstance(value, bool):
            return 1 if value else 0
        return 0
    
    @staticmethod
    def to_str(value: Any) -> str:
        return '' if value is None else str(value)
    
    @staticmethod
    def to_float(value: Any) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            try:
                return float(value)
            except ValueError:
                return 0.0
        return 0.0
    
    @staticmethod
    def to_bool(value: Any) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, (int, float)):
            return bool(value)
        if isinstance(value, str):
            return value.lower() in ('true', '1', 'yes', 'on', 'y')
        return False
    
    @staticmethod
    def to_date(value: Any) -> Optional[str]:
        if isinstance(value, datetime.date):
            return value.isoformat()
        if isinstance(value, str):
            date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%Y%m%d']
            for fmt in date_formats:
                try:
                    dt = datetime.datetime.strptime(value, fmt)
                    return dt.date().isoformat()
                except ValueError:
                    continue
        return None
    
    @staticmethod
    def parse_date(value: Any) -> Optional[datetime.date]:
        """Parse date string to date object"""
        if isinstance(value, datetime.date):
            return value
        if isinstance(value, str):
            try:
                return datetime.datetime.strptime(value, '%Y-%m-%d').date()
            except ValueError:
                pass
        return None

class ValueValidator:
    @staticmethod
    def validate_type(value: Any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        if value is None:
            return True
        validators = {
            'int': lambda v: isinstance(v, int) or (isinstance(v, str) and v.lstrip('-').isdigit()),
            'str': lambda v: isinstance(v, str),
            'float': lambda v: isinstance(v, (int, float)) or ValueValidator._is_float(v),
            'bool': lambda v: isinstance(v, bool) or (isinstance(v, str) and v.lower() in ('true', 'false', '1', '0')),
            'date': lambda v: isinstance(v, (datetime.date, str))
        }
        
        validator = validators.get(expected_type, lambda v: True)
        return validator(value)
    
    @staticmethod
    def _is_float(value: str) -> bool:
        """Check if string can be converted to float"""
        try:
            float(value)
            return True
        except ValueError:
            return False