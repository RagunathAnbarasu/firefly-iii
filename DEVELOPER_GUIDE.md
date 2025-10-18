# Firefly III - Developer Guide

## Table of Contents

1. [Getting Started](#getting-started)
2. [Development Environment Setup](#development-environment-setup)
3. [Project Structure](#project-structure)
4. [Development Workflow](#development-workflow)
5. [Coding Standards](#coding-standards)
6. [Database Migrations](#database-migrations)
7. [Testing](#testing)
8. [API Development](#api-development)
9. [Contributing](#contributing)
10. [Debugging](#debugging)

---

## Getting Started

### Prerequisites

**Required:**
- PHP 8.4 or higher
- Composer 2.x
- MariaDB 10.6+ or MySQL 8.0+
- Node.js 18+ and npm (for frontend assets)
- Git

**Optional:**
- Docker & Docker Compose (recommended)
- Redis (for caching and queues)

### Quick Start with Docker

The easiest way to get started is using Docker Compose:

```bash
# Clone the repository
git clone https://github.com/firefly-iii/firefly-iii.git
cd firefly-iii

# Copy environment file
cp .env.example .env

# Edit .env with your settings (database, etc.)
nano .env

# Start with Docker Compose (see docker-compose.yml section)
docker-compose up -d

# Run migrations
docker-compose exec app php artisan migrate --seed

# Generate application key
docker-compose exec app php artisan key:generate

# Create passport keys
docker-compose exec app php artisan firefly-iii:laravel-passport-keys
```

Access the application at http://localhost

---

## Development Environment Setup

### Local Installation (Without Docker)

#### 1. Clone the Repository

```bash
git clone https://github.com/firefly-iii/firefly-iii.git
cd firefly-iii
```

#### 2. Install PHP Dependencies

```bash
composer install
```

#### 3. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` file:

```env
APP_ENV=local
APP_DEBUG=true
APP_URL=http://localhost:8000

DB_CONNECTION=mysql
DB_HOST=127.0.0.1
DB_PORT=3306
DB_DATABASE=firefly
DB_USERNAME=root
DB_PASSWORD=your_password

CACHE_DRIVER=file
SESSION_DRIVER=file
QUEUE_CONNECTION=sync
```

#### 4. Generate Application Key

```bash
php artisan key:generate
```

#### 5. Run Migrations

```bash
php artisan migrate:refresh --seed
```

#### 6. Install Frontend Dependencies

```bash
npm install
npm run dev
```

#### 7. Start Development Server

```bash
php artisan serve
```

Visit http://localhost:8000

#### 8. Create First User

```bash
php artisan firefly-iii:create-user
```

Or register via the web interface at `/register`

---

## Project Structure

### Root Directory

```
firefly-iii/
├── app/                    # Application code
├── bootstrap/              # Framework bootstrap
├── config/                 # Configuration files
├── database/               # Migrations, seeders, factories
├── public/                 # Web server document root
├── resources/              # Views, assets, translations
├── routes/                 # Route definitions
├── storage/                # Logs, cache, uploads
├── tests/                  # Test suite
├── .env.example            # Example environment file
├── artisan                 # CLI tool
├── composer.json           # PHP dependencies
├── package.json            # Node dependencies
├── phpunit.xml             # PHPUnit configuration
└── README.md               # Project readme
```

### Application Directory (`app/`)

```
app/
├── Api/                    # API transformers
├── Console/                # Artisan commands
├── Entities/               # Domain entities
├── Events/                 # Event classes
├── Exceptions/             # Custom exceptions
├── Factory/                # Factory classes
├── Handlers/               # Event handlers
├── Helpers/                # Helper functions
├── Http/
│   ├── Controllers/        # HTTP controllers
│   ├── Middleware/         # HTTP middleware
│   └── Requests/           # Form request validation
├── Jobs/                   # Queue jobs
├── Listeners/              # Event listeners
├── Mail/                   # Mail classes
├── Models/                 # Eloquent models
├── Notifications/          # Notification classes
├── Policies/               # Authorization policies
├── Providers/              # Service providers
├── Repositories/           # Repository pattern
├── Rules/                  # Validation rules
├── Services/               # Business logic services
├── Support/                # Support classes
├── TransactionRules/       # Rule engine
├── Transformers/           # API transformers
├── Validation/             # Custom validators
└── User.php                # User model
```

### Resources Directory (`resources/`)

```
resources/
├── assets/                 # Frontend source files (JS, SCSS)
├── lang/                   # Translation files
└── views/                  # Twig templates
    ├── accounts/
    ├── budgets/
    ├── transactions/
    ├── layout/             # Layout templates
    └── ...
```

### Routes Directory (`routes/`)

```
routes/
├── web.php                 # Web routes
├── api.php                 # API routes
└── console.php             # Console routes
```

---

## Development Workflow

### 1. Feature Development

**Create a Feature Branch:**

```bash
git checkout -b feature/your-feature-name
```

**Typical Workflow:**

1. Create/modify models in `app/Models/`
2. Create migrations in `database/migrations/`
3. Create controller in `app/Http/Controllers/`
4. Add routes in `routes/web.php`
5. Create views in `resources/views/`
6. Write tests in `tests/`
7. Update documentation

### 2. Database Changes

**Create a Migration:**

```bash
php artisan make:migration create_statement_uploads_table
```

**Migration File Example:**

```php
public function up()
{
    Schema::create('statement_uploads', function (Blueprint $table) {
        $table->id();
        $table->foreignId('user_id')->constrained()->onDelete('cascade');
        $table->string('filename');
        $table->string('status');
        $table->json('parsed_data')->nullable();
        $table->timestamps();
    });
}
```

**Run Migration:**

```bash
php artisan migrate
```

**Rollback:**

```bash
php artisan migrate:rollback
```

### 3. Creating a Model

```bash
php artisan make:model StatementUpload
```

**Model Example:**

```php
namespace FireflyIII\Models;

use Illuminate\Database\Eloquent\Model;

class StatementUpload extends Model
{
    protected $fillable = ['user_id', 'filename', 'status', 'parsed_data'];
    
    protected $casts = [
        'parsed_data' => 'array',
    ];
    
    public function user()
    {
        return $this->belongsTo(User::class);
    }
}
```

### 4. Creating a Controller

```bash
php artisan make:controller Import/StatementImportController
```

**Controller Structure:**

```php
namespace FireflyIII\Http\Controllers\Import;

use FireflyIII\Http\Controllers\Controller;
use Illuminate\Http\Request;

class StatementImportController extends Controller
{
    public function __construct()
    {
        parent::__construct();
        $this->middleware('user-full-auth');
    }
    
    public function index()
    {
        return view('import.statements.index');
    }
    
    public function upload(Request $request)
    {
        // Handle file upload
    }
}
```

### 5. Creating Views (Twig)

**File:** `resources/views/import/statements/index.twig`

```twig
{% extends './layout/default' %}

{% block breadcrumbs %}
    {{ Breadcrumbs.render(Route.getCurrentRoute.getName) }}
{% endblock %}

{% block content %}
    <div class="row">
        <div class="col-lg-12">
            <div class="box box-primary">
                <div class="box-header with-border">
                    <h3 class="box-title">{{ 'statement_upload_title'|_ }}</h3>
                </div>
                <div class="box-body">
                    <!-- Your content here -->
                </div>
            </div>
        </div>
    </div>
{% endblock %}
```

### 6. Adding Routes

**File:** `routes/web.php`

```php
Route::group(
    ['middleware' => 'user-full-auth', 'namespace' => 'FireflyIII\Http\Controllers', 'prefix' => 'import', 'as' => 'import.'],
    static function (): void {
        Route::get('statements', ['uses' => 'Import\StatementImportController@index', 'as' => 'statements.index']);
        Route::post('statements/upload', ['uses' => 'Import\StatementImportController@upload', 'as' => 'statements.upload']);
    }
);
```

---

## Coding Standards

### PHP Standards

Firefly III follows **PSR-12** coding standards.

**Tools:**
- PHP_CodeSniffer: `composer run-script phpcs`
- PHP CS Fixer: `.ci/php-cs-fixer/`
- PHPStan: `composer run-script phpstan`

**Key Rules:**
- Strict types: `declare(strict_types=1);`
- Type hints on all parameters and return types
- No mixed types where possible
- Use final classes where appropriate
- Use readonly properties (PHP 8.1+)

**Example:**

```php
<?php

declare(strict_types=1);

namespace FireflyIII\Services;

final class StatementParser
{
    public function __construct(
        private readonly string $filePath
    ) {}
    
    public function parse(): array
    {
        // Implementation
        return [];
    }
}
```

### Frontend Standards

- Use ES6+ JavaScript
- Follow consistent indentation (2 spaces)
- Use Alpine.js for reactive components
- Keep JavaScript minimal and progressive

---

## Database Migrations

### Best Practices

1. **Always test rollback:** Ensure `down()` method works
2. **Use foreign keys:** Maintain referential integrity
3. **Add indexes:** For frequently queried columns
4. **Use transactions:** For complex migrations

### Example Migration

```php
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('statement_imports', function (Blueprint $table) {
            $table->id();
            $table->foreignId('user_id')->constrained()->onDelete('cascade');
            $table->string('filename', 255);
            $table->enum('status', ['pending', 'processing', 'completed', 'failed']);
            $table->text('error_message')->nullable();
            $table->json('metadata')->nullable();
            $table->timestamps();
            
            $table->index(['user_id', 'status']);
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('statement_imports');
    }
};
```

---

## Testing

### Running Tests

```bash
# All tests
php artisan test

# Specific test suite
php artisan test --testsuite=Unit

# Specific test file
php artisan test tests/Unit/Services/StatementParserTest.php

# With coverage
php artisan test --coverage
```

### Writing Tests

**Unit Test Example:**

```php
<?php

namespace Tests\Unit\Services;

use FireflyIII\Services\StatementParser;
use Tests\TestCase;

class StatementParserTest extends TestCase
{
    public function testCanParseStatement(): void
    {
        $parser = new StatementParser('/path/to/statement.pdf');
        $result = $parser->parse();
        
        $this->assertIsArray($result);
        $this->assertArrayHasKey('transactions', $result);
    }
}
```

**Feature Test Example:**

```php
<?php

namespace Tests\Feature\Controllers;

use FireflyIII\Models\User;
use Illuminate\Http\UploadedFile;
use Tests\TestCase;

class StatementImportControllerTest extends TestCase
{
    public function testCanUploadStatement(): void
    {
        $user = User::factory()->create();
        $file = UploadedFile::fake()->create('statement.pdf', 1024);
        
        $response = $this->actingAs($user)
            ->post(route('import.statements.upload'), [
                'statement' => $file,
            ]);
        
        $response->assertStatus(200);
    }
}
```

---

## API Development

### Creating API Endpoints

API routes are defined in `routes/api.php`

**Example:**

```php
Route::group(['middleware' => ['auth:api', 'bindings'], 'prefix' => 'v1'], function () {
    Route::get('statements', [StatementApiController::class, 'index']);
    Route::post('statements', [StatementApiController::class, 'store']);
});
```

### Using Transformers

```php
namespace FireflyIII\Transformers;

use FireflyIII\Models\StatementUpload;
use League\Fractal\TransformerAbstract;

class StatementTransformer extends TransformerAbstract
{
    public function transform(StatementUpload $statement): array
    {
        return [
            'id' => $statement->id,
            'filename' => $statement->filename,
            'status' => $statement->status,
            'created_at' => $statement->created_at->toAtomString(),
        ];
    }
}
```

---

## Contributing

### Contribution Workflow

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/AmazingFeature`)
3. **Make your changes**
4. **Write/update tests**
5. **Run code quality checks:**
   ```bash
   composer run-script phpcs
   composer run-script phpstan
   php artisan test
   ```
6. **Commit your changes** (`git commit -m 'Add some AmazingFeature'`)
7. **Push to branch** (`git push origin feature/AmazingFeature`)
8. **Open a Pull Request**

### Pull Request Guidelines

- Keep PRs focused on a single feature/fix
- Include tests for new functionality
- Update documentation
- Follow coding standards
- Write clear commit messages

---

## Debugging

### Enabling Debug Mode

```env
APP_DEBUG=true
LOG_LEVEL=debug
```

### Laravel Debugbar

```bash
composer require barryvdh/laravel-debugbar --dev
```

### Logging

```php
use Illuminate\Support\Facades\Log;

Log::debug('Debug message', ['context' => $data]);
Log::info('Info message');
Log::error('Error message', ['exception' => $e]);
```

### Artisan Commands

```bash
# Clear all caches
php artisan optimize:clear

# View routes
php artisan route:list

# View config
php artisan config:show

# Tinker (REPL)
php artisan tinker
```

### Database Query Logging

```php
DB::enableQueryLog();
// Your queries here
dd(DB::getQueryLog());
```

---

## Useful Commands

### Artisan

```bash
# Clear caches
php artisan cache:clear
php artisan config:clear
php artisan route:clear
php artisan view:clear

# Run queue worker
php artisan queue:work

# Run scheduled tasks
php artisan schedule:run

# Generate IDE helper files
php artisan ide-helper:generate
php artisan ide-helper:models
```

### Composer

```bash
# Update dependencies
composer update

# Check for security vulnerabilities
composer audit

# Dump autoload
composer dump-autoload
```

### npm

```bash
# Install dependencies
npm install

# Development build
npm run dev

# Production build
npm run production

# Watch for changes
npm run watch
```

---

## Additional Resources

- **Official Documentation:** https://docs.firefly-iii.org/
- **API Documentation:** https://api-docs.firefly-iii.org/
- **GitHub Repository:** https://github.com/firefly-iii/firefly-iii
- **Community Support:** https://gitter.im/firefly-iii/firefly-iii
- **Issue Tracker:** https://github.com/firefly-iii/firefly-iii/issues

---

**Document Version:** 1.0  
**Last Updated:** October 2025  
**Maintainer:** Firefly III Development Team
