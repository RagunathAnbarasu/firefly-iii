#!/bin/bash

echo "=== Firefly III User Creation Script ==="
echo ""
echo "This script will create a new user in Firefly III"
echo "Password requirements: At least 16 characters"
echo ""

# Prompt for email
read -p "Enter email address: " EMAIL

# Prompt for password (hidden input)
read -sp "Enter password (min 16 chars): " PASSWORD
echo ""
read -sp "Confirm password: " PASSWORD_CONFIRM
echo ""

# Check password length
if [ ${#PASSWORD} -lt 16 ]; then
    echo "❌ Error: Password must be at least 16 characters long"
    exit 1
fi

# Check passwords match
if [ "$PASSWORD" != "$PASSWORD_CONFIRM" ]; then
    echo "❌ Error: Passwords do not match"
    exit 1
fi

# Check if user already exists
USER_EXISTS=$(docker exec firefly_iii_db mysql -u firefly -pfirefly_password firefly -se "SELECT COUNT(*) FROM users WHERE email='$EMAIL'")

if [ "$USER_EXISTS" -gt 0 ]; then
    echo "❌ Error: User with email $EMAIL already exists"
    exit 1
fi

echo ""
echo "Creating user..."

# Create user directly in database
HASHED_PASSWORD=$(docker exec firefly_iii_app php -r "echo password_hash('$PASSWORD', PASSWORD_BCRYPT);")

docker exec firefly_iii_db mysql -u firefly -pfirefly_password firefly <<EOF
INSERT INTO users (created_at, updated_at, email, password, blocked, blocked_code)
VALUES (NOW(), NOW(), '$EMAIL', '$HASHED_PASSWORD', 0, NULL);
EOF

if [ $? -eq 0 ]; then
    echo "✅ User created successfully!"
    echo ""
    echo "You can now log in with:"
    echo "  Email: $EMAIL"
    echo "  Password: (the password you just entered)"
    echo ""
    echo "Navigate to: http://localhost/login"
else
    echo "❌ Error creating user"
    exit 1
fi
