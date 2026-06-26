from typing import List, Dict, Any
from .colors import Colors, colorize, print_header

class TableDisplay:
    @staticmethod
    def print_table(rows: List[Dict[str, Any]], title: str = None):   # Print table
        if not rows:
            print(colorize("(0 rows)", Colors.DIM))
            return
        if title:
            print(colorize(f"\n{title}", Colors.BOLD_CYAN))
        columns = list(rows[0].keys())
        col_widths = {}
        for col in columns:
            max_len = len(str(col))
            for row in rows:
                val_len = len(str(row.get(col, '')))
                if val_len > max_len:
                    max_len = val_len
            col_widths[col] = min(max_len + 2, 50)
        header_parts = []
        for col in columns:
            header_parts.append(colorize(str(col).ljust(col_widths[col]), Colors.BOLD_GREEN))
        print(" | ".join(header_parts))
        separator_parts = []
        for col in columns:
            separator_parts.append("-" * col_widths[col])
        print("-+-".join(separator_parts))
        for i, row in enumerate(rows[:50]):
            row_parts = []
            for col in columns:
                val = str(row.get(col, 'NULL'))
                if i % 2 == 0:
                    row_parts.append(val.ljust(col_widths[col]))
                else:
                    row_parts.append(colorize(val.ljust(col_widths[col]), Colors.DIM))
            print(" | ".join(row_parts))
        if len(rows) > 50:
            print(colorize(f"\n... and {len(rows) - 50} more rows", Colors.DIM))
        print(colorize(f"\n({len(rows)} rows)", Colors.DIM))
    
    @staticmethod
    def print_index_info(table_name: str, table):
        print_header(f"Indexes on '{table_name}'")
        if hasattr(table, 'get_indexes'):
            indexes = table.get_indexes()
        else:
            indexes = {}
        if not indexes:
            print(f"  {colorize('No indexes found', Colors.DIM)}")
        else:
            for column, index_name in indexes.items():
                if index_name == "PRIMARY KEY":
                    print(f"  {colorize('🔑', Colors.YELLOW)} {colorize(column, Colors.BOLD_WHITE)} ({colorize(index_name, Colors.GREEN)} - B+ Tree)")
                else:
                    print(f"  {colorize('✓', Colors.GREEN)} {colorize(column, Colors.YELLOW)} ({colorize(index_name, Colors.CYAN)} - B+ Tree secondary index)")
    
    @staticmethod
    def print_query_plan(plan: Dict[str, Any]):
        print_header("Query Execution Plan")
        def print_node(node: Dict[str, Any], level: int = 0):
            indent = "  " * level
            node_type = node.get('type', 'unknown')
            if node_type == 'index_scan':
                print(f"{indent}{colorize('→', Colors.GREEN)} {colorize('Index Scan', Colors.BOLD_GREEN)}")
                print(f"{indent}    Table: {colorize(node.get('table', '?'), Colors.CYAN)}")
                print(f"{indent}    Column: {colorize(node.get('column', '?'), Colors.CYAN)}")
                print(f"{indent}    Cost: {colorize(node.get('cost', 'O(log n)'), Colors.YELLOW)}")
            elif node_type == 'full_scan':
                print(f"{indent}{colorize('→', Colors.RED)} {colorize('Full Table Scan', Colors.BOLD_RED)}")
                print(f"{indent}    Table: {colorize(node.get('table', '?'), Colors.CYAN)}")
                print(f"{indent}    Cost: {colorize(node.get('cost', 'O(n)'), Colors.RED)}")
                print(f"{indent}    {colorize('⚠ WARNING: No index used!', Colors.YELLOW)}")
        print_node(plan)
        print()