# Firefly III - Design Documentation

## Overview

Firefly III is a self-hosted personal finance manager built with modern web technologies. It follows a traditional MVC (Model-View-Controller) architecture using Laravel 12 framework with PHP 8.4+, and uses MariaDB/MySQL as the database backend.

## Architecture Layers

### 1. **Presentation Layer (Views)**

The presentation layer uses **TwigBridge** for templating (not Blade templates), which provides a powerful templating engine with inheritance and component support.

**Location:** `resources/views/`

**Key Components:**
- Twig templates (`.twig` files)
- JavaScript components (`resources/assets/`)
- CSS/SCSS styling
- Frontend form helpers and facades

**Technologies:**
- TwigBridge for template rendering
- AdminLTE 4 for UI framework
- JavaScript/jQuery for client-side interactions
- Bootstrap for responsive design

### 2. **Controller Layer**

Controllers handle HTTP requests, orchestrate business logic, and return responses.

**Location:** `app/Http/Controllers/`

**Structure:**
- **Feature-based organization** (e.g., `Account/`, `Transaction/`, `Budget/`)
- Each feature typically has:
  - `IndexController.php` - List/overview pages
  - `CreateController.php` - Creation forms and logic
  - `EditController.php` - Update operations
  - `DeleteController.php` - Deletion operations
  - `ShowController.php` - Display individual records

**Key Controllers:**
- `HomeController` - Dashboard and main page
- `Transaction/` - Transaction management (create, edit, bulk operations)
- `Account/` - Account management (assets, expenses, revenue)
- `Budget/` - Budget management and limits
- `Category/` - Transaction categorization
- `Bill/` - Recurring bill tracking
- `Report/` - Financial reporting
- `Export/` - Data export functionality
- `Import/` (to be created) - Data import functionality

### 3. **Model Layer**

Laravel Eloquent ORM models represent database tables and relationships.

**Location:** `app/Models/`

**Core Models:**
- `Transaction.php` - Individual transaction entries
- `TransactionJournal.php` - Transaction journal (group of transactions)
- `TransactionGroup.php` - Logical grouping of journals
- `Account.php` - Financial accounts (asset, expense, revenue, liability)
- `Category.php` - Transaction categories
- `Budget.php` & `BudgetLimit.php` - Budget management
- `Bill.php` - Recurring bills
- `Tag.php` - Transaction tags
- `Rule.php` & `RuleGroup.php` - Automation rules
- `Recurrence.php` - Recurring transactions
- `Attachment.php` - File attachments

**Relationships:**
- Transactions belong to journals
- Journals belong to groups
- Accounts have many transactions
- Categories/Budgets/Tags are many-to-many with transactions

### 4. **Service Layer**

Business logic and data processing services.

**Location:** `app/Services/`

**Purpose:**
- Complex business logic
- Data transformation
- External API integrations
- Report generation
- Import/Export processing

### 5. **Repository Layer**

Data access abstraction layer implementing the Repository pattern.

**Location:** `app/Repositories/`

**Purpose:**
- Abstract database queries
- Consistent data access interface
- Testability and maintainability
- Query optimization

**Pattern:**
```php
Interface: JournalRepositoryInterface
Implementation: JournalRepository
Binding: Service Provider
```

### 6. **Middleware Layer**

Request filtering and authentication.

**Location:** `app/Http/Middleware/`

**Key Middleware:**
- `user-full-auth` - Authenticated user with 2FA
- `user-simple-auth` - Basic authentication
- `user-not-logged-in` - Guest-only routes
- `admin` - Admin role verification
- `binders-only` - API/system routes
- `IsDemoUser` - Demo mode restrictions

### 7. **API Layer**

RESTful API for external integrations.

**Location:** `app/Api/` and `routes/api.php`

**Features:**
- Laravel Passport OAuth2 authentication
- RESTful endpoints for all resources
- JSON API format
- Fractal transformers for data serialization
- API versioning support

### 8. **Database Layer**

**Database:** MariaDB/MySQL (PostgreSQL also supported)

**Migrations:** `database/migrations/`

**Key Tables:**
- `users` - User accounts
- `accounts` - Financial accounts
- `transactions` - Transaction records
- `transaction_journals` - Journal entries
- `transaction_groups` - Transaction groupings
- `categories` - Categories
- `budgets` - Budget definitions
- `budget_limits` - Budget constraints
- `bills` - Recurring bills
- `rules` - Automation rules
- `attachments` - File uploads

## Component Interactions

### Request Flow

```
1. HTTP Request → routes/web.php
2. Middleware Stack → Authentication, Authorization
3. Controller → Handle request, validate input
4. Repository → Data access
5. Service → Business logic (if needed)
6. Model → Database interaction (via Eloquent)
7. Repository → Return data
8. Controller → Prepare response
9. View (Twig) → Render HTML
10. HTTP Response → Return to client
```

### Transaction Creation Flow

```
User Form Submission
    ↓
TransactionController@store
    ↓
Validation Rules
    ↓
TransactionRepository
    ↓
Service Layer (optional)
    ↓
TransactionJournal Model
    ↓
Transaction Model
    ↓
Database Persistence
    ↓
Webhooks/Events
    ↓
Response with Flash Messages
```

## Core Technologies & Dependencies

### Backend
- **PHP:** 8.4+
- **Framework:** Laravel 12
- **ORM:** Eloquent
- **Authentication:** Laravel Passport (OAuth2), Sanctum (SPA)
- **Templating:** TwigBridge
- **Validation:** Laravel Form Requests
- **Queue:** Redis/Database driver
- **Cache:** Redis/File

### Required PHP Extensions
- bcmath, curl, fileinfo, iconv, intl, json
- mbstring, openssl, pdo, session, simplexml
- sodium, tokenizer, xml, xmlwriter

### Key Packages
- `laravel/passport` - OAuth2 server
- `laravel/sanctum` - SPA authentication
- `league/fractal` - API transformations
- `league/csv` - CSV import/export
- `spatie/laravel-html` - HTML generation
- `pragmarx/google2fa` - Two-factor authentication
- `rcrowe/twigbridge` - Twig templating
- `guzzlehttp/guzzle` - HTTP client

### Frontend
- **CSS Framework:** Bootstrap (via AdminLTE)
- **Admin Theme:** AdminLTE 4
- **JavaScript:** jQuery, Alpine.js
- **Build Tool:** Webpack/Laravel Mix

### DevOps
- **Containerization:** Docker
- **Web Server:** nginx/Apache
- **Process Manager:** Supervisor (for queues)
- **Cron:** For scheduled tasks

## Security Features

1. **Authentication**
   - Password hashing (bcrypt)
   - Two-factor authentication (Google Authenticator)
   - Session management

2. **Authorization**
   - Role-based access control (owner, demo)
   - Policy-based permissions
   - Route middleware protection

3. **Data Protection**
   - CSRF protection on all forms
   - SQL injection prevention (Eloquent ORM)
   - XSS protection (Twig auto-escaping)
   - File upload validation

4. **API Security**
   - OAuth2 authentication
   - Rate limiting
   - Scoped access tokens

## Extensibility Points

### 1. Service Providers
Custom functionality can be registered via Laravel service providers.

**Location:** `app/Providers/`

### 2. Events & Listeners
Event-driven architecture for decoupled features.

**Location:** `app/Events/`, `app/Listeners/`

### 3. Rules Engine
Automated transaction rules for categorization and tagging.

### 4. Webhooks
Outbound webhooks for integrations with external services.

### 5. Import/Export
Pluggable import/export formats via CSV and APIs.

## Deployment Architecture

### Docker Compose Stack

```
┌─────────────────┐
│   Nginx/Apache  │  (Web Server)
└────────┬────────┘
         │
┌────────▼────────┐
│  Firefly III    │  (PHP-FPM Application)
│   (Laravel)     │
└────────┬────────┘
         │
┌────────▼────────┐
│   MariaDB/      │  (Database)
│   MySQL         │
└─────────────────┘
```

### Additional Services (Optional)
- **Redis:** Cache and queue backend
- **Cron Container:** Scheduled tasks
- **Importer:** Separate service for bank imports

## Design Patterns Used

1. **Repository Pattern** - Data access abstraction
2. **Service Layer Pattern** - Business logic separation
3. **Factory Pattern** - Object creation (Eloquent factories)
4. **Observer Pattern** - Model events
5. **Strategy Pattern** - Import/export handlers
6. **Facade Pattern** - Laravel facades
7. **Dependency Injection** - IoC container

## Data Flow: Transaction Lifecycle

```
Creation → Validation → Storage → Journal Entry → 
Rule Processing → Category Assignment → Budget Check → 
Webhook Trigger → Event Dispatch → Cache Update → 
UI Refresh
```

## Scalability Considerations

1. **Database Indexing:** Optimized queries on frequently accessed columns
2. **Eager Loading:** Prevent N+1 queries
3. **Query Caching:** Redis-backed cache layer
4. **Queue Jobs:** Async processing for heavy operations
5. **API Rate Limiting:** Prevent abuse
6. **Pagination:** Large dataset handling

## Testing Architecture

- **Unit Tests:** Model and service logic
- **Feature Tests:** HTTP endpoint testing
- **Integration Tests:** Database interactions
- **Browser Tests:** UI testing (if applicable)

**Test Location:** `tests/`

## Logging & Monitoring

- **Laravel Log:** `storage/logs/`
- **Channels:** Daily, single, syslog
- **Debug Mode:** Spatie Ignition for detailed errors
- **Query Logging:** Laravel Debugbar (development)

## Future Extensibility: ML Integration

The architecture supports integration of machine learning services via:
1. Microservice architecture (separate containers)
2. Internal API calls (Guzzle HTTP client)
3. Queue-based processing
4. Event-driven triggers

This design will be utilized for the upcoming **Statement Upload** feature with Python-based ML classification.

---

**Document Version:** 1.0  
**Last Updated:** October 2025  
**Maintainer:** Firefly III Development Team
