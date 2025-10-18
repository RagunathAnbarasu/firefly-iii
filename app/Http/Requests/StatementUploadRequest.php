<?php

/**
 * StatementUploadRequest.php
 * Copyright (c) 2025 james@firefly-iii.org
 *
 * This file is part of Firefly III (https://github.com/firefly-iii).
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Affero General Public License as
 * published by the Free Software Foundation, either version 3 of the
 * License, or (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU Affero General Public License for more details.
 *
 * You should have received a copy of the GNU Affero General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

declare(strict_types=1);

namespace FireflyIII\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

/**
 * Class StatementUploadRequest
 */
class StatementUploadRequest extends FormRequest
{
    /**
     * Verify the user is logged in.
     */
    public function authorize(): bool
    {
        return auth()->check();
    }

    /**
     * Rules for this request.
     */
    public function rules(): array
    {
        return [
            'statement'    => 'required|file|mimes:pdf|max:10240', // Max 10MB
            'account_type' => 'required|string|in:checking,savings,credit_card',
        ];
    }

    /**
     * Configure the validator instance.
     */
    public function withValidator($validator): void
    {
        $validator->after(
            function ($validator): void {
                // Additional validation can be added here
            }
        );
    }
}
