#!/bin/bash

# Production environment startup script
# Azure Portal Startup Command: bash Startup/startup-prod.sh
#
# Workers formula: (2 x CPU cores) + 1
# Prod uses 2 workers — NLP apps are memory heavy; each worker loads its own model copy
# Increase only if App Service plan has 2+ cores AND sufficient RAM
# Reference: https://azure.microsoft.com/en-us/pricing/details/app-service/linux/
gunicorn --bind=0.0.0.0:$PORT --timeout 600 --workers 4 app:app