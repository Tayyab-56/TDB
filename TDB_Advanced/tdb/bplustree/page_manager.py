import os
import struct
from typing import Optional

PAGE_SIZE = 4096  # 4KB pages (standard disk block size)

class Page:
    """A single disk page in memory"""
    def __init__(self, page_id: int, data: bytearray = None):
        self.page_id = page_id
        self.data = data if data else bytearray(PAGE_SIZE)
        self.is_dirty = False
        self.pin_count = 0
    
    def read_int(self, offset: int) -> int:
        """Read an integer from the page"""
        if offset + 4 > len(self.data):
            return 0
        return struct.unpack('>I', self.data[offset:offset + 4])[0]
    
    def write_int(self, offset: int, value: int):
        """Write an integer to the page"""
        if offset + 4 <= len(self.data):
            struct.pack_into('>I', self.data, offset, value)
            self.is_dirty = True
    
    def read_bytes(self, offset: int, length: int) -> bytes:
        """Read bytes from the page"""
        if offset + length > len(self.data):
            return b''
        return bytes(self.data[offset:offset + length])
    
    def write_bytes(self, offset: int, data: bytes):
        """Write bytes to the page"""
        if offset + len(data) <= len(self.data):
            self.data[offset:offset + len(data)] = data
            self.is_dirty = True

class PageManager:
    """Manages disk pages with buffer pool (LRU cache)"""
    def __init__(self, filename: str, buffer_pool_size: int = 100):
        self.filename = filename
        self.buffer_pool_size = buffer_pool_size
        self.buffer_pool = {} 
        self.fd = None
        self.next_page_id = 0
        self.closed = False
        # Open or create file
        if os.path.exists(filename):
            try:
                self.fd = open(filename, 'r+b')
                self._load_metadata()
            except (ValueError, struct.error) as e:
                # File is corrupted, recreate it
                print(f"Warning: Corrupted index file {filename}, recreating...")
                if self.fd:
                    self.fd.close()
                os.remove(filename)
                self.fd = open(filename, 'w+b')
                self._init_metadata()
        else:
            self.fd = open(filename, 'w+b')
            self._init_metadata()
    
    def _init_metadata(self):
        """Initialize a new database file"""
        self.fd.seek(0)
        self.fd.write(struct.pack('>IIQ', 0xDB4D, 1, 1))
        self.fd.flush()
        self.next_page_id = 1
    
    def _load_metadata(self):
        """Load metadata from existing database file"""
        self.fd.seek(0)
        data = self.fd.read(16)
        if len(data) < 16:
            raise ValueError("Invalid database file format")
        magic, version, self.next_page_id = struct.unpack('>IIQ', data)
        if magic != 0xDB4D:
            raise ValueError("Invalid database file format")
    
    def allocate_page(self) -> int:
        """Allocate a new page ID and create an empty page"""
        page_id = self.next_page_id
        self.next_page_id += 1
        # Update metadata
        self.fd.seek(8)
        self.fd.write(struct.pack('>Q', self.next_page_id))
        self.fd.flush()
        # Create empty page
        page = Page(page_id)
        self._write_page(page)
        return page_id
    
    def read_page(self, page_id: int) -> Optional[Page]:
        """Read a page from disk or buffer pool"""
        if self.closed:
            return None
        # Check buffer pool
        if page_id in self.buffer_pool:
            page = self.buffer_pool[page_id]
            page.pin_count += 1
            return page
        # Read from disk
        try:
            self.fd.seek(page_id * PAGE_SIZE)
            data = self.fd.read(PAGE_SIZE)
            if not data or len(data) < PAGE_SIZE:
                return None
            page = Page(page_id, bytearray(data))
            self._add_to_buffer_pool(page)
            return page
        except Exception:
            return None
    
    def write_page(self, page: Page):
        """Write a page to disk"""
        if self.closed:
            return
        
        try:
            self.fd.seek(page.page_id * PAGE_SIZE)
            self.fd.write(page.data[:PAGE_SIZE])
            self.fd.flush()
            page.is_dirty = False
        except Exception:
            pass
    
    def _write_page(self, page: Page):
        """Internal write method for new pages"""
        if self.closed:
            return
        
        try:
            self.fd.seek(page.page_id * PAGE_SIZE)
            self.fd.write(page.data[:PAGE_SIZE])
            self.fd.flush()
        except Exception:
            pass
    
    def _add_to_buffer_pool(self, page: Page):
        """Add a page to the buffer pool (LRU eviction)"""
        # Evict if buffer pool is full
        if len(self.buffer_pool) >= self.buffer_pool_size:
            # Find a page with pin_count == 0 to evict
            for pid, p in list(self.buffer_pool.items()):
                if p.pin_count == 0:
                    if p.is_dirty:
                        self.write_page(p)
                    del self.buffer_pool[pid]
                    break
        
        page.pin_count = 1
        self.buffer_pool[page.page_id] = page
    
    def flush_all(self):
        """Write all dirty pages to disk"""
        if self.closed or not self.fd:
            return
        
        for page in self.buffer_pool.values():
            if page.is_dirty:
                self.write_page(page)
        
        if self.fd and not self.fd.closed:
            self.fd.flush()
    
    def close(self):
        """Close the database file"""
        if not self.closed:
            self.closed = True
            if self.fd and not self.fd.closed:
                try:
                    self.flush_all()
                    self.fd.close()
                except Exception:
                    pass
    
    def __del__(self):
        """Destructor - ensure file is closed"""
        try:
            self.close()
        except Exception:
            pass