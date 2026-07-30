#!/bin/bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker ticket_api.main:app
