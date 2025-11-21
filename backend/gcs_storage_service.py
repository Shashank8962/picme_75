"""
Google Cloud Storage implementation of StorageService.
"""

import os
from typing import BinaryIO, Optional, List
from datetime import timedelta
from google.cloud import storage
from google.oauth2 import service_account
from storage_service import StorageService


class GCSStorageService(StorageService):
    """Google Cloud Storage implementation"""
    
    def __init__(self):
        """Initialize GCS client with credentials"""
        self.bucket_name = os.getenv('GCS_BUCKET_NAME', 'picme-photos')
        self.project_id = os.getenv('GCS_PROJECT_ID')
        credentials_path = os.getenv('GCS_CREDENTIALS_PATH', './gcs-credentials.json')
        
        # Initialize GCS client
        try:
            if os.path.exists(credentials_path):
                credentials = service_account.Credentials.from_service_account_file(credentials_path)
                self.client = storage.Client(credentials=credentials, project=self.project_id)
            else:
                # Try default credentials (for production environments)
                self.client = storage.Client(project=self.project_id)
            
            self.bucket = self.client.bucket(self.bucket_name)
            print(f"✓ GCS Storage initialized: bucket={self.bucket_name}")
        except Exception as e:
            print(f"✗ Failed to initialize GCS Storage: {e}")
            raise
    
    def upload_file(self, file: BinaryIO, destination_path: str, content_type: Optional[str] = None) -> str:
        """
        Upload a file to GCS bucket.
        
        Args:
            file: File-like object to upload
            destination_path: Path in bucket (e.g., 'events/event_123/photo.jpg')
            content_type: MIME type of the file
            
        Returns:
            str: Public URL to the uploaded file
        """
        try:
            blob = self.bucket.blob(destination_path)
            
            # Set content type if provided
            if content_type:
                blob.content_type = content_type
            
            # Upload file
            file.seek(0)  # Reset file pointer to beginning
            blob.upload_from_file(file, content_type=content_type)
            
            # Make blob publicly readable if it's a group photo or thumbnail
            if '/group/' in destination_path or '/thumbnails/' in destination_path:
                blob.make_public()
            
            # Return public URL
            return blob.public_url
        
        except Exception as e:
            print(f"✗ GCS upload failed for {destination_path}: {e}")
            raise Exception(f"Failed to upload file to GCS: {str(e)}")
    
    def download_file(self, source_path: str, destination: BinaryIO) -> None:
        """
        Download a file from GCS bucket.
        
        Args:
            source_path: Path in bucket
            destination: File-like object to write to
        """
        try:
            blob = self.bucket.blob(source_path)
            blob.download_to_file(destination)
        except Exception as e:
            print(f"✗ GCS download failed for {source_path}: {e}")
            raise Exception(f"Failed to download file from GCS: {str(e)}")
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from GCS bucket.
        
        Args:
            file_path: Path to file in bucket
            
        Returns:
            bool: True if successful
        """
        try:
            blob = self.bucket.blob(file_path)
            blob.delete()
            return True
        except Exception as e:
            print(f"✗ GCS delete failed for {file_path}: {e}")
            return False
    
    def file_exists(self, file_path: str) -> bool:
        """
        Check if a file exists in GCS bucket.
        
        Args:
            file_path: Path to check
            
        Returns:
            bool: True if file exists
        """
        try:
            blob = self.bucket.blob(file_path)
            return blob.exists()
        except Exception as e:
            print(f"✗ GCS exists check failed for {file_path}: {e}")
            return False
    
    def get_file_url(self, file_path: str, expiration: int = 3600, signed: bool = False) -> str:
        """
        Get URL to access a file.
        
        Args:
            file_path: Path to file in bucket
            expiration: Expiration time in seconds (for signed URLs)
            signed: Whether to generate signed URL
            
        Returns:
            str: URL to access the file
        """
        try:
            blob = self.bucket.blob(file_path)
            
            if signed:
                # Generate signed URL for private access
                url = blob.generate_signed_url(
                    version="v4",
                    expiration=timedelta(seconds=expiration),
                    method="GET"
                )
                return url
            else:
                # Return public URL
                return blob.public_url
        
        except Exception as e:
            print(f"✗ GCS URL generation failed for {file_path}: {e}")
            raise Exception(f"Failed to generate URL: {str(e)}")
    
    def list_files(self, prefix: str) -> List[str]:
        """
        List files with a given prefix.
        
        Args:
            prefix: Path prefix (e.g., 'events/event_123/')
            
        Returns:
            List of file paths
        """
        try:
            blobs = self.client.list_blobs(self.bucket_name, prefix=prefix)
            return [blob.name for blob in blobs]
        except Exception as e:
            print(f"✗ GCS list failed for prefix {prefix}: {e}")
            return []
    
    def delete_folder(self, folder_path: str) -> bool:
        """
        Delete all files in a folder (prefix).
        
        Args:
            folder_path: Folder path (e.g., 'events/event_123/')
            
        Returns:
            bool: True if successful
        """
        try:
            # Ensure folder path ends with /
            if not folder_path.endswith('/'):
                folder_path += '/'
            
            # List and delete all blobs with this prefix
            blobs = self.client.list_blobs(self.bucket_name, prefix=folder_path)
            deleted_count = 0
            
            for blob in blobs:
                blob.delete()
                deleted_count += 1
            
            print(f"✓ Deleted {deleted_count} files from {folder_path}")
            return True
        
        except Exception as e:
            print(f"✗ GCS folder delete failed for {folder_path}: {e}")
            return False
