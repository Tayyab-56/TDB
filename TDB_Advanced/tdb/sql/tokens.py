from enum import Enum
from typing import NamedTuple

class TokenType(Enum):
    """SQL Token Types for lexical analysis"""
    # Database Keywords
    CREATE = "CREATE"
    CREATE_INDEX = "CREATE_INDEX"
    DATABASE = "DATABASE"
    USE = "USE"
    DROP = "DROP"
    SHOW = "SHOW"
    DATABASES = "DATABASES"
    TABLES = "TABLES"
    TABLE = "TABLE"
    INDEXES = "INDEXES"
    INDEX = "INDEX"
    FROM = "FROM"
    ON = "ON"
    # DML Keywords
    INSERT = "INSERT"
    INTO = "INTO"
    VALUES = "VALUES"
    SELECT = "SELECT"
    WHERE = "WHERE"
    BETWEEN = "BETWEEN"
    AND = "AND"
    UPDATE = "UPDATE"
    SET = "SET"
    DELETE = "DELETE"
    # Data Types
    PRIMARY = "PRIMARY"
    KEY = "KEY"
    INT = "INT"
    TEXT = "TEXT"
    FLOAT = "FLOAT"
    BOOL = "BOOL"
    # Utility Keywords
    EXPLAIN = "EXPLAIN"
    SAVE = "SAVE"
    HELP = "HELP"
    EXIT = "EXIT"
    # Operators
    EQ = "="
    NEQ = "!="
    LT = "<"
    GT = ">"
    LTE = "<="
    GTE = ">="
    # Special Characters
    IDENTIFIER = "IDENTIFIER"
    NUMBER = "NUMBER"
    STRING = "STRING"
    STAR = "*"
    COMMA = ","
    LPAREN = "("
    RPAREN = ")"
    SEMICOLON = ";"
    DOT = "."
    EOF = "EOF"

class Token(NamedTuple):
    """SQL Token with type, value, and position"""
    type: TokenType
    value: str
    line: int = 1
    column: int = 1