# Firefly III - User Guide

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Dashboard Overview](#dashboard-overview)
4. [Managing Accounts](#managing-accounts)
5. [Recording Transactions](#recording-transactions)
6. [Budgets and Categories](#budgets-and-categories)
7. [Bills and Recurring Transactions](#bills-and-recurring-transactions)
8. [Reports](#reports)
9. [Rules and Automation](#rules-and-automation)
10. [Importing and Exporting Data](#importing-and-exporting-data)
11. [Advanced Features](#advanced-features)
12. [Troubleshooting](#troubleshooting)

---

## Introduction

Firefly III is a self-hosted personal finance manager that helps you track your expenses, manage budgets, and gain insights into your financial habits. Unlike traditional banking apps, Firefly III gives you complete control over your financial data with privacy and customization.

### Key Features

- **Transaction Management:** Track income, expenses, and transfers
- **Budget Planning:** Set and monitor spending limits
- **Bill Tracking:** Never miss a recurring payment
- **Detailed Reports:** Visualize your financial health
- **Multi-Currency Support:** Handle multiple currencies
- **Rules Engine:** Automate transaction categorization
- **Import/Export:** Import bank statements and export data
- **API Access:** Integrate with other applications
- **Privacy First:** Self-hosted, your data stays with you

---

## Getting Started

### First Time Setup

#### 1. Access Firefly III

Open your web browser and navigate to your Firefly III installation (e.g., `http://localhost` or your domain).

#### 2. Create Your Account

1. Click **Register** on the login page
2. Enter your email address
3. Create a strong password
4. Click **Register**
5. Verify your email (if email is configured)

#### 3. Initial Configuration

After logging in for the first time, you'll be guided through initial setup:

1. **Set Your Preferences:**
   - Default currency
   - Date format
   - Language preference
   - Fiscal year start date

2. **Create Your First Account:**
   - Account name (e.g., "Checking Account")
   - Account type (Asset, Expense, Revenue, Liability)
   - Opening balance
   - Opening date

---

## Dashboard Overview

The dashboard is your financial command center, showing:

### Key Widgets

**1. Net Worth Box**
- Total value of all asset accounts minus liabilities
- Quick snapshot of your financial position

**2. Available to Budget**
- Money available for the current period
- Helps with budget planning

**3. Balance Box**
- Left to spend in current period
- Tracks against budgets

**4. Bill Summary**
- Upcoming bills
- Overdue payments
- Recent bill payments

**5. Account Balances**
- Current balance of each account
- Quick access to account details

**6. Recent Transactions**
- Latest income and expenses
- Quick edit access

---

## Managing Accounts

### Account Types

**1. Asset Accounts**
- Checking accounts
- Savings accounts
- Cash wallets
- Investment accounts

**2. Expense Accounts**
- Where money goes (groceries, rent, utilities)
- Auto-created when recording expenses

**3. Revenue Accounts**
- Where money comes from (salary, freelance income)
- Auto-created when recording income

**4. Liabilities**
- Credit cards
- Loans
- Mortgages

### Creating an Account

1. Navigate to **Accounts** in the menu
2. Select account type (e.g., **Asset accounts**)
3. Click **Create new account**
4. Fill in details:
   - **Name:** Account identifier
   - **IBAN/Account Number:** Optional
   - **Opening balance:** Starting amount
   - **Opening date:** When you started tracking
   - **Currency:** Default is your primary currency
   - **Notes:** Additional information
5. Click **Submit**

### Editing an Account

1. Go to **Accounts** → Select account type
2. Click on the account name
3. Click **Edit** (pencil icon)
4. Update fields as needed
5. Click **Submit**

### Account Reconciliation

Reconciliation ensures your recorded balance matches your bank statement:

1. Go to **Accounts** → Click account name
2. Click **Reconcile**
3. Enter the date range
4. Enter the expected balance from your bank statement
5. Review transactions
6. Check off cleared transactions
7. Click **Submit**

---

## Recording Transactions

### Transaction Types

**1. Withdrawals (Expenses)**
- Money leaving your asset accounts
- Examples: Groceries, rent, utilities

**2. Deposits (Income)**
- Money entering your asset accounts
- Examples: Salary, refunds, gifts

**3. Transfers**
- Moving money between your own accounts
- Examples: Savings transfer, credit card payment

### Creating a Transaction

#### Quick Method:

1. Click **Create withdrawal/deposit/transfer** from dashboard
2. Fill in the form:
   - **Date:** Transaction date
   - **Amount:** Transaction amount
   - **Source account:** Where money comes from
   - **Destination account:** Where money goes
   - **Description:** What the transaction is for
   - **Category:** (Optional) Transaction category
   - **Budget:** (Optional) Budget allocation
   - **Tags:** (Optional) Additional labels
3. Click **Submit**

#### Split Transactions:

For transactions involving multiple categories/budgets:

1. Create a new transaction
2. Click **Add split**
3. Fill in each split with amount and category
4. Ensure splits total equals transaction amount
5. Click **Submit**

### Editing Transactions

1. Navigate to **Transactions**
2. Find the transaction
3. Click the **Edit** icon (pencil)
4. Make changes
5. Click **Submit**

### Deleting Transactions

1. Find the transaction
2. Click the **Delete** icon (trash can)
3. Confirm deletion

### Bulk Operations

To edit multiple transactions at once:

1. Go to **Transactions**
2. Select checkboxes next to transactions
3. Click **Mass edit** or **Bulk edit**
4. Choose fields to update
5. Enter new values
6. Click **Submit**

---

## Budgets and Categories

### Categories

Categories help organize transactions by type.

#### Creating a Category:

1. Go to **Categories** in menu
2. Click **Create new category**
3. Enter category name (e.g., "Groceries", "Utilities")
4. Click **Submit**

#### Common Categories:

- **Groceries:** Food shopping
- **Dining Out:** Restaurants, cafes
- **Transportation:** Gas, public transit
- **Utilities:** Water, electricity, internet
- **Entertainment:** Movies, hobbies
- **Healthcare:** Medical expenses
- **Housing:** Rent, maintenance

### Budgets

Budgets set spending limits for specific periods.

#### Creating a Budget:

1. Go to **Budgets** in menu
2. Click **Create new budget**
3. Enter:
   - **Name:** Budget identifier (e.g., "Monthly Groceries")
   - **Auto-budget:** Optional automatic budgeting
4. Click **Submit**

#### Setting Budget Limits:

1. Go to **Budgets**
2. Select the budget
3. Click **Set limit** or **Create limit**
4. Enter:
   - **Amount:** Spending limit
   - **Start date:** Period start
   - **End date:** Period end
5. Click **Submit**

#### Monitoring Budgets:

The budget page shows:
- **Budgeted amount:** Your limit
- **Spent amount:** What you've spent
- **Remaining:** Amount left
- **Progress bar:** Visual indicator

---

## Bills and Recurring Transactions

### Bills

Track recurring expenses like rent, subscriptions, and utilities.

#### Creating a Bill:

1. Go to **Bills** in menu
2. Click **Create new bill**
3. Fill in:
   - **Name:** Bill identifier
   - **Amount (min/max):** Expected range
   - **Date:** When bill is due
   - **Repeat frequency:** Monthly, quarterly, yearly
   - **Skip:** Skip periods (e.g., every 2 months)
4. Click **Submit**

#### Matching Transactions to Bills:

Firefly III can automatically match transactions to bills:

1. Edit the bill
2. Set **Match** patterns (keywords in descriptions)
3. Transactions with matching descriptions will be linked

### Recurring Transactions

Automate transaction creation for regular income/expenses:

1. Go to **Recurring transactions**
2. Click **Create new recurring transaction**
3. Fill in transaction details
4. Set recurrence pattern (daily, weekly, monthly)
5. Set start and end dates
6. Click **Submit**

---

## Reports

### Generating Reports

1. Go to **Reports** in menu
2. Choose report type:
   - **Default:** Income vs expenses overview
   - **Audit:** Detailed transaction audit
   - **Budget:** Budget performance
   - **Category:** Spending by category
   - **Tag:** Tagged transaction analysis

3. Select parameters:
   - **Accounts:** Which accounts to include
   - **Date range:** Report period
   - **Additional filters:** Budgets, categories, tags

4. Click **Generate report**

### Understanding Report Sections

**Income and Expenses:**
- Total income
- Total expenses
- Net difference

**Charts:**
- Spending by category
- Daily/weekly/monthly trends
- Budget utilization

**Top Expenses:**
- Largest transactions
- Most frequent expenses

**Account Summaries:**
- Balance changes
- Transaction counts

---

## Rules and Automation

### Transaction Rules

Automate categorization and tagging based on patterns.

#### Creating a Rule:

1. Go to **Rules** in menu
2. Click **Create new rule**
3. Enter:
   - **Title:** Rule name
   - **Description:** What the rule does
   - **Rule group:** Organization (optional)

4. **Add Triggers:** Conditions that must be met
   - Description contains: "Starbucks"
   - Amount is: Greater than 50
   - Source account is: "Checking"

5. **Add Actions:** What to do when triggered
   - Set category to: "Dining Out"
   - Set budget to: "Food Budget"
   - Add tag: "Coffee"

6. **Enable rule**
7. Click **Submit**

#### Running Rules:

**Automatically:** Rules run on new transactions

**Manually:**
1. Go to **Rules**
2. Select rule
3. Click **Select transactions**
4. Choose date range
5. Click **Execute**

---

## Importing and Exporting Data

### Exporting Data

1. Go to **Export data** (or **Options** → **Export**)
2. Click **Export all transactions**
3. Download CSV file
4. Use for backup or analysis in Excel/Google Sheets

### Importing Data

**Note:** Import features may require additional setup or plugins depending on your installation.

**General Import Process:**
1. Prepare CSV file with columns:
   - Date
   - Description
   - Amount
   - Source account
   - Destination account
   - Category (optional)

2. Use Firefly III Data Importer (separate tool)
3. Follow importer wizard
4. Map CSV columns to Firefly fields
5. Review and confirm import

---

## Advanced Features

### Tags

Tags provide flexible organization beyond categories:

1. Create tags in **Tags** menu
2. Add tags to transactions
3. Filter and report by tags
4. Use tags for projects, trip expenses, etc.

### Multi-Currency

1. Go to **Options** → **Currencies**
2. Enable additional currencies
3. Set exchange rates (manual or automatic)
4. Create accounts in different currencies

### Piggy Banks

Save for goals:

1. Go to **Piggy banks**
2. Click **Create new piggy bank**
3. Set name, target amount, and target date
4. Add money from transactions
5. Track progress towards goal

### Two-Factor Authentication

Secure your account:

1. Go to **Profile** → **Two-factor authentication**
2. Enable 2FA
3. Scan QR code with authenticator app
4. Save backup codes
5. Verify setup

---

## Troubleshooting

### Common Issues

**Problem:** Can't log in
- **Solution:** Check username/password, clear browser cache, reset password

**Problem:** Transactions not showing
- **Solution:** Check date filters, verify account selection, refresh page

**Problem:** Wrong balance
- **Solution:** Run account reconciliation, check for duplicate transactions

**Problem:** Import not working
- **Solution:** Verify CSV format, check column mappings, ensure date format matches

### Getting Help

1. **Documentation:** https://docs.firefly-iii.org/
2. **Community Forum:** https://gitter.im/firefly-iii/firefly-iii
3. **GitHub Issues:** https://github.com/firefly-iii/firefly-iii/issues
4. **FAQ:** Check official docs for common questions

---

## Tips and Best Practices

### Daily Habits

1. **Record transactions regularly** - Don't let them pile up
2. **Reconcile weekly** - Match your bank statements
3. **Review budgets** - Stay aware of spending
4. **Use rules** - Automate repetitive tasks

### Monthly Routine

1. Generate monthly reports
2. Review budget performance
3. Update budget limits for next month
4. Check bill payments
5. Reconcile all accounts

### Backup Your Data

1. Export transactions monthly
2. Store exports in safe location
3. Document your setup and customizations
4. Keep note of important dates (fiscal year, etc.)

---

## Keyboard Shortcuts

- `Ctrl/Cmd + S` - Save form
- `Ctrl/Cmd + Enter` - Submit form
- `Esc` - Close modal
- `Tab` - Navigate form fields

---

## Glossary

- **Asset Account:** Account you own (bank, cash, investment)
- **Liability:** Debt account (credit card, loan)
- **Journal:** Internal record of a transaction
- **Split Transaction:** Transaction divided into multiple parts
- **Reconciliation:** Matching records with bank statements
- **Net Worth:** Total assets minus total liabilities
- **Fiscal Year:** 12-month accounting period

---

**Document Version:** 1.0  
**Last Updated:** October 2025  
**For Version:** Firefly III v6.x  

Enjoy managing your finances with Firefly III! 🔥
