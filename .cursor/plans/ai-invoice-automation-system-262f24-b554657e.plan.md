<!-- b554657e-dc63-45cb-9a76-8368283a0ac7 0738b8be-9f9b-43c4-8ffc-745674839281 -->
# AI Invoice Automation System - Implementation Plan

## Architecture Overview

**Backend (FastAPI):**

- FastAPI application with dependency injection using `dependency-injector`
- Async database operations with Alembic migrations
- OpenAI Vision API for invoice extraction
- Background tasks for processing
- CSV logging to local filesystem
- Mock SAP endpoint for integration testing

**Frontend (Next.js):**

- Invoice upload (bulk support)
- Real-time dashboard with Supabase Realtime
- Settings UI for dynamic field configuration
- System status/logs viewer
- Manual review and correction interface

**Database (Supabase PostgreSQL):**

- `invoices` table with JSON field for extracted data
- `field_configurations` table for dynamic field definitions
- `validation_rules` table linked to field configurations
- `system_logs` table for audit trail
- `sap_logs` table for integration tracking

## Database Schema (Alembic Migrations)

**Invoices Table:**

- id (UUID, primary key)
- user_id (UUID, foreign key to auth.users)
- file_path (text) - Supabase Storage path
- extracted_data (JSONB) - All extracted fields in JSON format
- status (enum: pending, processing, extracted, validated, flagged, integrated)
- confidence_scores (JSONB) - Per-field confidence
- validation_errors (JSONB) - Validation issues
- created_at, updated_at (timestamps)
- sap_integration_status (text)
- sap_response (JSONB)

**Field Configurations Table:**

- id (UUID, primary key)
- field_name (text, unique)
- display_name (text)
- field_type (enum: text, number, date, currency)
- is_required (boolean)
- validation_rule_id (UUID, foreign key)
- prompt_instruction (text) - Custom instruction for AI extraction
- created_at, updated_at (timestamps)

**Validation Rules Table:**

- id (UUID, primary key)
- field_name (text)
- rule_type (enum: regex, range, custom)
- rule_config (JSONB)
- error_message (text)
- created_at, updated_at (timestamps)

**System Logs Table:**

- id (UUID, primary key)
- invoice_id (UUID, foreign key)
- log_type (enum: upload, extract, validate, integrate)
- message (text)
- metadata (JSONB)
- created_at (timestamp)

**SAP Logs Table:**

- id (UUID, primary key)
- invoice_id (UUID, foreign key)
- request_payload (JSONB)
- response_payload (JSONB)
- status_code (integer)
- error_message (text)
- created_at (timestamp)

## Backend Structure

```
be-invoice/
├── app/
│   ├── __init__.py
│   ├── __main__.py          # Entry point: python -m app
│   ├── main.py              # FastAPI app initialization
│   ├── containers.py        # Dependency injection container
│   ├── config.py            # Settings/configuration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── invoice.py
│   │   ├── field_config.py
│   │   ├── validation_rule.py
│   │   ├── system_log.py
│   │   └── sap_log.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── invoice.py
│   │   ├── field_config.py
│   │   └── upload.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── invoice_service.py
│   │   ├── extraction_service.py    # OpenAI Vision API
│   │   ├── validation_service.py
│   │   ├── sap_service.py           # Mock SAP integration
│   │   └── logging_service.py       # CSV + DB logging
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── invoice_repository.py
│   │   ├── field_config_repository.py
│   │   └── log_repository.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── invoices.py
│   │   │   ├── upload.py
│   │   │   ├── settings.py
│   │   │   ├── sap.py              # Mock SAP endpoint
│   │   │   └── logs.py
│   │   └── dependencies.py         # FastAPI dependencies
│   ├── tasks/
│   │   ├── __init__.py
│   │   └── process_invoice.py      # Background task
│   └── utils/
│       ├── __init__.py
│       └── supabase_client.py
├── alembic/
│   ├── versions/
│   └── env.py
├── logs/
│   └── invoice_processing.csv
├── pyproject.toml
└── .env
```

## Frontend Structure

```
fe-invoice/app/
├── (protected)/
│   ├── invoices/
│   │   ├── page.tsx              # Invoice list with realtime
│   │   ├── [id]/
│   │   │   └── page.tsx          # Invoice detail/review
│   │   └── upload/
│   │       └── page.tsx          # Bulk upload interface
│   ├── settings/
│   │   ├── page.tsx              # Field configuration UI
│   │   └── system-status/
│   │       └── page.tsx          # Logs viewer
│   └── layout.tsx
└── api/
    └── upload/
        └── route.ts              # Next.js API route for upload
```

## Implementation Steps

### Phase 1: Backend Foundation

1. Set up FastAPI app with dependency injection (`containers.py`, `main.py`)
2. Configure async Supabase client and database connection
3. Create Alembic setup and initial migration for all tables
4. Implement SQLAlchemy async models in `models/` folder
5. Create Pydantic schemas for API validation

### Phase 2: Core Services

1. Implement `ExtractionService` using OpenAI Vision API (GPT-4 Vision)

   - Accept dynamic field list from settings
   - Generate JSON extraction prompt
   - Parse and structure extracted data

2. Implement `InvoiceService` for CRUD operations
3. Implement `ValidationService` with dynamic rule evaluation
4. Implement `LoggingService` for CSV + database logging
5. Create background task processor (`process_invoice.py`)

### Phase 3: API Endpoints

1. Upload endpoint (accepts multiple files, triggers background tasks)
2. Invoice CRUD endpoints (list, get, update)
3. Settings endpoints (field configuration CRUD)
4. System logs endpoint (with filtering)
5. SAP logs endpoint
6. Mock SAP integration endpoint (`/api/sap/mock`)

### Phase 4: Frontend Integration

1. Upload page with drag-and-drop bulk upload
2. Invoice dashboard with Supabase Realtime subscriptions
3. Invoice detail page with inline editing
4. Settings page for field configuration (add/edit/delete fields)
5. System status page showing logs and integration status
6. Integration with FastAPI backend via API calls only for POST and fetching data from Supabase and it should be real time

### Phase 5: Integration & Logging

1. Implement CSV logging in `logs/invoice_processing.csv`
2. Connect SAP mock endpoint to validation flow
3. Implement realtime status updates via Supabase
4. Error handling and exception logging

## Key Technical Decisions

- **Dependency Injection**: Use `containers.py` with DeclarativeContainer, wire to FastAPI via `app.container = container`
- **Database**: All operations async with SQLAlchemy 2.0 async, Alembic for migrations
- **Extraction**: OpenAI Vision API with dynamic JSON schema based on field configurations
- **Background Tasks**: FastAPI BackgroundTasks for async processing
- **Logging**: Dual logging (CSV file + database) for audit trail
- **Authentication**: Supabase Auth (username/password) integrated with FastAPI
- **Field System**: Fully dynamic - users configure fields in settings, which drive extraction prompts and validation