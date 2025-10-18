<?php

/**
 * IndexController.php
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

namespace FireflyIII\Http\Controllers\Import\Statement;

use FireflyIII\Http\Controllers\Controller;
use FireflyIII\Http\Middleware\IsDemoUser;
use Illuminate\Contracts\View\View;
use Illuminate\Http\RedirectResponse;
use Illuminate\Support\Facades\Log;

/**
 * Class IndexController
 *
 * Handles display of statement import index page
 */
class IndexController extends Controller
{
    /**
     * IndexController constructor.
     */
    public function __construct()
    {
        parent::__construct();

        // Set up middleware and view sharing
        $this->middleware(
            function ($request, $next) {
                app('view')->share('mainTitleIcon', 'fa-file-upload');
                app('view')->share('title', (string) trans('firefly.import_statements_title'));
                $this->middleware(IsDemoUser::class)->except(['index']);

                return $next($request);
            }
        );
    }

    /**
     * Show the statement import index page
     *
     * @return View|RedirectResponse
     */
    public function index(): View|RedirectResponse
    {
        // Check if ML service is available
        $mlServiceAvailable = $this->checkMLServiceAvailability();

        if (!$mlServiceAvailable) {
            session()->flash('warning', (string) trans('firefly.ml_service_unavailable'));
        }

        return view('import.statements.index', [
            'mlServiceAvailable' => $mlServiceAvailable,
        ]);
    }

    /**
     * Check if ML service is available
     *
     * @return bool
     */
    private function checkMLServiceAvailability(): bool
    {
        try {
            $mlServiceUrl = config('firefly.ml_service_url', 'http://ml_service:5000');
            $client       = new \GuzzleHttp\Client(['timeout' => 2]);
            $response     = $client->get($mlServiceUrl.'/health');

            return 200 === $response->getStatusCode();
        } catch (\Exception $e) {
            Log::warning('ML service not available: '.$e->getMessage());

            return false;
        }
    }
}
