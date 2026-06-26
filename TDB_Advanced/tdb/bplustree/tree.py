from typing import List, Optional, Tuple, Any
from .node import BPlusNode, ORDER
from .page_manager import PageManager, Page, PAGE_SIZE

class BPlusTree:
    """B+ Tree index structure with disk persistence - Supports both int and string keys"""
    def __init__(self, filename: str):
        self.filename = filename
        self.page_manager = PageManager(f"{filename}.bpt")
        self.root_page_id = self._load_or_create_root()
    
    def _load_or_create_root(self) -> int:
        """Load existing root or create new one"""
        if self.page_manager.next_page_id > 1:
            root_page = self.page_manager.read_page(0)
            if root_page:
                root_id = root_page.read_int(0)
                if root_id != 0:
                    return root_id
        root = BPlusNode(-1, True)
        root.page_id = self.page_manager.allocate_page()
        self._save_node(root)
        root_ref_page = Page(0)
        root_ref_page.write_int(0, root.page_id)
        self.page_manager.write_page(root_ref_page)
        return root.page_id
    
    def insert(self, key: Any, value: int):
        """Insert a key-value pair into the tree (supports int and string keys)"""
        root = self._load_node(self.root_page_id)
        if root is None:
            root = BPlusNode(-1, True)
            root.page_id = self.page_manager.allocate_page()
            self.root_page_id = root.page_id
            self._save_node(root)
            root_ref_page = self.page_manager.read_page(0)
            if not root_ref_page:
                root_ref_page = Page(0)
            root_ref_page.write_int(0, self.root_page_id)
            self.page_manager.write_page(root_ref_page)
        if root.is_full():
            new_root = BPlusNode(-1, False)
            new_root.page_id = self.page_manager.allocate_page()
            new_root.children.append(root.page_id)
            self._split_child(new_root, 0)
            self.root_page_id = new_root.page_id
            self._save_node(new_root)
            root_ref_page = self.page_manager.read_page(0)
            if not root_ref_page:
                root_ref_page = Page(0)
            root_ref_page.write_int(0, self.root_page_id)
            self.page_manager.write_page(root_ref_page)
            root = new_root
        self._insert_non_full(root, key, value)
    
    def _insert_non_full(self, node: BPlusNode, key: Any, value: int):
        """Insert into a non-full node"""
        if node.is_leaf:
            node.insert_key(key)
            node.children.append(value)
            self._save_node(node)
        else:
            index = node.find_key_index(key)
            child = self._load_node(node.children[index])
            
            if child and child.is_full():
                self._split_child(node, index)
                if key > node.keys[index]:
                    index += 1
                child = self._load_node(node.children[index])
            
            if child:
                self._insert_non_full(child, key, value)
    
    def _split_child(self, parent: BPlusNode, child_index: int):
        """Split a child node"""
        child = self._load_node(parent.children[child_index])
        if child is None:
            return
        
        new_child, middle_key = child.split()
        new_child.page_id = self.page_manager.allocate_page()
        parent.insert_key(middle_key, new_child.page_id)
        
        self._save_node(child)
        self._save_node(new_child)
        self._save_node(parent)
    
    def search(self, key: Any) -> List[int]:
        """Search for a key, return list of values (record offsets)"""
        root = self._load_node(self.root_page_id)
        if root is None:
            return []
        result = self._search(root, key)
        return result if result else []
    
    def _search(self, node: BPlusNode, key: Any) -> List[int]:
        """Internal search implementation"""
        if node is None:
            return []
        
        if node.is_leaf:
            for i, k in enumerate(node.keys):
                if k == key:
                    if i < len(node.children):
                        return [node.children[i]]
                elif k > key and isinstance(k, type(key)):
                    break
            return []
        else:
            index = node.find_key_index(key)
            if index < len(node.children):
                child = self._load_node(node.children[index])
                return self._search(child, key)
            return []
    
    def range_search(self, start_key: Any, end_key: Any) -> List[Tuple[Any, int]]:
        """Search for a range of keys (only works for integer keys)"""
        results = []
        node = self._find_start_leaf(start_key)
        
        while node:
            for i, key in enumerate(node.keys):
                if start_key <= key <= end_key:
                    if i < len(node.children):
                        results.append((key, node.children[i]))
                elif key > end_key:
                    return results
            
            next_id = node.next_leaf
            if next_id is None:
                break
            node = self._load_node(next_id)
        
        return results
    
    def _find_start_leaf(self, key: Any) -> Optional[BPlusNode]:
        """Find the leaf node where a key would be located"""
        node = self._load_node(self.root_page_id)
        
        while node and not node.is_leaf:
            index = node.find_key_index(key)
            if index < len(node.children):
                node = self._load_node(node.children[index])
            else:
                break
        return node
    
    def _load_node(self, page_id: int) -> Optional[BPlusNode]:
        """Load a node from disk"""
        if page_id == -1 or page_id is None or page_id == 0:
            return None
        page = self.page_manager.read_page(page_id)
        if not page:
            return None
        
        try:
            node = BPlusNode.from_bytes(page.data)
            node.page_id = page_id
            return node
        except Exception as e:
            return None
    
    def _save_node(self, node: BPlusNode):
        """Save a node to disk"""
        if node.page_id == -1:
            node.page_id = self.page_manager.allocate_page()
        
        page = self.page_manager.read_page(node.page_id)
        if not page:
            page = Page(node.page_id)
        
        node_data = node.to_bytes()
        page.data = bytearray(node_data) + bytearray(PAGE_SIZE - len(node_data))
        self.page_manager.write_page(page)
    
    def close(self):
        """Close the tree and flush all data"""
        if self.page_manager:
            self.page_manager.close()
    
    def __del__(self):
        try:
            self.close()
        except:
            pass