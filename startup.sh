#!/bin/bash
# Azure App Service startup script for FastAPI & Uvicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker ticket_api.main:app
