<?php

/**
 * UploadController.php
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
use FireflyIII\Http\Requests\StatementUploadRequest;
use FireflyIII\Repositories\Category\CategoryRepositoryInterface;
use GuzzleHttp\Client;
use GuzzleHttp\Exception\GuzzleException;
use Illuminate\Http\JsonResponse;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Storage;

/**
 * Class UploadController
 *
 * Handles PDF statement uploads and processing via ML service
 */
class UploadController extends Controller
{
    private CategoryRepositoryInterface $categoryRepository;

    /**
     * UploadController constructor.
     */
    public function __construct(CategoryRepositoryInterface $categoryRepository)
    {
        parent::__construct();
        $this->categoryRepository = $categoryRepository;
        $this->middleware('user-full-auth');
    }

    /**
     * Upload and process PDF statement
     *
     * @param StatementUploadRequest $request
     *
     * @return JsonResponse
     */
    public function upload(StatementUploadRequest $request): JsonResponse
    {
        Log::info('Statement upload initiated');

        try {
            // Get uploaded file
            $file        = $request->file('statement');
            $accountType = $request->input('account_type', 'checking');

            // Save file temporarily
            $tempPath = $file->storeAs('temp/statements', $file->getClientOriginalName());
            $fullPath = Storage::path($tempPath);

            // Sync categories with ML service before processing
            $this->syncCategories();

            // Send to ML service for processing
            $parsedData = $this->processWithMLService($fullPath, $accountType);

            // Clean up temporary file
            Storage::delete($tempPath);

            // Store parsed data in session for confirmation
            session()->put('statement_parsed_data', $parsedData);

            return response()->json([
                'success'  => true,
                'message'  => 'Statement parsed successfully',
                'data'     => $parsedData,
                'redirect' => route('import.statements.confirm'),
            ]);
        } catch (GuzzleException $e) {
            Log::error('ML service error: '.$e->getMessage());

            return response()->json([
                'success' => false,
                'message' => 'Failed to communicate with ML service: '.$e->getMessage(),
            ], 500);
        } catch (\Exception $e) {
            Log::error('Statement upload error: '.$e->getMessage());

            return response()->json([
                'success' => false,
                'message' => 'Failed to process statement: '.$e->getMessage(),
            ], 500);
        }
    }

    /**
     * Process PDF with ML service
     *
     * @param string $filePath
     * @param string $accountType
     *
     * @return array
     *
     * @throws GuzzleException
     */
    private function processWithMLService(string $filePath, string $accountType): array
    {
        $mlServiceUrl = config('firefly.ml_service_url', 'http://ml_service:5000');

        $client   = new Client(['timeout' => 60]);
        $response = $client->post($mlServiceUrl.'/parse-statement', [
            'multipart' => [
                [
                    'name'     => 'file',
                    'contents' => fopen($filePath, 'r'),
                    'filename' => basename($filePath),
                ],
                [
                    'name'     => 'account_type',
                    'contents' => $accountType,
                ],
            ],
        ]);

        $data = json_decode($response->getBody()->getContents(), true);

        Log::info('ML service processed statement', [
            'transaction_count' => $data['transaction_count'] ?? 0,
            'new_categories'    => $data['new_categories'] ?? [],
        ]);

        return $data;
    }

    /**
     * Sync existing categories with ML service
     *
     * @return void
     */
    private function syncCategories(): void
    {
        try {
            // Get all user categories
            $categories        = $this->categoryRepository->getCategories();
            $categoryNames     = $categories->pluck('name')->toArray();

            $mlServiceUrl = config('firefly.ml_service_url', 'http://ml_service:5000');

            $client = new Client(['timeout' => 10]);
            $client->post($mlServiceUrl.'/sync-categories', [
                'json' => [
                    'categories' => $categoryNames,
                ],
            ]);

            Log::info('Synced categories with ML service', ['count' => count($categoryNames)]);
        } catch (\Exception $e) {
            Log::warning('Failed to sync categories: '.$e->getMessage());
            // Continue anyway - ML service can use its defaults
        }
    }
}
