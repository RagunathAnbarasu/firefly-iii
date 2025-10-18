<?php

/**
 * ConfirmController.php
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

use Carbon\Carbon;
use FireflyIII\Factory\TransactionGroupFactory;
use FireflyIII\Http\Controllers\Controller;
use FireflyIII\Models\Account;
use FireflyIII\Models\Category;
use FireflyIII\Repositories\Account\AccountRepositoryInterface;
use FireflyIII\Repositories\Category\CategoryRepositoryInterface;
use Illuminate\Contracts\View\View;
use Illuminate\Http\RedirectResponse;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;

/**
 * Class ConfirmController
 *
 * Handles transaction confirmation and import
 */
class ConfirmController extends Controller
{
    private CategoryRepositoryInterface $categoryRepository;
    private AccountRepositoryInterface  $accountRepository;
    private TransactionGroupFactory     $groupFactory;

    /**
     * ConfirmController constructor.
     */
    public function __construct(
        CategoryRepositoryInterface $categoryRepository,
        AccountRepositoryInterface $accountRepository,
        TransactionGroupFactory $groupFactory
    ) {
        parent::__construct();
        $this->categoryRepository = $categoryRepository;
        $this->accountRepository  = $accountRepository;
        $this->groupFactory       = $groupFactory;
        $this->middleware('user-full-auth');
    }

    /**
     * Show confirmation page with parsed transactions
     *
     * @return View|RedirectResponse
     */
    public function confirm(): View|RedirectResponse
    {
        $parsedData = session()->get('statement_parsed_data');

        if (!$parsedData) {
            session()->flash('error', 'No statement data to confirm. Please upload a statement first.');

            return redirect()->route('import.statements.index');
        }

        // Get user's asset accounts for selection
        $assetAccounts = $this->accountRepository->getAccountsByType(['Asset account']);

        return view('import.statements.confirm', [
            'parsedData'    => $parsedData,
            'assetAccounts' => $assetAccounts,
        ]);
    }

    /**
     * Import confirmed transactions
     *
     * @param Request $request
     *
     * @return RedirectResponse
     */
    public function import(Request $request): RedirectResponse
    {
        $parsedData = session()->get('statement_parsed_data');

        if (!$parsedData) {
            session()->flash('error', 'No statement data to import.');

            return redirect()->route('import.statements.index');
        }

        $selectedAccount = (int) $request->input('account_id');
        $selectedTxns    = $request->input('transactions', []);

        if (!$selectedAccount) {
            session()->flash('error', 'Please select an account.');

            return redirect()->route('import.statements.confirm');
        }

        $account = $this->accountRepository->find($selectedAccount);
        if (!$account instanceof Account) {
            session()->flash('error', 'Invalid account selected.');

            return redirect()->route('import.statements.confirm');
        }

        Log::info('Starting transaction import', [
            'account'           => $account->name,
            'transaction_count' => count($selectedTxns),
        ]);

        $importedCount = 0;
        $errorCount    = 0;

        DB::beginTransaction();

        try {
            foreach ($parsedData['transactions'] as $index => $transaction) {
                // Skip if not selected
                if (!in_array((string) $index, $selectedTxns, true)) {
                    continue;
                }

                // Create or get category
                $category = $this->getOrCreateCategory($transaction['category'] ?? null);

                // Prepare transaction data
                $transactionData = $this->prepareTransactionData(
                    $transaction,
                    $account,
                    $category
                );

                // Create transaction
                try {
                    $this->groupFactory->create($transactionData);
                    ++$importedCount;
                } catch (\Exception $e) {
                    Log::error('Failed to create transaction', [
                        'transaction' => $transaction,
                        'error'       => $e->getMessage(),
                    ]);
                    ++$errorCount;
                }
            }

            DB::commit();

            // Clear session data
            session()->forget('statement_parsed_data');

            session()->flash('success', sprintf(
                'Successfully imported %d transaction(s). %d error(s).',
                $importedCount,
                $errorCount
            ));

            return redirect()->route('transactions.index', ['withdrawal']);
        } catch (\Exception $e) {
            DB::rollBack();
            Log::error('Transaction import failed: '.$e->getMessage());

            session()->flash('error', 'Failed to import transactions: '.$e->getMessage());

            return redirect()->route('import.statements.confirm');
        }
    }

    /**
     * Get or create category
     *
     * @param string|null $categoryName
     *
     * @return Category|null
     */
    private function getOrCreateCategory(?string $categoryName): ?Category
    {
        if (!$categoryName) {
            return null;
        }

        $category = $this->categoryRepository->findByName($categoryName);

        if (!$category instanceof Category) {
            // Create new category
            $category = $this->categoryRepository->store([
                'name' => $categoryName,
            ]);

            Log::info('Created new category: '.$categoryName);
        }

        return $category;
    }

    /**
     * Prepare transaction data for creation
     *
     * @param array    $transaction
     * @param Account  $sourceAccount
     * @param Category|null $category
     *
     * @return array
     */
    private function prepareTransactionData(
        array $transaction,
        Account $sourceAccount,
        ?Category $category
    ): array {
        $amount = abs((float) $transaction['amount']);
        $type   = 'debit' === $transaction['transaction_type'] ? 'withdrawal' : 'deposit';

        // Parse date
        $date = Carbon::parse($transaction['date']);

        // Prepare transaction array for factory
        $data = [
            'group_title'         => null,
            'error_if_duplicate'  => true,
            'transactions'        => [
                [
                    'type'                 => $type,
                    'date'                 => $date->toAtomString(),
                    'description'          => $transaction['description'],
                    'amount'               => (string) $amount,
                    'currency_id'          => null,
                    'currency_code'        => null,
                    'source_id'            => 'withdrawal' === $type ? $sourceAccount->id : null,
                    'source_name'          => 'withdrawal' === $type ? null : $transaction['description'],
                    'destination_id'       => 'deposit' === $type ? $sourceAccount->id : null,
                    'destination_name'     => 'deposit' === $type ? null : $transaction['description'],
                    'category_id'          => $category?->id,
                    'category_name'        => $category?->name,
                    'reconciled'           => false,
                    'notes'                => sprintf(
                        'Imported from statement. ML confidence: %.2f%%',
                        ($transaction['confidence'] ?? 0) * 100
                    ),
                ],
            ],
        ];

        return $data;
    }
}
