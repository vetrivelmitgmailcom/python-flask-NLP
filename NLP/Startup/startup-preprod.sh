#!/bin/bash
# Development environment startup script
# Azure Portal Startup Command: bash Startup/startup-dev.sh
#
# Workers formula: (2 x CPU cores) + 1
# Dev uses 2 workers — lower memory pressure, faster startup
# Reference: https://azure.microsoft.com/en-us/pricing/details/app-service/linux/
gunicorn --bind=0.0.0.0:$PORT --timeout 600 --workers 4 app:app