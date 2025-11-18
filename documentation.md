# Django JWT Authentication - Debugging Guide

## Common Issues & Solutions

### 1. Server Won't Start
**Error:** `ModuleNotFoundError: No module named 'rest_framework'`
```bash
pip install -r requirements.txt
```

**Error:** `django.core.exceptions.ImproperlyConfigured`
```bash
python manage.py migrate
```

### 2. Authentication Errors
**Error:** `401 Unauthorized` on login
- Check username/password in request body
- Verify user exists: `python manage.py shell` → `User.objects.all()`

**Error:** `403 Forbidden` on protected endpoint
- Check Authorization header: `Bearer <access_token>`
- Verify token not expired (60min default)

### 3. Token Issues
**Error:** `Invalid token` or `Token has expired`
- Get new token from `/api/auth/login/`
- Check SIMPLE_JWT settings in settings.py

### 4. Database Issues
**Error:** `no such table: auth_user`
```bash
python manage.py migrate
```

## Debug Commands

### Check Database
```bash
python manage.py shell
>>> from django.contrib.auth.models import User
>>> User.objects.all()
```

### Test Endpoints Manually
```bash
# Register
curl -X POST http://127.0.0.1:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'

# Login
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'

# Protected (replace TOKEN)
curl -X GET http://127.0.0.1:8000/api/auth/protected/ \
  -H "Authorization: Bearer TOKEN"
```

### Enable Debug Logging
Add to settings.py:
```python
LOGGING = {
    'version': 1,
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'DEBUG',
        },
    },
}
```

### Postman Debugging
1. Check request method (POST/GET)
2. Verify Content-Type header
3. Check raw JSON body format
4. Copy access_token from login response
5. Paste in Authorization header as `Bearer <token>`

## Quick Fixes
- **CORS issues:** Add `django-cors-headers` to requirements.txt
- **Token refresh:** Use refresh_token to get new access_token
- **Password validation:** Check AUTH_PASSWORD_VALIDATORS in settings.py