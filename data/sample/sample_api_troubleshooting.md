# API Troubleshooting Guide

This document contains common API and deployment problems.

## 401 Unauthorized

HTTP 401 means that the request is not properly authenticated. Typical causes include a missing API key, an invalid token, an expired token, or an incorrect Authorization header.

When debugging a 401 response, verify that the required credential is present and that the authentication format matches the API documentation.

## 403 Forbidden

HTTP 403 means that the server understood the request and may know who the client is, but the client does not have permission to access the requested resource.

A 403 is different from a 401: 401 is mainly about missing or invalid authentication, while 403 is mainly about insufficient permission.

## 500 Internal Server Error

HTTP 500 indicates an unexpected server-side failure. Check the application logs and stack trace. Common causes include unhandled exceptions, missing configuration, database failures, invalid file paths, and failures in external services.

## Docker port conflict

A Docker container may fail to expose an application when the host port is already in use. For example, mapping 8000:8000 fails if another process already owns port 8000.

The conflict can be resolved by stopping the other process or changing the host-side port mapping.

## Environment variables

Environment variables are commonly used for configuration such as model names, database paths, thresholds, and API credentials. A local .env file can be loaded by the application or Docker Compose.

Secrets should never be committed to a public repository.

## API key missing

If an application requires an external LLM service and the API key is missing, the backend should return a clear configuration error instead of silently failing.

For this project, a missing LLM key should prevent LLM generation while other non-LLM endpoints can continue working.
