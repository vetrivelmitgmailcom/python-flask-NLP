#!/bin/bash

# UAT environment startup script
# Azure Portal Startup Command: bash Startup/startup-uat.sh
#
# Workers formula: (2 x CPU cores) + 1
# UAT uses 2 workers — mirrors production memory profile for realistic testing
# Reference: https://azure.microsoft.com/en-us/pricing/details/app-service/linux/
gunicorn --bind=0.0.0.0:$PORT --timeout 600 --workers 4 app:app