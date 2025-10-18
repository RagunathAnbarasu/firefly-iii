# Firefly III Registration Guide

## Password Requirements

Based on the codebase analysis:
- **Minimum Length**: 16 characters (as seen in ProfileFormRequest)
- **Validation Rule**: `secure_password` custom rule
- The password must pass the Verifier service validation

## Database Check

To verify if a user was created:

```bash
docker exec firefly_iii_db mysql -u firefly -pfirefly_password firefly -e "SELECT id, email, created_at, blocked FROM users ORDER BY id DESC LIMIT 5;"
```

## Current Status

Our verification shows:
- ✅ All Docker containers are running
- ✅ ML service is operational
- ✅ Redis is connected and working
- ✅ Session configuration is correct
- ✅ CSRF cookies are being set properly (verified with curl)
- ❌ **Users table is EMPTY** - no users have been created successfully

## The 419 Error

The 419 "Page Expired" error typically means:
1. **CSRF Token Mismatch** - The token sent doesn't match what the server expects
2. **Session Expired** - The session containing the token has expired
3. **Cookie Issues** - Browser not sending cookies back to server

## Troubleshooting Steps

### Step 1: Check Browser Cookies
1. Open browser DevTools (F12)
2. Go to Application > Cookies > http://localhost
3. Verify these cookies exist:
   - `XSRF-TOKEN`
   - `firefly_iii_session`
4. These cookies should be set when you load the registration page

### Step 2: Check Network Request
1. Open browser DevTools (F12) > Network tab
2. Try to register
3. Click on the POST request to `/register`
4. Check the "Cookies" section to verify cookies were sent
5. Check the "Form Data" section to verify `_token` field was sent

### Step 3: Use Incognito/Private Mode
Sometimes cached cookies can cause issues. Try:
1. Open an incognito/private window
2. Navigate to http://localhost/register
3. Try registering with a fresh session

### Step 4: Try a Different Browser
If the issue persists, try a different browser entirely.

### Step 5: Check Application Logs
```bash
# Check for any error messages
docker exec firefly_iii_app tail -100 storage/logs/ff3-audit-*.log | grep -i "error\|exception"

# Check container logs for PHP errors
docker logs firefly_iii_app 2>&1 | grep -i "error\|exception" | tail -20
```

## Manual Registration Workaround

If registration continues to fail, you can create a user directly in the database:

```bash
# Create user with email and password
docker exec firefly_iii_app php artisan firefly-iii:create-user --email=test@example.com

# This will prompt you for a password
# Use a strong password with at least 16 characters
```

## Important Notes

1. **Password Length**: Use a password with **at least 16 characters**
   - Example: `MyStrongPassword12345`
   
2. **First User**: The first user created gets admin privileges

3. **Single User Mode**: By default, Firefly III may be in single-user mode
   - Check `.env` for `SINGLE_USER_MODE=true`
   - After creating the first user, you may need to disable this to create more users

## Next Steps After User Creation

Once you successfully create a user and log in:

1. Navigate to **Import > Statement Upload**
2. Upload a PDF bank statement
3. Review the parsed transactions
4. Confirm the import

The ML service will automatically categorize transactions based on descriptions.

## Support Information

If issues persist:
- Check `storage/logs/` for detailed error messages
- Verify all environment variables in `.env`
- Ensure Redis is accessible from the app container
- Check that MariaDB is accepting connections
