<?php

/**
 * config/firefly.php - Add ML service configuration
 * 
 * Add this to your existing firefly.php configuration file
 */

return [
    // ... existing configuration ...
    
    /*
    |--------------------------------------------------------------------------
    | ML Service Configuration
    |--------------------------------------------------------------------------
    |
    | Configuration for the Machine Learning statement parser service
    |
    */
    'ml_service_url' => env('ML_SERVICE_URL', 'http://ml_service:5000'),
    'ml_service_timeout' => env('ML_SERVICE_TIMEOUT', 60),
    'ml_service_enabled' => env('ML_SERVICE_ENABLED', true),
];
