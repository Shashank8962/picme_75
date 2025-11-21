"""
Abstract base class for storage services.
Provides a common interface for different storage backends (GCS, local, etc.)
"""

from abc import ABC, abstractmethod
from typing import BinaryIO, Optional, List


class StorageService(ABC):
    """Abstract base class for storage services"""
    
    @abstractmethod
    def upload_file(self, file: BinaryIO, destination_path: str, content_type: Optional[str] = None) -> str:
        """
        Upload a file to storage and return its URL.
        
        Args:
            file: File-like object to upload
            destination_path: Path where file should be stored (e.g., 'events/event_123/photo.jpg')
            content_type: MIME type of the file (e.g., 'image/jpeg')
            
        Returns:
            str: URL to access the uploaded file
            
        Raises:
            Exception: If upload fails
        """
        pass
    
    @abstractmethod
    def download_file(self, source_path: str, destination: BinaryIO) -> None:
        """
        Download a file from storage.
        
        Args:
            source_path: Path to the file in storage
            destination: File-like object to write downloaded content
            
        Raises:
            Exception: If download fails or file not found
        """
        pass
    
    @abstractmethod
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            file_path: Path to the file to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        pass
    
    @abstractmethod
    def file_exists(self, file_path: str) -> bool:
        """
        Check if a file exists in storage.
        
        Args:
            file_path: Path to check
            
        Returns:
            bool: True if file exists, False otherwise
        """
        pass
    
    @abstractmethod
    def get_file_url(self, file_path: str, expiration: int = 3600, signed: bool = False) -> str:
        """
        Get a URL to access a file.
        
        Args:
            file_path: Path to the file
            expiration: URL expiration time in seconds (for signed URLs)
            signed: Whether to generate a signed URL (for private access)
            
        Returns:
            str: URL to access the file
        """
        pass
    
    @abstractmethod
    def list_files(self, prefix: str) -> List[str]:
        """
        List files with a given prefix.
        
        Args:
            prefix: Path prefix to filter files (e.g., 'events/event_123/')
            
        Returns:
            List[str]: List of file paths matching the prefix
        """
        pass
    
    @abstractmethod
    def delete_folder(self, folder_path: str) -> bool:
        """
        Delete all files in a folder (prefix).
        
        Args:
            folder_path: Folder path to delete (e.g., 'events/event_123/')
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        pass
