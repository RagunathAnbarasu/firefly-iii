# Troubleshooting 419 "Page Expired" Error

## ✅ Fix Applied

The following changes have been made to resolve the 419 CSRF error:

### 1. Updated `.env` Configuration
Added session and proxy settings:
```env
SESSION_LIFETIME=120
SESSION_SECURE_COOKIE=false
SESSION_DOMAIN=localhost
TRUSTED_PROXIES=**
APP_URL=http://localhost
```

### 2. Cleared All Caches
- Configuration cache
- Application cache
- Route cache
- View cache
- Redis cache

### 3. Restarted Services
- Application container
- Redis container

## 🌐 Browser Steps (IMPORTANT!)

**You MUST do these steps for the fix to work:**

1. **Close ALL tabs/windows** with `localhost` open
2. **Clear browser cache and cookies** for `localhost`:
   - Chrome: `Ctrl+Shift+Delete` → Select "Cookies and other site data" → Clear
   - Firefox: `Ctrl+Shift+Delete` → Select "Cookies" → Clear
   - Edge: `Ctrl+Shift+Delete` → Select "Cookies and other site data" → Clear

3. **Open a NEW Incognito/Private window**:
   - Chrome: `Ctrl+Shift+N`
   - Firefox: `Ctrl+Shift+P`
   - Edge: `Ctrl+Shift+N`

4. **Navigate to** `http://localhost` (not `127.0.0.1`)

5. **Try registering again**

## 🔍 Why Did This Happen?

The 419 error occurs when:
- The CSRF token expires (session timeout)
- Browser cookies are blocked or corrupted
- Session driver isn't configured correctly
- Trusted proxy settings are missing (common in Docker)

## 🛠️ If Still Not Working

### Option 1: Try Different URL
If using `127.0.0.1`, try `http://localhost` instead (or vice versa)

### Option 2: Check Session Cookie
1. Open browser Developer Tools (F12)
2. Go to "Application" or "Storage" tab
3. Look for cookies under `localhost`
4. Delete all cookies
5. Refresh page

### Option 3: Check Docker Logs
```bash
docker logs firefly_iii_app | grep -i "session\|csrf\|419"
```

### Option 4: Verify Redis Connection
```bash
docker exec firefly_iii_redis redis-cli -a redis_password ping
# Should return: PONG
```

### Option 5: Re-run Fix Script
```bash
./fix-csrf-error.sh
```

### Option 6: Check Environment Variables
```bash
docker exec firefly_iii_app env | grep -E "SESSION|APP_URL|TRUSTED"
```

## 🔧 Manual Fix (Alternative)

If the script didn't work, manually run these commands:

```bash
# Stop containers
docker compose down

# Start containers
docker compose up -d

# Wait for startup
sleep 10

# Clear caches
docker exec firefly_iii_app php artisan config:clear
docker exec firefly_iii_app php artisan cache:clear
docker exec firefly_iii_app php artisan config:cache

# Flush Redis
docker exec firefly_iii_redis redis-cli -a redis_password FLUSHALL
```

## 🚨 Common Mistakes

1. ❌ **Not clearing browser cache** - Old cookies will still cause issues
2. ❌ **Using cached tabs** - Always use a fresh incognito window
3. ❌ **Using 127.0.0.1 instead of localhost** - Can cause cookie mismatch
4. ❌ **Not waiting for services to restart** - Give it 10-15 seconds
5. ❌ **Browser extensions blocking cookies** - Try disabling ad blockers

## ✅ Success Indicators

You'll know it's working when:
- Registration page loads without errors
- Form submission completes successfully
- No 419 error on form submit
- You see the login page after registration

## 📞 Still Having Issues?

Check these files:
- `docker logs firefly_iii_app`
- `docker logs firefly_iii_redis`
- Browser console (F12) for JavaScript errors

Common additional fixes:
1. Restart your entire Docker environment: `docker compose down && docker compose up -d`
2. Try a completely different browser
3. Check if your system clock is correct (time sync issues can affect sessions)

## 🎯 Test That It's Fixed

Run this command to test the application:
```bash
curl -I http://localhost/register | grep -E "HTTP|Set-Cookie"
```

You should see:
- HTTP status code (200 or 302)
- Set-Cookie headers with session information

## 💡 Prevention

To avoid this in the future:
- Don't let the registration page sit idle for too long (session timeout)
- Always use the same URL format (http://localhost)
- Keep browser cookies enabled
- Don't navigate away during registration

---

**The fix has been applied! Just clear your browser cache and try again in an incognito window.**
