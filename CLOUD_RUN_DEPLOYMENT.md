# Cloud Run Deployment Guide

## Prerequisites
- Google Cloud Project with billing enabled
- `gcloud` CLI installed and authenticated
- Docker installed locally

## Step 1: Create Cloud SQL PostgreSQL Instance

```bash
# Set variables
PROJECT_ID="your-project-id"
REGION="us-central1"
INSTANCE_NAME="sancap-db"
DB_USER="postgres"
DB_PASSWORD="your-secure-password"

# Create the instance
gcloud sql instances create $INSTANCE_NAME \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=$REGION \
  --project=$PROJECT_ID

# Create database
gcloud sql databases create sancap \
  --instance=$INSTANCE_NAME \
  --project=$PROJECT_ID

# Set root password
gcloud sql users set-password postgres \
  --instance=$INSTANCE_NAME \
  --password=$DB_PASSWORD \
  --project=$PROJECT_ID
```

## Step 2: Get Cloud SQL Connection Name

```bash
gcloud sql instances describe $INSTANCE_NAME \
  --project=$PROJECT_ID \
  --format="value(connectionName)"
# Output: project-id:region:instance-name
```

## Step 3: Create Dockerfile for Cloud Run

Create `Dockerfile` in project root:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Run migrations and start gunicorn
CMD python manage.py migrate && \
    gunicorn config.wsgi:application \
    --bind 0.0.0.0:8080 \
    --workers 4 \
    --timeout 60
```

## Step 4: Build and Push Docker Image to Artifact Registry

```bash
# Configure Docker auth
gcloud auth configure-docker us-central1-docker.pkg.dev

# Set image variables
IMAGE_NAME="us-central1-docker.pkg.dev/$PROJECT_ID/sancap/app"

# Build image
docker build -t $IMAGE_NAME:latest .

# Push to Artifact Registry
docker push $IMAGE_NAME:latest
```

## Step 5: Deploy to Cloud Run

```bash
# Get Cloud SQL connection name (from Step 2)
CLOUD_SQL_CONNECTION="$PROJECT_ID:$REGION:$INSTANCE_NAME"

# Deploy
gcloud run deploy sancap-app \
  --image=$IMAGE_NAME:latest \
  --platform=managed \
  --region=$REGION \
  --set-env-vars=\
"USE_CLOUD_SQL=True,\
CLOUD_SQL_CONNECTION_NAME=$CLOUD_SQL_CONNECTION,\
DB_USER=postgres,\
DB_PASSWORD=$DB_PASSWORD,\
DB_NAME=sancap,\
DEBUG=False,\
SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')" \
  --add-cloudsql-instances=$CLOUD_SQL_CONNECTION \
  --allow-unauthenticated \
  --memory=512Mi \
  --cpu=1 \
  --timeout=300 \
  --max-instances=10 \
  --project=$PROJECT_ID
```

## Step 6: Enable Cloud SQL Auth Proxy (IAM best practice)

Instead of using passwords, use IAM authentication:

```bash
# Create Cloud SQL Client service account
gcloud iam service-accounts create cloud-run-db \
  --project=$PROJECT_ID

# Grant Cloud SQL Client role
gcloud projects add-iam-policy-binding $PROJECT_ID \
  --member="serviceAccount:cloud-run-db@$PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/cloudsql.client"

# Deploy with service account
gcloud run deploy sancap-app \
  --service-account=cloud-run-db@$PROJECT_ID.iam.gserviceaccount.com \
  # ... other flags from Step 5
```

## Step 7: Verify Deployment

```bash
# Get service URL
gcloud run services describe sancap-app \
  --region=$REGION \
  --project=$PROJECT_ID \
  --format='value(status.url)'

# Check logs
gcloud run logs read sancap-app \
  --region=$REGION \
  --project=$PROJECT_ID \
  --limit=50
```

## Backup & Recovery

```bash
# Create on-demand backup
gcloud sql backups create \
  --instance=$INSTANCE_NAME \
  --project=$PROJECT_ID

# List backups
gcloud sql backups list \
  --instance=$INSTANCE_NAME \
  --project=$PROJECT_ID

# Restore from backup
gcloud sql backups restore BACKUP_ID \
  --backup-instance=$INSTANCE_NAME \
  --project=$PROJECT_ID
```

## Important Notes

1. **Cost**: Cloud SQL + Cloud Run are pay-as-you-go; monitor usage
2. **Migrations**: Always run `manage.py migrate` before deploying
3. **Static files**: Collected to `staticfiles/` directory; serve from Cloud Storage if needed
4. **Security**: Use IAM auth instead of passwords in production
5. **Monitoring**: Set up Cloud Logging alerts for errors
