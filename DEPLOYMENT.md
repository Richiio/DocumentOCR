# Deployment Guide

This guide explains how to deploy the Document OCR application to Railway.

## Prerequisites

1. A [Railway](https://railway.app) account
2. Git repository pushed to GitHub (already done)

## Deployment Steps

### 1. Connect to Railway

1. Go to [Railway Dashboard](https://railway.app/dashboard)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Connect your GitHub account and select the DocumentOCR repository

### 2. Configure Environment

Railway will automatically detect the `railway.json` and `Dockerfile` in your repository. The deployment will:

- Build the Docker image with all OCR dependencies
- Install Python packages from `requirements.txt`
- Start the FastAPI server on the assigned port

### 3. Environment Variables (Optional)

If you need to configure any environment variables, you can add them in the Railway dashboard under the "Variables" tab of your service.

### 4. Deploy

1. Click "Deploy" in Railway
2. Wait for the build to complete (this may take 5-10 minutes for the first deployment)
3. Once deployed, Railway will provide a public URL for your application

## Accessing Your Application

After successful deployment:
- **Frontend**: Visit the Railway-provided URL
- **API Documentation**: Visit `https://your-railway-url/docs` for interactive API docs
- **Health Check**: Visit `https://your-railway-url/health` to verify the service is running

## Troubleshooting

### Build Failures
- Check the Railway build logs for specific error messages
- Ensure all dependencies in `requirements.txt` are compatible with the Docker environment
- Verify that Tesseract OCR installation works in the container

### Runtime Issues
- Check the application logs in Railway dashboard
- Verify the `/health` endpoint returns a successful response
- Ensure the OCR engines are properly initialized

### Performance
- OCR processing can be CPU-intensive
- Consider upgrading to a higher Railway plan for better performance
- Monitor usage in the Railway dashboard

## Alternative Deployment Options

If Railway doesn't meet your needs, consider these alternatives:

- **Heroku**: Similar Docker-based deployment
- **Vercel**: For frontend-only deployment (would need API separation)
- **AWS/GCP/Azure**: More complex but highly scalable
- **DigitalOcean App Platform**: Docker-based deployment

## Cost Considerations

Railway offers a generous free tier:
- 512MB RAM
- 1GB disk
- Limited CPU hours

For production OCR workloads, you may need a paid plan for better performance.