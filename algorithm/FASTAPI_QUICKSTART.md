# FastAPI Quickstart

## What Changed

This project now supports two inference modes:

- `process`: keep the original Spring Boot -> Python script flow
- `fastapi`: let Spring Boot call a long-running FastAPI service over HTTP

The default mode is still `process`, so the original behavior is preserved.

## Install Dependencies

```bash
cd algorithm
pip install -r requirements.txt
```

## Start the FastAPI Service

```bash
cd algorithm
uvicorn fastapi_service:app --host 127.0.0.1 --port 8000 --reload
```

## Health Check

Open:

```text
http://127.0.0.1:8000/health
```

If the weight file is not under `algorithm/weights/`, set this first:

```bash
set PEST_MODEL_PATH=E:\your_model_path\model.pth
```

## Switch Spring Boot to FastAPI Mode

Edit `src/main/resources/application.yml`:

```yaml
app:
  inference:
    mode: fastapi
```

To switch back to the original version, change it back to:

```yaml
app:
  inference:
    mode: process
```

## Available Endpoints

- `GET /health`
- `POST /predict`
- `POST /preprocess`

## Rollback Options

1. Quick config rollback:
   set `app.inference.mode` back to `process`
2. Git branch rollback:
   switch back to the baseline branch:

```bash
git switch baseline/pre_fastapi
```

3. Return the current branch to the baseline commit:

```bash
git reset --hard baseline/pre_fastapi
```

Use the third option only when you really want to discard later changes.
