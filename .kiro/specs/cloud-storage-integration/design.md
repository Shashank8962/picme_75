# Design Document

## Overview

This design implements Google Cloud Storage (GCS) integration for the PicMe application, replacing local file system storage with cloud-based object storage. The solution uses the Google Cloud Storage Python client library and maintains backward compatibility with existing code through a storage abstraction layer.

## Architecture

### Component Structure

```
PicMe Application
├── Storage Layer (New)
│   ├── StorageService (Abstract Interface)
│   ├── GCSStorageService (Google Cloud Storage Implementation)
│   └── LocalStorageService (Development Fallback)
├── Backend (Modified)
│   ├── Event Photo Upload (Updated to use StorageService)
│   ├── Thumbnail Upload (Updated to use StorageService)
│   ├── Photo Processing (Updated to use StorageService)
│   └── Photo Retrieval (Updated to use StorageService)
└── Database (Modified)
    └── Store cloud URLs instead of local paths
```

### Data Flow

```mermaid
graph TD
    A[Event Organizer Uploads Photo] --> B[Flask Backend]
    B --> C[StorageService]
    C --> D{Storage Type?}
    D -->|Production| E[GCSStorageService]
    D -->|Development| F[LocalStorageService]
    E --> G[Google Cloud Storage Bucket]
    F --> H[Local File System]
    G --> I[Return Cloud URL]
    H --> I
    I --> J[Save URL to Database]
    J --> K[Return Success to User]
```

## Components and Interfaces

### 1. Storage Service Interface

**Location**: `backend/storage_service.py` (new file)

**Purpose**: Abstract interface for storage operations

```python
from abc import ABC, abstractmethod
from typing import BinaryIO, Optional

class StorageService(ABC):
    """Abstract base class for storage services"""
    
    @abstractmethod
    def upload_file(self, file: BinaryIO, destination_path: str, content_type: str = None) -> str:
        """Upload a file and return its URL"""
        pass
    
    @abstractmethod
    def download_file(self, source_path: str, destination: BinaryIO) -> None:
        """Download a file from storage"""
        pass
    
    @abstractmethod
    def delete_file(self, file_path: str) -> bool:
        """Delete a file from storage"""
        pass
    
    @abstractmethod
    def file_exists(self, file_path: str) -> bool:
        """Check if a file exists"""
        pass
    
    @abstractmethod
    def get_file_url(self, file_path: str, expiration: int = 3600) -> str:
        """Get a URL to access the file"""
        pass
    
    @abstractmethod
    def list_files(self, prefix: str) -> list:
        """List files with a given prefix"""
        pass
```

### 2. Google Cloud Storage Service

**Location**: `backend/gcs_storage_service.py` (new file)

**Dependencies**: 
- `google-cloud-storage` Python package
- GCS service account credentials JSON file

**Configuration**:
```python
GCS_BUCKET_NAME = os.getenv('GCS_BUCKET_NAME', 'picme-photos')
GCS_CREDENTIALS_PATH = os.getenv('GCS_CREDENTIALS_PATH', 'gcs-credentials.json')
GCS_PROJECT_ID = os.getenv('GCS_PROJECT_ID', 'your-project-id')
```

**Key Methods**:

1. **upload_file()**
   - Uploads file to GCS bucket
   - Generates unique blob name with event_id/filename structure
   - Sets appropriate content type
   - Returns public or signed URL

2. **get_file_url()**
   - For public files: Returns public URL
   - For private files: Generates signed URL with expiration
   - Individual photos: Signed URLs (private)
   - Group photos: Public URLs

3. **delete_file()**
   - Deletes blob from GCS bucket
   - Used when events are deleted

### 3. Local Storage Service (Development Fallback)

**Location**: `backend/local_storage_service.py` (new file)

**Purpose**: Maintains local file system storage for development

**Key Features**:
- Implements same interface as GCSStorageService
- Stores files in local `uploads/` and `processed/` folders
- Returns local file URLs (`/uploads/...`)
- No external dependencies

### 4. Storage Factory

**Location**: `backend/storage_factory.py` (new file)

**Purpose**: Creates appropriate storage service based on configuration

```python
def get_storage_service() -> StorageService:
    """Factory function to get the configured storage service"""
    storage_type = os.getenv('STORAGE_TYPE', 'local')  # 'gcs' or 'local'
    
    if storage_type == 'gcs':
        return GCSStorageService()
    else:
        return LocalStorageService()
```

## Data Models

### Updated Event Model

```python
# events_data.json structure (updated)
{
    "id": "event_abc123",
    "name": "Tech Conference 2025",
    "cover_thumbnail": "https://storage.googleapis.com/picme-photos/thumbnails/event_abc123_thumb.jpg",
    "photos": [
        "https://storage.googleapis.com/picme-photos/events/event_abc123/photo1.jpg",
        "https://storage.googleapis.com/picme-photos/events/event_abc123/photo2.jpg"
    ]
}
```

### Cloud Storage Path Structure

```
GCS Bucket: picme-photos/
├── events/
│   ├── event_abc123/
│   │   ├── photo1.jpg
│   │   ├── photo2.jpg
│   │   └── photo3.jpg
│   └── event_xyz789/
│       └── photo1.jpg
├── thumbnails/
│   ├── event_abc123_thumb.jpg
│   └── event_xyz789_thumb.jpg
└── processed/
    ├── event_abc123/
    │   ├── person_001/
    │   │   ├── individual/
    │   │   │   └── photo1.jpg
    │   │   └── group/
    │   │       └── watermarked_photo2.jpg
    │   └── person_002/
    │       └── individual/
    │           └── photo3.jpg
```

## Error Handling

### Scenario 1: GCS Upload Failure
- **Condition**: Network error, invalid credentials, or quota exceeded
- **Handling**: 
  - Log detailed error message
  - Return error response to user
  - Do not save event/photo record to database
  - Retry upload once automatically

### Scenario 2: GCS Download Failure
- **Condition**: File not found or network error
- **Handling**:
  - Return 404 error to user
  - Log error for debugging
  - Display placeholder image in UI

### Scenario 3: Invalid Credentials
- **Condition**: GCS credentials file missing or invalid
- **Handling**:
  - Log critical error on startup
  - Fall back to local storage if configured
  - Display admin warning in logs

### Scenario 4: Signed URL Expiration
- **Condition**: User tries to access expired signed URL
- **Handling**:
  - Regenerate signed URL on request
  - Set appropriate expiration (1 hour for viewing, 5 minutes for downloads)

## Testing Strategy

### Unit Tests

1. **Storage Service Tests**
   - Test upload_file() with various file types
   - Test get_file_url() for public and private files
   - Test delete_file() success and failure cases
   - Test file_exists() for existing and non-existing files
   - Mock GCS client to avoid actual cloud calls

2. **Integration Tests**
   - Test end-to-end photo upload flow
   - Test photo retrieval and display
   - Test event deletion with photo cleanup
   - Use GCS emulator or test bucket

### Manual Testing

1. **Photo Upload Flow**
   - Upload event with photos
   - Verify photos appear in GCS bucket
   - Verify URLs are stored in database
   - Verify photos display correctly in UI

2. **Photo Processing Flow**
   - Upload event photos
   - Run facial recognition processing
   - Verify processed photos are stored in GCS
   - Verify correct folder structure in GCS

3. **Photo Retrieval Flow**
   - View event photos as user
   - Verify images load from GCS
   - Test download functionality
   - Verify signed URLs work correctly

4. **Error Scenarios**
   - Test with invalid GCS credentials
   - Test with network disconnected
   - Test with full storage quota
   - Verify appropriate error messages

## Implementation Notes

### GCS Setup Requirements

1. **Create GCS Bucket**
   ```bash
   gsutil mb -p your-project-id -c STANDARD -l us-central1 gs://picme-photos/
   ```

2. **Set Bucket Permissions**
   - Enable public access for group photos and thumbnails
   - Keep individual photos private (use signed URLs)

3. **Create Service Account**
   - Create service account in Google Cloud Console
   - Grant "Storage Object Admin" role
   - Download JSON credentials file

4. **Configure CORS (for direct browser uploads)**
   ```json
   [
     {
       "origin": ["http://localhost:5000", "https://yourdomain.com"],
       "method": ["GET", "POST", "PUT"],
       "responseHeader": ["Content-Type"],
       "maxAgeSeconds": 3600
     }
   ]
   ```

### Environment Variables

```bash
# .env file
STORAGE_TYPE=gcs  # or 'local' for development
GCS_BUCKET_NAME=picme-photos
GCS_PROJECT_ID=your-project-id
GCS_CREDENTIALS_PATH=./gcs-credentials.json
```

### Migration Strategy

1. **Phase 1: Implement Storage Layer**
   - Create storage service interfaces
   - Implement GCS and local storage services
   - Add configuration and factory

2. **Phase 2: Update Upload Endpoints**
   - Modify event photo upload to use storage service
   - Modify thumbnail upload to use storage service
   - Test uploads to GCS

3. **Phase 3: Update Processing**
   - Modify facial recognition processing to use storage service
   - Update processed photo storage paths
   - Test processing with GCS

4. **Phase 4: Update Retrieval**
   - Modify photo serving endpoints to use GCS URLs
   - Update frontend to use cloud URLs
   - Test photo display and downloads

5. **Phase 5: Migrate Existing Data (Optional)**
   - Script to upload existing local photos to GCS
   - Update database with new cloud URLs
   - Verify all photos accessible

### Performance Considerations

1. **CDN Integration**
   - Enable Cloud CDN for GCS bucket
   - Cache frequently accessed images
   - Reduce latency for global users

2. **Image Optimization**
   - Compress images before upload
   - Generate multiple sizes (thumbnail, medium, full)
   - Use WebP format for better compression

3. **Lazy Loading**
   - Load images on-demand in UI
   - Use progressive image loading
   - Implement pagination for large photo sets

4. **Caching**
   - Cache signed URLs for short duration
   - Cache public URLs indefinitely
   - Use browser caching headers

### Security Considerations

1. **Access Control**
   - Individual photos: Private (signed URLs only)
   - Group photos: Public or signed URLs
   - Thumbnails: Public
   - QR codes: Public

2. **Signed URL Expiration**
   - Viewing: 1 hour expiration
   - Downloads: 5 minutes expiration
   - Regenerate on-demand

3. **Credentials Management**
   - Store GCS credentials securely
   - Never commit credentials to git
   - Use environment variables or secret management
   - Rotate credentials periodically

## Design Decisions and Rationales

### Decision 1: Use Storage Abstraction Layer
**Rationale**: Allows switching between cloud providers or using local storage for development without changing application code. Makes testing easier and provides flexibility.

### Decision 2: Google Cloud Storage over AWS S3
**Rationale**: User specified GCS. GCS offers similar features to S3 with good Python SDK support, competitive pricing, and integration with other Google Cloud services.

### Decision 3: Signed URLs for Individual Photos
**Rationale**: Individual photos should be private and only accessible to the person in the photo. Signed URLs provide time-limited access without requiring authentication on every request.

### Decision 4: Public URLs for Group Photos
**Rationale**: Group photos are watermarked and intended to be shareable. Public URLs improve performance by enabling CDN caching and reducing signed URL generation overhead.

### Decision 5: Maintain Folder Structure in Cloud
**Rationale**: Organizing files by event_id and person_id in cloud storage mirrors the local structure, making migration easier and maintaining logical organization.

### Decision 6: Store URLs in Database
**Rationale**: Storing full cloud URLs in the database allows quick retrieval without reconstructing paths and enables easy migration between storage providers.

## Future Enhancements (Out of Scope)

1. Direct browser uploads to GCS (bypass server)
2. Automatic image resizing and optimization
3. Video storage support
4. Multi-region replication for global access
5. Automatic backup and disaster recovery
6. Image analytics and usage tracking
7. Integration with Cloud Vision API for enhanced facial recognition
