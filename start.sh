#!/bin/bash
uvicorn landru_server:app --host 0.0.0.0 --port $PORT
