import struct
from typing import List, Tuple, Optional, Any

ORDER = 4

class BPlusNode:
    def __init__(self, page_id: int, is_leaf: bool):
        self.page_id = page_id
        self.is_leaf = is_leaf
        self.keys: List[Any] = []
        self.children: List[int] = []
        self.next_leaf: Optional[int] = None
    
    def is_full(self) -> bool:
        return len(self.keys) >= ORDER - 1
    
    def is_empty(self) -> bool:
        return len(self.keys) == 0
    
    def find_key_index(self, key: Any) -> int:
        """Find the index where a key should be inserted or searched"""
        for i, k in enumerate(self.keys):
            if key < k:
                return i
        return len(self.keys)
    
    def insert_key(self, key: Any, child: int = None):
        """Insert a key and optionally a child pointer"""
        index = self.find_key_index(key)
        self.keys.insert(index, key)
        
        if child is not None:
            self.children.insert(index + 1, child)
    
    def split(self) -> Tuple['BPlusNode', Any]:
        """Split this node into two nodes, return the new node and middle key"""
        mid = len(self.keys) // 2
        
        if self.is_leaf:
            new_node = BPlusNode(-1, True)
            new_node.keys = self.keys[mid:]
            new_node.children = self.children[mid:]
            
            self.keys = self.keys[:mid]
            self.children = self.children[:mid]
            
            new_node.next_leaf = self.next_leaf
            self.next_leaf = new_node.page_id
            
            return new_node, new_node.keys[0]
        else:
            new_node = BPlusNode(-1, False)
            mid_key = self.keys[mid]
            
            new_node.keys = self.keys[mid + 1:]
            new_node.children = self.children[mid + 1:]
            
            self.keys = self.keys[:mid]
            self.children = self.children[:mid + 1]
            
            return new_node, mid_key
    
    def to_bytes(self) -> bytes:
        """Serialize node to bytes for disk storage"""
        data = bytearray()
        
        # Header
        data.extend(struct.pack('>Q', self.page_id if self.page_id != -1 else 0))
        data.extend(struct.pack('>?', self.is_leaf))
        data.extend(struct.pack('>H', len(self.keys)))
        
        # Keys - handle both int and string
        for key in self.keys:
            if isinstance(key, int):
                data.extend(struct.pack('>b', 0))  # Type 0 = int
                data.extend(struct.pack('>q', key))
            else:  # string
                key_str = str(key).encode('utf-8')
                data.extend(struct.pack('>b', 1))  # Type 1 = string
                data.extend(struct.pack('>H', len(key_str)))
                data.extend(key_str)
        
        # Children
        for i in range(ORDER):
            if i < len(self.children):
                child = self.children[i]
                data.extend(struct.pack('>Q', child if child != -1 else 0))
            else:
                data.extend(struct.pack('>Q', 0))
        
        # Next leaf pointer
        if self.is_leaf:
            next_id = self.next_leaf if self.next_leaf else 0
            data.extend(struct.pack('>Q', next_id))
        
        return bytes(data)
    
    @classmethod
    def from_bytes(cls, data: bytes) -> 'BPlusNode':
        """Deserialize node from bytes"""
        if not data or len(data) < 11:
            return cls(-1, True)
        
        offset = 0
        
        page_id = struct.unpack('>Q', data[offset:offset + 8])[0]
        offset += 8
        
        is_leaf = struct.unpack('>?', data[offset:offset + 1])[0]
        offset += 1
        
        key_count = struct.unpack('>H', data[offset:offset + 2])[0]
        offset += 2
        
        node = cls(page_id if page_id != 0 else -1, is_leaf)
        
        # Read keys
        for i in range(key_count):
            key_type = struct.unpack('>b', data[offset:offset + 1])[0]
            offset += 1
            
            if key_type == 0:  # int
                key = struct.unpack('>q', data[offset:offset + 8])[0]
                offset += 8
            else:  # string
                str_len = struct.unpack('>H', data[offset:offset + 2])[0]
                offset += 2
                key = data[offset:offset + str_len].decode('utf-8')
                offset += str_len
            
            node.keys.append(key)
        
        # Read children
        for i in range(ORDER):
            child = struct.unpack('>Q', data[offset:offset + 8])[0]
            if child != 0:
                node.children.append(child)
            offset += 8
        
        # Read next leaf pointer
        if is_leaf and offset + 8 <= len(data):
            next_id = struct.unpack('>Q', data[offset:offset + 8])[0]
            node.next_leaf = next_id if next_id != 0 else None
        
        return node
    
    def __repr__(self):
        return f"BPlusNode(id={self.page_id}, leaf={self.is_leaf}, keys={self.keys})"