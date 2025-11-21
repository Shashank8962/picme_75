"""
Factory for creating storage service instances.
"""

import os
from storage_service import StorageService
from gcs_storage_service import GCSStorageService
from local_storage_service import LocalStorageService


def get_storage_service() -> StorageService:
    """
    Factory function to get the configured storage service.
    
    Returns:
        StorageService: Configured storage service instance (GCS or Local)
        
    Environment Variables:
        STORAGE_TYPE: 'gcs' for Google Cloud Storage, 'local' for local file system (default: 'local')
        GCS_BUCKET_NAME: Name of GCS bucket (required if STORAGE_TYPE='gcs')
        GCS_PROJECT_ID: Google Cloud project ID (required if STORAGE_TYPE='gcs')
        GCS_CREDENTIALS_PATH: Path to GCS credentials JSON file (default: './gcs-credentials.json')
    """
    storage_type = os.getenv('STORAGE_TYPE', 'local').lower()
    
    if storage_type == 'gcs':
        # Validate GCS configuration
        bucket_name = os.getenv('GCS_BUCKET_NAME')
        project_id = os.getenv('GCS_PROJECT_ID')
        credentials_path = os.getenv('GCS_CREDENTIALS_PATH', './gcs-credentials.json')
        
        if not bucket_name:
            print("⚠️  WARNING: GCS_BUCKET_NAME not set, falling back to local storage")
            return LocalStorageService()
        
        if not project_id:
            print("⚠️  WARNING: GCS_PROJECT_ID not set, falling back to local storage")
            return LocalStorageService()
        
        if not os.path.exists(credentials_path):
            print(f"⚠️  WARNING: GCS credentials file not found at {credentials_path}, falling back to local storage")
            return LocalStorageService()
        
        try:
            print(f"🌐 Initializing Google Cloud Storage (bucket: {bucket_name})")
            return GCSStorageService()
        except Exception as e:
            print(f"⚠️  WARNING: Failed to initialize GCS: {e}")
            print("⚠️  Falling back to local storage")
            return LocalStorageService()
    
    else:
        print("📁 Using local file system storage")
        return LocalStorageService()


def validate_storage_config() -> bool:
    """
    Validate storage configuration on startup.
    
    Returns:
        bool: True if configuration is valid
    """
    storage_type = os.getenv('STORAGE_TYPE', 'local').lower()
    
    if storage_type == 'gcs':
        bucket_name = os.getenv('GCS_BUCKET_NAME')
        project_id = os.getenv('GCS_PROJECT_ID')
        credentials_path = os.getenv('GCS_CREDENTIALS_PATH', './gcs-credentials.json')
        
        if not bucket_name:
            print("❌ ERROR: GCS_BUCKET_NAME environment variable is required for GCS storage")
            return False
        
        if not project_id:
            print("❌ ERROR: GCS_PROJECT_ID environment variable is required for GCS storage")
            return False
        
        if not os.path.exists(credentials_path):
            print(f"❌ ERROR: GCS credentials file not found at {credentials_path}")
            return False
        
        print("✅ GCS storage configuration is valid")
        return True
    
    else:
        print("✅ Local storage configuration is valid")
        return True
