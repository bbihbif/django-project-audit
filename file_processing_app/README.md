# Secure File Processing & Metadata API

This Django app is a backend-first portfolio implementation for a secure cloud media pipeline.

It demonstrates:

- S3/MinIO-style object storage records and presigned upload-session generation.
- Chunked upload tracking with resumable chunk records.
- MIME validation, extension spoofing protection, blocked executable uploads, and risk scoring.
- Async worker-style processing for virus scan, metadata extraction, compression, and thumbnails.
- Metadata records for dimensions, duration, codec, bitrate, EXIF-like data, and compression ratio.
- Temporary signed share links and access audit logs.
- JavaScript frontend pages backed by Django JSON APIs.

Run it at:

```text
http://127.0.0.1:8000/file-processing/
```

Useful endpoints:

```text
GET  /file-processing/api/state/
POST /file-processing/api/uploads/session/
POST /file-processing/api/uploads/<upload_id>/chunks/
POST /file-processing/api/process/
POST /file-processing/api/files/<id>/share/
```
