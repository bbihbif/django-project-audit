# Ownership Hardening Phase Report

Date: 2026-06-01

Scope: `CartItem`, `Order`, `LearningProfile`, `LearningSession`, `WeeklyGoal`, `FileAsset`, and `ShareLink`.

## Ownership Audit

| Resource | Ownership model | Protection added / verified |
| --- | --- | --- |
| `CartItem` | Direct `user` foreign key | Verified existing DRF queryset filtering by `request.user`; legacy cart helpers already read/write through `request.user`. |
| `Order` | Direct `user` foreign key | Verified existing DRF queryset filtering by `request.user`; state payloads already return only authenticated user's orders. |
| `LearningProfile` | Direct one-to-one `user` relationship | Added DRF queryset filtering by `request.user`; learning state now renders the authenticated user's profile instead of shared demo data. |
| `LearningSession` | Direct `user` foreign key | Added DRF queryset filtering by `request.user`; create endpoints now save sessions for `request.user`; snapshot data is scoped to `request.user`. |
| `WeeklyGoal` | Direct `user` foreign key | Added DRF queryset filtering by `request.user`; toggle endpoints now fetch goals through `request.user.learning_goals`, returning 404 for another user's goals. |
| `FileAsset` | Added nullable `owner` foreign key to user | Added owner column and migration; upload creation stores `request.user`; file list/detail querysets filter by owner; chunk receipt requires owned upload session. |
| `ShareLink` | Indirect ownership through `ShareLink.file.owner` | Added share-link querysets filtered through `file__owner`; share creation requires the requested file to belong to `request.user`. |

## Protections Added

- Scoped learning tracker DRF ViewSet querysets to `request.user`.
- Scoped learning tracker state/create/toggle APIViews and legacy JSON endpoints to `request.user`.
- Added `ensure_profile(user)` so authenticated users can have isolated learning snapshots without falling back to the shared demo account.
- Added `FileAsset.owner` and migration `file_processing_app/migrations/0002_fileasset_owner.py`.
- Stored the authenticated user as owner when creating upload sessions.
- Restricted file chunk uploads to upload sessions owned by the authenticated user.
- Restricted file snapshots and metrics to files owned by the authenticated user.
- Scoped `FileAsset`, `ProcessingJob`, `UploadChunk`, `ShareLink`, and `AccessLog` DRF querysets through file ownership.
- Restricted share-link creation to files owned by the authenticated user.

## Test Runs

- After learning tracker ownership changes: `.venv\Scripts\python.exe manage.py test` failed because one test still expected demo-user goals.
- After updating the learning tracker test fixture: `.venv\Scripts\python.exe manage.py test` passed, 30 tests OK.
- After file ownership changes: `.venv\Scripts\python.exe manage.py test` failed because one test attempted to share an unowned seeded demo file.
- After updating the file-processing test fixture: `.venv\Scripts\python.exe manage.py test` passed, 30 tests OK.
