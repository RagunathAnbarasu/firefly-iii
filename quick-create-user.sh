#!/bin/bash

echo "=== Firefly III Quick User Creation ==="
echo ""
echo "This script uses the built-in Artisan command to create a test user."
echo ""
echo "🔐 Password requirements: At least 16 characters"
echo ""

# Prompt for email
read -p "Enter email address: " EMAIL

if [ -z "$EMAIL" ]; then
    echo "❌ Error: Email is required"
    exit 1
fi

echo ""
echo "Creating user with admin privileges..."
echo "You will be prompted to enter a password."
echo ""

# Use the built-in command
docker exec -it firefly_iii_app php artisan system:create-first-user "$EMAIL"

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ User created successfully!"
    echo ""
    echo "📝 Login at: http://localhost/login"
    echo "   Email: $EMAIL"
    echo ""
else
    echo ""
    echo "❌ Error creating user"
    exit 1
fi
