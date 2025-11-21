"""
Local file system implementation of StorageService.
Used for development and testing.
"""

import os
import shutil
from typing import BinaryIO, Optional, List
from storage_service import StorageService


class LocalStorageService(StorageService):
    """Local file system storage implementation"""
    
    def __init__(self):
        """Initialize local storage with base directory"""
        self.base_dir = os.path.join(os.path.dirname(__file__), '..', 'uploads')
        os.makedirs(self.base_dir, exist_ok=True)
        print(f"✓ Local Storage initialized: base_dir={self.base_dir}")
    
    def upload_file(self, file: BinaryIO, destination_path: str, content_type: Optional[str] = None) -> str:
        """
        Save a file to local file system.
        
        Args:
            file: File-like object to save
            destination_path: Relative path (e.g., 'events/event_123/photo.jpg')
            content_type: Ignored for local storage
            
        Returns:
            str: Local URL path to the file
        """
        try:
            # Create full path
            full_path = os.path.join(self.base_dir, destination_path)
            
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            # Save file
            file.seek(0)  # Reset file pointer
            with open(full_path, 'wb') as f:
                shutil.copyfileobj(file, f)
            
            # Return URL path
            return f"/uploads/{destination_path}"
        
        except Exception as e:
            print(f"✗ Local upload failed for {destination_path}: {e}")
            raise Exception(f"Failed to save file locally: {str(e)}")
    
    def download_file(self, source_path: str, destination: BinaryIO) -> None:
        """
        Read a file from local file system.
        
        Args:
            source_path: Relative path to file
            destination: File-like object to write to
        """
        try:
            full_path = os.path.join(self.base_dir, source_path)
            
            with open(full_path, 'rb') as f:
                shutil.copyfileobj(f, destination)
        
        except Exception as e:
            print(f"✗ Local download failed for {source_path}: {e}")
            raise Exception(f"Failed to read file locally: {str(e)}")
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from local file system.
        
        Args:
            file_path: Relative path to file
            
        Returns:
            bool: True if successful
        """
        try:
            full_path = os.path.join(self.base_dir, file_path)
            
            if os.path.exists(full_path):
                os.remove(full_path)
                return True
            return False
        
        except Exception as e:
            print(f"✗ Local delete failed for {file_path}: {e}")
            return False
    
    def file_exists(self, file_path: str) -> bool:
        """
        Check if a file exists locally.
        
        Args:
            file_path: Relative path to check
            
        Returns:
            bool: True if file exists
        """
        full_path = os.path.join(self.base_dir, file_path)
        return os.path.exists(full_path)
    
    def get_file_url(self, file_path: str, expiration: int = 3600, signed: bool = False) -> str:
        """
        Get URL to access a local file.
        
        Args:
            file_path: Relative path to file
            expiration: Ignored for local storage
            signed: Ignored for local storage
            
        Returns:
            str: Local URL path
        """
        return f"/uploads/{file_path}"
    
    def list_files(self, prefix: str) -> List[str]:
        """
        List files with a given prefix.
        
        Args:
            prefix: Path prefix (e.g., 'events/event_123/')
            
        Returns:
            List of relative file paths
        """
        try:
            full_prefix = os.path.join(self.base_dir, prefix)
            
            if not os.path.exists(full_prefix):
                return []
            
            files = []
            for root, dirs, filenames in os.walk(full_prefix):
                for filename in filenames:
                    full_path = os.path.join(root, filename)
                    # Get relative path from base_dir
                    rel_path = os.path.relpath(full_path, self.base_dir)
                    files.append(rel_path.replace('\\', '/'))  # Normalize path separators
            
            return files
        
        except Exception as e:
            print(f"✗ Local list failed for prefix {prefix}: {e}")
            return []
    
    def delete_folder(self, folder_path: str) -> bool:
        """
        Delete a folder and all its contents.
        
        Args:
            folder_path: Relative folder path (e.g., 'events/event_123/')
            
        Returns:
            bool: True if successful
        """
        try:
            full_path = os.path.join(self.base_dir, folder_path)
            
            if os.path.exists(full_path):
                shutil.rmtree(full_path)
                print(f"✓ Deleted folder {folder_path}")
                return True
            return False
        
        except Exception as e:
            print(f"✗ Local folder delete failed for {folder_path}: {e}")
            return False
