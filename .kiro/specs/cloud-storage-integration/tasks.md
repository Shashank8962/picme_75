# Implementation Plan

- [ ] 1. Set up Google Cloud Storage infrastructure
  - Create GCS bucket named "picme-photos" in Google Cloud Console
  - Configure bucket permissions (public access for group photos/thumbnails, private for individual photos)
  - Create service account with "Storage Object Admin" role
  - Download service account JSON credentials file
  - Configure CORS settings for the bucket to allow browser access
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 5.1_

- [ ] 2. Create storage service abstraction layer
  - [x] 2.1 Create base storage service interface


    - Create `backend/storage_service.py` with abstract `StorageService` class
    - Define abstract methods: `upload_file()`, `download_file()`, `delete_file()`, `file_exists()`, `get_file_url()`, `list_files()`
    - Add type hints and docstrings for all methods
    - _Requirements: 5.1, 5.2_


  
  - [ ] 2.2 Implement Google Cloud Storage service
    - Create `backend/gcs_storage_service.py` implementing `StorageService` interface
    - Install `google-cloud-storage` package via pip
    - Implement `upload_file()` method to upload files to GCS bucket
    - Implement `get_file_url()` method to generate public URLs and signed URLs
    - Implement `delete_file()`, `file_exists()`, and `list_files()` methods


    - Add error handling for GCS API failures
    - _Requirements: 1.1, 1.2, 2.1, 3.1, 3.2, 5.2_
  
  - [ ] 2.3 Implement local storage service for development
    - Create `backend/local_storage_service.py` implementing `StorageService` interface



    - Implement all methods to work with local file system
    - Maintain compatibility with existing local folder structure
    - Return local file URLs in format `/uploads/...`
    - _Requirements: 5.3_
  


  - [ ] 2.4 Create storage factory
    - Create `backend/storage_factory.py` with `get_storage_service()` function
    - Read `STORAGE_TYPE` environment variable to determine storage type
    - Return appropriate storage service instance (GCS or local)
    - Add validation for required environment variables
    - _Requirements: 5.1, 5.3, 5.4, 5.5_




- [ ] 3. Update event photo upload functionality
  - [ ] 3.1 Modify event creation endpoint
    - Update `/api/create_event` endpoint in `backend/app.py`
    - Replace local file saving with `storage_service.upload_file()`
    - Store returned cloud URLs in events_data.json
    - Update thumbnail upload to use storage service
    - Handle upload errors and return appropriate error messages
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 4.1, 4.2_
  
  - [ ] 3.2 Update photo upload endpoint
    - Modify photo upload logic to use storage service
    - Generate appropriate GCS paths: `events/{event_id}/{filename}`
    - Store cloud URLs in database/JSON
    - Add retry logic for failed uploads
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [ ] 4. Update facial recognition processing
  - [ ] 4.1 Modify image processing function
    - Update `process_images()` function in `backend/app.py`
    - Change processed photo storage to use storage service
    - Upload processed photos to GCS with paths: `processed/{event_id}/{person_id}/individual/` and `processed/{event_id}/{person_id}/group/`
    - Store cloud URLs for processed photos
    - _Requirements: 2.1, 2.2, 2.4_
  
  - [ ] 4.2 Update photo retrieval for facial recognition
    - Modify code that loads images for facial recognition processing
    - Download images from GCS when needed for processing
    - Handle cloud storage access errors gracefully
    - _Requirements: 2.3, 2.5_

- [ ] 5. Update photo retrieval and serving
  - [ ] 5.1 Modify photo serving endpoints
    - Update endpoints that serve photos to use cloud URLs
    - For individual photos: Generate signed URLs with 1-hour expiration
    - For group photos: Use public URLs or signed URLs
    - Update `/api/events/<event_id>/photos` endpoint
    - Update `/api/events/<event_id>/my-photos` endpoint
    - _Requirements: 3.1, 3.2, 3.3, 3.5_
  
  - [ ] 5.2 Update frontend to use cloud URLs
    - Modify event discovery page to load thumbnails from cloud URLs
    - Update event detail page to display photos from cloud URLs
    - Update personal photo gallery to load photos from cloud URLs
    - Ensure download functionality works with cloud URLs
    - _Requirements: 3.1, 3.3, 4.3_
  
  - [ ] 5.3 Implement URL caching
    - Cache signed URLs for short duration to reduce API calls
    - Implement cache invalidation when photos are deleted
    - Add cache headers for public URLs
    - _Requirements: 3.4_

- [ ] 6. Add configuration and environment setup
  - [ ] 6.1 Create environment configuration
    - Add environment variables to `.env` file: `STORAGE_TYPE`, `GCS_BUCKET_NAME`, `GCS_PROJECT_ID`, `GCS_CREDENTIALS_PATH`
    - Create `.env.example` file with sample configuration
    - Add GCS credentials file to `.gitignore`
    - Document environment setup in README
    - _Requirements: 5.1, 5.4_
  
  - [ ] 6.2 Add startup validation
    - Validate GCS configuration on application startup
    - Test GCS connection and credentials
    - Log appropriate error messages if configuration is invalid
    - Fall back to local storage if GCS is not configured
    - _Requirements: 5.4, 5.5_

- [ ] 7. Update event deletion functionality
  - Modify event deletion endpoint to delete photos from cloud storage
  - Delete all photos associated with event from GCS bucket
  - Delete processed photos for the event
  - Handle errors if cloud deletion fails
  - _Requirements: 2.1, 2.2_

- [ ] 8. Test cloud storage integration
  - [ ] 8.1 Test photo upload flow
    - Upload event with photos and verify they appear in GCS bucket
    - Verify cloud URLs are stored correctly in database
    - Test thumbnail upload and storage
    - Verify photos display correctly in UI from cloud URLs
    - _Requirements: 1.1, 1.2, 1.3, 4.1, 4.2_
  
  - [ ] 8.2 Test facial recognition processing
    - Upload event photos and run facial recognition
    - Verify processed photos are stored in GCS with correct folder structure
    - Verify individual and group photos are separated correctly
    - Test photo retrieval after processing
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  
  - [ ] 8.3 Test photo viewing and downloading
    - View event photos as user and verify images load from GCS
    - Test signed URL generation for individual photos
    - Test public URL access for group photos
    - Test photo download functionality
    - Verify signed URLs expire correctly
    - _Requirements: 3.1, 3.2, 3.3_
  
  - [ ] 8.4 Test error scenarios
    - Test with invalid GCS credentials
    - Test with network disconnected
    - Test event deletion with cloud photos
    - Verify appropriate error messages are displayed
    - Test fallback to local storage in development mode
    - _Requirements: 1.4, 2.5, 3.5, 5.3, 5.4_
