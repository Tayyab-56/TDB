import re
from typing import List, Dict, Any, Tuple
from .tokens import TokenType, Token
from tdb.utils.helpers import convert_value

class SQLParser:
    """Parses SQL statements into executable command structures"""
    def __init__(self):
        self.tokens: List[Token] = []
        self.position = 0
    
    def parse(self, sql: str) -> Dict[str, Any]:
        """Parse SQL statement and return command dictionary"""
        sql = sql.strip().rstrip(';')
        if not sql:
            return {"type": "empty"}
        self.tokens = self._tokenize(sql)
        self.position = 0
        if not self.tokens:
            return {"type": "empty"}
        if len(self.tokens) >= 2:
            first_two = ' '.join([t.value.upper() for t in self.tokens[:2]])
            if first_two == 'CREATE INDEX':
                return self._parse_create_index()
        first_token = self.tokens[0]
        if first_token.type == TokenType.CREATE:
            return self._parse_create()
        elif first_token.type == TokenType.USE:
            return self._parse_use()
        elif first_token.type == TokenType.DROP:
            return self._parse_drop()
        elif first_token.type == TokenType.SHOW:
            return self._parse_show()
        elif first_token.type == TokenType.INSERT:
            return self._parse_insert()
        elif first_token.type == TokenType.SELECT:
            return self._parse_select()
        elif first_token.type == TokenType.UPDATE:
            return {"type": "update", "message": "UPDATE not yet implemented"}
        elif first_token.type == TokenType.DELETE:
            return {"type": "delete", "message": "DELETE not yet implemented"}
        elif first_token.type == TokenType.EXPLAIN:
            return self._parse_explain()
        elif first_token.type == TokenType.SAVE:
            return {"type": "save"}
        elif first_token.type == TokenType.HELP:
            return {"type": "help"}
        elif first_token.type == TokenType.EXIT:
            return {"type": "exit"}
        else:
            raise ValueError(f"Unknown command: {first_token.value}")
    
    def _tokenize(self, sql: str) -> List[Token]:
        """Convert SQL string to list of tokens"""
        tokens = []
        i = 0
        line = 1
        col = 1
        n = len(sql)
        while i < n:
            char = sql[i]
            if char.isspace():
                if char == '\n':
                    line += 1
                    col = 1
                else:
                    col += 1
                i += 1
                continue
            if char == '-' and i + 1 < n and sql[i + 1] == '-':
                while i < n and sql[i] != '\n':
                    i += 1
                continue
            if char == '/' and i + 1 < n and sql[i + 1] == '*':
                i += 2
                while i + 1 < n:
                    if sql[i] == '*' and sql[i + 1] == '/':
                        i += 2
                        break
                    if sql[i] == '\n':
                        line += 1
                    i += 1
                continue
            if char in ('"', "'"):
                quote = char
                i += 1
                col += 1
                start = i
                while i < n and sql[i] != quote:
                    if sql[i] == '\n':
                        line += 1
                    i += 1
                value = sql[start:i]
                tokens.append(Token(TokenType.STRING, value, line, col))
                i += 1
                col += len(value) + 2
                continue
            
            # Numbers
            if char.isdigit() or (char == '-' and i + 1 < n and sql[i + 1].isdigit()):
                start = i
                if char == '-':
                    i += 1
                while i < n and (sql[i].isdigit() or sql[i] == '.'):
                    i += 1
                value = sql[start:i]
                tokens.append(Token(TokenType.NUMBER, value, line, col))
                col += len(value)
                continue
            
            # Identifiers and keywords
            if char.isalpha() or char == '_':
                start = i
                while i < n and (sql[i].isalnum() or sql[i] == '_'):
                    i += 1
                value = sql[start:i].upper()
                token_type = self._get_keyword_type(value)
                tokens.append(Token(token_type, value, line, col))
                col += len(value)
                continue
            
            # Single character tokens
            if char == '*':
                tokens.append(Token(TokenType.STAR, '*', line, col))
            elif char == ',':
                tokens.append(Token(TokenType.COMMA, ',', line, col))
            elif char == '(':
                tokens.append(Token(TokenType.LPAREN, '(', line, col))
            elif char == ')':
                tokens.append(Token(TokenType.RPAREN, ')', line, col))
            elif char == ';':
                tokens.append(Token(TokenType.SEMICOLON, ';', line, col))
            elif char == '.':
                tokens.append(Token(TokenType.DOT, '.', line, col))
            elif char == '=':
                tokens.append(Token(TokenType.EQ, '=', line, col))
            elif char == '<':
                if i + 1 < n and sql[i + 1] == '=':
                    tokens.append(Token(TokenType.LTE, '<=', line, col))
                    i += 1
                else:
                    tokens.append(Token(TokenType.LT, '<', line, col))
            elif char == '>':
                if i + 1 < n and sql[i + 1] == '=':
                    tokens.append(Token(TokenType.GTE, '>=', line, col))
                    i += 1
                else:
                    tokens.append(Token(TokenType.GT, '>', line, col))
            elif char == '!':
                if i + 1 < n and sql[i + 1] == '=':
                    tokens.append(Token(TokenType.NEQ, '!=', line, col))
                    i += 1
                else:
                    raise ValueError(f"Unexpected character: {char}")
            
            i += 1
            col += 1
        
        return tokens
    
    def _get_keyword_type(self, value: str) -> TokenType:
        """Map keyword string to TokenType"""
        keywords = {
            'CREATE': TokenType.CREATE,
            'DATABASE': TokenType.DATABASE,
            'USE': TokenType.USE,
            'DROP': TokenType.DROP,
            'SHOW': TokenType.SHOW,
            'DATABASES': TokenType.DATABASES,
            'TABLES': TokenType.TABLES,
            'TABLE': TokenType.TABLE,
            'INDEXES': TokenType.INDEXES,
            'INDEX': TokenType.INDEX,
            'INSERT': TokenType.INSERT,
            'INTO': TokenType.INTO,
            'VALUES': TokenType.VALUES,
            'SELECT': TokenType.SELECT,
            'FROM': TokenType.FROM,
            'WHERE': TokenType.WHERE,
            'BETWEEN': TokenType.BETWEEN,
            'AND': TokenType.AND,
            'UPDATE': TokenType.UPDATE,
            'SET': TokenType.SET,
            'DELETE': TokenType.DELETE,
            'ON': TokenType.ON,
            'PRIMARY': TokenType.PRIMARY,
            'KEY': TokenType.KEY,
            'INT': TokenType.INT,
            'TEXT': TokenType.TEXT,
            'FLOAT': TokenType.FLOAT,
            'BOOL': TokenType.BOOL,
            'EXPLAIN': TokenType.EXPLAIN,
            'SAVE': TokenType.SAVE,
            'HELP': TokenType.HELP,
            'EXIT': TokenType.EXIT,
        }
        
        return keywords.get(value, TokenType.IDENTIFIER)
    
    def _consume(self) -> Token:
        """Consume and return current token, move to next"""
        token = self.tokens[self.position]
        self.position += 1
        return token
    
    def _peek(self, offset: int = 0) -> Token:
        """Look ahead at future token without consuming"""
        pos = self.position + offset
        if pos >= len(self.tokens):
            return Token(TokenType.EOF, "", 0, 0)
        return self.tokens[pos]
    
    def _match(self, expected_type: TokenType) -> bool:
        """Check if current token matches expected type"""
        if self.position >= len(self.tokens):
            return False
        return self.tokens[self.position].type == expected_type
    
    def _parse_create(self) -> Dict[str, Any]:
        """Parse CREATE statement"""
        self._consume()  # CREATE
        
        if self._match(TokenType.DATABASE):
            return self._parse_create_database()
        elif self._match(TokenType.TABLE):
            return self._parse_create_table()
        elif self._match(TokenType.INDEX):
            return self._parse_create_index()
        else:
            raise ValueError("Expected DATABASE, TABLE, or INDEX after CREATE")
    
    def _parse_create_database(self) -> Dict[str, Any]:
        """CREATE DATABASE name"""
        self._consume()  # DATABASE
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Database name expected")
        db_name = self._consume().value
        return {
            "type": "create_database",
            "database_name": db_name.lower()
        }
    
    def _parse_create_table(self) -> Dict[str, Any]:
        """CREATE TABLE name (col TYPE, ...)"""
        self._consume()  # TABLE
        
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Table name expected")
        
        table_name = self._consume().value
        
        if not self._match(TokenType.LPAREN):
            raise ValueError("Expected ( for column definitions")
        
        self._consume()  # LPAREN
        
        # Parse columns
        columns = []
        primary_key = None
        
        while not self._match(TokenType.RPAREN):
            # Column name
            if not self._match(TokenType.IDENTIFIER):
                raise ValueError("Column name expected")
            col_name = self._consume().value.lower()
            
            # Column type
            if not self._match(TokenType.INT) and not self._match(TokenType.TEXT) and \
               not self._match(TokenType.FLOAT) and not self._match(TokenType.BOOL):
                raise ValueError(f"Invalid type for column {col_name}")
            
            type_token = self._consume()
            col_type = type_token.value.lower()
            
            # Check for PRIMARY KEY
            if self._match(TokenType.PRIMARY):
                self._consume()  # PRIMARY
                if not self._match(TokenType.KEY):
                    raise ValueError("Expected KEY after PRIMARY")
                self._consume()  # KEY
                primary_key = col_name
            
            columns.append((col_name, col_type))
            
            # Check for comma
            if self._match(TokenType.COMMA):
                self._consume()
        
        self._consume()  # RPAREN
        
        if not primary_key and columns:
            primary_key = columns[0][0]
        
        return {
            "type": "create_table",
            "table_name": table_name.lower(),
            "columns": columns,
            "primary_key": primary_key
        }
    
    def _parse_use(self) -> Dict[str, Any]:
        """USE DATABASE name"""
        self._consume()  # USE
        
        # Optional DATABASE keyword
        if self._match(TokenType.DATABASE):
            self._consume()
        
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Database name expected")
        
        db_name = self._consume().value
        
        return {
            "type": "use_database",
            "database_name": db_name.lower()
        }
    
    def _parse_drop(self) -> Dict[str, Any]:
        """DROP DATABASE name or DROP TABLE name"""
        self._consume()  # DROP
        
        if self._match(TokenType.DATABASE):
            self._consume()  # DATABASE
            
            if not self._match(TokenType.IDENTIFIER):
                raise ValueError("Database name expected")
            
            db_name = self._consume().value
            
            return {
                "type": "drop_database",
                "database_name": db_name.lower()
            }
        
        elif self._match(TokenType.TABLE):
            self._consume()  # TABLE
            
            if not self._match(TokenType.IDENTIFIER):
                raise ValueError("Table name expected")
            
            table_name = self._consume().value
            
            return {
                "type": "drop_table",
                "table_name": table_name.lower()
            }
        
        raise ValueError("Expected DATABASE or TABLE after DROP")
    
    def _parse_show(self) -> Dict[str, Any]:
        """SHOW DATABASES or SHOW TABLES or SHOW INDEXES FROM table"""
        self._consume()  # SHOW
        
        if self._match(TokenType.DATABASES):
            self._consume()
            return {"type": "show_databases"}
        
        elif self._match(TokenType.TABLES):
            self._consume()
            return {"type": "show_tables"}
        
        elif self._match(TokenType.INDEXES):
            self._consume()  # INDEXES
            
            if not self._match(TokenType.FROM):
                raise ValueError("Expected FROM after SHOW INDEXES")
            self._consume()  # FROM
            
            if not self._match(TokenType.IDENTIFIER):
                raise ValueError("Table name expected")
            
            table_name = self._consume().value
            
            return {
                "type": "show_indexes",
                "table_name": table_name.lower()
            }
        
        raise ValueError("Expected DATABASES, TABLES, or INDEXES after SHOW")
    
    def _parse_insert(self) -> Dict[str, Any]:
        """INSERT INTO table VALUES (val1, val2, ...)"""
        self._consume() # INSERT
        if not self._match(TokenType.INTO):
            raise ValueError("Expected INTO after INSERT")
        self._consume() # INTO
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Table name expected")
        table_name = self._consume().value # Table name
        if not self._match(TokenType.VALUES):
            raise ValueError("Expected VALUES after table name")
        self._consume() # VALUES
        if not self._match(TokenType.LPAREN):
            raise ValueError("Expected ( for values")
        self._consume() # LPAREN
        values = []
        while not self._match(TokenType.RPAREN):
            token = self._consume()
            values.append(convert_value(token.value))
            if self._match(TokenType.COMMA):
                self._consume()
        self._consume() # RPAREN
        return {
            "type": "insert",
            "table_name": table_name.lower(),
            "values": values
        }
    
    def _parse_select(self) -> Dict[str, Any]:
        """SELECT * FROM table [WHERE condition]"""
        self._consume()  # SELECT
        if self._match(TokenType.STAR):
            self._consume()  # *
        else:
            # Skip column names for now
            while not self._match(TokenType.FROM) and self.position < len(self.tokens):
                self._consume()
        
        # Expect FROM
        if not self._match(TokenType.FROM):
            raise ValueError("Expected FROM after SELECT")
        self._consume()  # FROM
        
        # Get table name (could be database.table)
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Table name expected")
        
        table_ref = self._consume().value.lower()
        
        # Check for dot notation (database.table)
        if self._match(TokenType.DOT):
            self._consume()  # DOT
            if self._match(TokenType.IDENTIFIER):
                table_ref = table_ref + "." + self._consume().value.lower()
        
        # Parse WHERE clause
        condition = None
        
        if self._match(TokenType.WHERE):
            self._consume()  # WHERE
            condition = self._parse_condition()
        
        return {
            "type": "select",
            "table_ref": table_ref,
            "columns": ["*"],
            "condition": condition
        }
    
    def _parse_condition(self) -> Dict[str, Any]:
        """Parse WHERE condition"""
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Expected column name in WHERE clause")
        
        col_token = self._consume()
        column = col_token.value.lower()
        
        # Check for BETWEEN
        if self._match(TokenType.BETWEEN):
            self._consume()  # BETWEEN
            
            if not self._match(TokenType.NUMBER):
                raise ValueError("Expected number after BETWEEN")
            start_token = self._consume()
            start = int(start_token.value)
            
            if not self._match(TokenType.AND):
                raise ValueError("Expected AND after start value")
            self._consume()  # AND
            
            if not self._match(TokenType.NUMBER):
                raise ValueError("Expected number after AND")
            end_token = self._consume()
            end = int(end_token.value)
            
            return {
                "type": "between",
                "column": column,
                "start": start,
                "end": end
            }
        
        # Check for comparison operators
        if self._match(TokenType.EQ):
            self._consume()
            if self._match(TokenType.NUMBER):
                value = int(self._consume().value)
            elif self._match(TokenType.STRING):
                value = self._consume().value
            else:
                raise ValueError("Expected value after =")
            return {"type": "comparison", "column": column, "operator": "=", "value": value}
        
        if self._match(TokenType.GT):
            self._consume()
            if self._match(TokenType.NUMBER):
                value = int(self._consume().value)
            else:
                raise ValueError("Expected number after >")
            return {"type": "comparison", "column": column, "operator": ">", "value": value}
        
        if self._match(TokenType.LT):
            self._consume()
            if self._match(TokenType.NUMBER):
                value = int(self._consume().value)
            else:
                raise ValueError("Expected number after <")
            return {"type": "comparison", "column": column, "operator": "<", "value": value}
        
        if self._match(TokenType.GTE):
            self._consume()
            if self._match(TokenType.NUMBER):
                value = int(self._consume().value)
            else:
                raise ValueError("Expected number after >=")
            return {"type": "comparison", "column": column, "operator": ">=", "value": value}
        
        if self._match(TokenType.LTE):
            self._consume()
            if self._match(TokenType.NUMBER):
                value = int(self._consume().value)
            else:
                raise ValueError("Expected number after <=")
            return {"type": "comparison", "column": column, "operator": "<=", "value": value}
        
        if self._match(TokenType.NEQ):
            self._consume()
            if self._match(TokenType.NUMBER):
                value = int(self._consume().value)
            elif self._match(TokenType.STRING):
                value = self._consume().value
            else:
                raise ValueError("Expected value after !=")
            return {"type": "comparison", "column": column, "operator": "!=", "value": value}
        
        return None
    
    def _parse_create_index(self) -> Dict[str, Any]:
        """CREATE INDEX name ON table(column)"""
        # Consume CREATE and INDEX
        if self._match(TokenType.CREATE):
            self._consume()  # CREATE
        self._consume()  # INDEX
        
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Index name expected")
        index_name = self._consume().value
        
        if not self._match(TokenType.ON):
            raise ValueError("Expected ON")
        self._consume()  # ON
        
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Table name expected")
        table_name = self._consume().value
        
        if not self._match(TokenType.LPAREN):
            raise ValueError("Expected ( for column")
        self._consume()  # LPAREN
        
        if not self._match(TokenType.IDENTIFIER):
            raise ValueError("Column name expected")
        column = self._consume().value
        
        if not self._match(TokenType.RPAREN):
            raise ValueError("Expected )")
        self._consume()  # RPAREN
        
        return {
            "type": "create_index",
            "index_name": index_name.lower(),
            "table_name": table_name.lower(),
            "column": column.lower()
        }
    
    def _parse_explain(self) -> Dict[str, Any]:
        """EXPLAIN query"""
        self._consume()  # EXPLAIN
        
        # Get the rest of the query as string
        remaining = []
        while self.position < len(self.tokens):
            remaining.append(self.tokens[self.position].value)
            self.position += 1
        
        query_sql = ' '.join(remaining)
        
        return {
            "type": "explain",
            "query": query_sql
        }