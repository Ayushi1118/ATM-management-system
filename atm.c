#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <stdbool.h>
#include <time.h> // withdraw and transaction history
#include <math.h> // For mathematical functions like pow

#define MAX_ACCOUNTS 100 // Increased maximum accounts for admin panel
#define ADMIN_USERNAME "raj"
#define ADMIN_PASSWORD "raj123"

// Structure to represent a transaction
struct Transaction
{
    char type[10]; // "DEPOSIT" or "WITHDRAW" or "TRANSFER_IN" or "TRANSFER_OUT"
    double amount;
    time_t timestamp;
    struct Transaction *next;
};

// Structure to represent an ATM account
struct Account
{
    int accountNumber;
    char name[50];
    int pin;
    double balance;
    struct Transaction *history; // Linked list for transaction history
};

// --- Function Declarations ---

// User Account Functions
void createAccount(struct Account accounts[], int *numAccounts);
int findAccount(struct Account accounts[], int numAccounts, int accountNumber);
int login(struct Account accounts[], int numAccounts);
void deposit(struct Account accounts[], int numAccounts, int loggedInAccountIndex);
void withdraw(struct Account accounts[], int numAccounts, int loggedInAccountIndex);
void transfer(struct Account accounts[], int numAccounts, int loggedInAccountIndex);
void checkBalance(struct Account accounts[], int numAccounts, int loggedInAccountIndex);
void displayAccountDetails(struct Account accounts[], int numAccounts, int loggedInAccountIndex);
void displayTransactionHistory(struct Account accounts[], int numAccounts, int loggedInAccountIndex);
void addTransaction(struct Account *account, const char *type, double amount);
void freeTransactionHistory(struct Account *account); // Frees memory for a single account's history

// Admin Panel Functions
bool adminLogin();
void adminPanel(struct Account accounts[], int *numAccounts);
void viewAllAccounts(struct Account accounts[], int numAccounts);
void deleteAccount(struct Account accounts[], int *numAccounts);
void modifyAccount(struct Account accounts[], int numAccounts);
void searchAccount(struct Account accounts[], int numAccounts); // Admin search function

// --- Main Program ---
int main()
{
    struct Account accounts[MAX_ACCOUNTS];
    int numAccounts = 0;
    int mainChoice;
    int loggedInAccountIndex = -1;

    printf("Welcome to the ATM BANKING SYSTEM!\n");

    do
    {
        printf("\n--- Main Menu ---\n");
        printf("1. User Login\n");
        printf("2. Create New User Account\n");
        printf("3. Admin Login\n"); // Added Admin Login option
        printf("4. Exit\n");
        printf("Enter your choice: ");
        if (scanf("%d", &mainChoice) != 1)
        {
            printf("Invalid input. Please enter a number.\n");
            while (getchar() != '\n'); // Clear invalid input from buffer
            mainChoice = -1; // Reset choice to loop again
            continue;
        }

        switch (mainChoice)
        {
        case 1: // User Login
            loggedInAccountIndex = login(accounts, numAccounts);
            if (loggedInAccountIndex != -1)
            {
                int loggedInChoice;
                do
                {
                    printf("\n--- Account Menu ---\n");
                    printf("1. Withdraw\n");
                    printf("2. Transfer\n");
                    printf("3. Deposit\n");
                    printf("4. Check Balance\n");
                    printf("5. Display Account Details\n");
                    printf("6. Display Transaction History\n");
                    printf("7. Logout\n");
                    printf("Enter your choice: ");
                    if (scanf("%d", &loggedInChoice) != 1)
                    {
                        printf("Invalid input. Please enter a number.\n");
                        while (getchar() != '\n'); // Clear invalid input
                        loggedInChoice = -1;
                        continue;
                    }

                    switch (loggedInChoice)
                    {
                    case 1:
                        withdraw(accounts, numAccounts, loggedInAccountIndex);
                        break;
                    case 2:
                        transfer(accounts, numAccounts, loggedInAccountIndex);
                        break;
                    case 3:
                        deposit(accounts, numAccounts, loggedInAccountIndex);
                        break;
                    case 4:
                        checkBalance(accounts, numAccounts, loggedInAccountIndex);
                        break;
                    case 5:
                        displayAccountDetails(accounts, numAccounts, loggedInAccountIndex);
                        break;
                    case 6:
                        displayTransactionHistory(accounts, numAccounts, loggedInAccountIndex);
                        break;
                    case 7:
                        printf("Logged out successfully.\n");
                        loggedInAccountIndex = -1; // Reset logged-in state
                        break;
                    default:
                        printf("Invalid choice. Please try again.\n");
                    }
                } while (loggedInChoice != 7);
            }
            break;
        case 2: // Create New User Account
            createAccount(accounts, &numAccounts);
            break;
        case 3: // Admin Login
            if (adminLogin())
            {
                adminPanel(accounts, &numAccounts);
            }
            break;
        case 4: // Exit
            printf("Thank you for using the ATM Banking System!\n");
            break;
        default:
            printf("Invalid choice. Please try again.\n");
        }
    } while (mainChoice != 4);

    // Free allocated memory for all transaction histories before exiting
    for (int i = 0; i < numAccounts; i++)
    {
        freeTransactionHistory(&accounts[i]);
    }

    return 0;
}

// --- User Account Function Definitions ---

// Function to handle user login
int login(struct Account accounts[], int numAccounts)
{
    int accountNumber;
    int pin;
    printf("Enter Account Number to login: ");
    if (scanf("%d", &accountNumber) != 1)
    {
        printf("Invalid input for account number.\n");
        while (getchar() != '\n'); // Clear invalid input
        return -1;
    }

    int index = findAccount(accounts, numAccounts, accountNumber);
    if (index != -1)
    {
        printf("Enter PIN: ");
        if (scanf("%d", &pin) != 1)
        {
            printf("Invalid input for PIN.\n");
            while (getchar() != '\n'); // Clear invalid input
            return -1;
        }
        if (accounts[index].pin == pin)
        {
            printf("Login successful for account %d.\n", accountNumber);
            return index;
        }
        else
        {
            printf("Incorrect PIN.\n");
            return -1;
        }
    }
    else
    {
        printf("Account not found.\n");
        return -1;
    }
}

// Function to create a new user account
void createAccount(struct Account accounts[], int *numAccounts)
{
    if (*numAccounts < MAX_ACCOUNTS)
    {
        struct Account newAccount;
        
        printf("Enter Account Number: ");
        if (scanf("%d", &newAccount.accountNumber) != 1)
        {
            printf("Invalid input for account number. Please enter a number.\n");
            while (getchar() != '\n');
            return;
        }

        // Check if account number already exists
        for (int i = 0; i < *numAccounts; i++)
        {
            if (accounts[i].accountNumber == newAccount.accountNumber)
            {
                printf("Account number already exists. Please choose a different one.\n");
                return;
            }
        }

        printf("Enter Account Holder Name: ");
        getchar(); // Consume the newline character left by previous scanf
        fgets(newAccount.name, sizeof(newAccount.name), stdin);
        newAccount.name[strcspn(newAccount.name, "\n")] = '\0'; // Remove trailing newline

        printf("Enter PIN (4 digits): ");
        if (scanf("%d", &newAccount.pin) != 1 || newAccount.pin < 1000 || newAccount.pin > 9999)
        {
            printf("Invalid PIN. PIN must be a 4-digit number.\n");
            while (getchar() != '\n'); // Clear invalid input
            return;
        }

        printf("Enter Initial Balance: ");
        if (scanf("%lf", &newAccount.balance) != 1 || newAccount.balance < 0)
        {
            printf("Invalid balance. Balance cannot be negative.\n");
            while (getchar() != '\n'); // Clear invalid input
            return;
        }

        newAccount.history = NULL; // Initialize transaction history as empty
        accounts[(*numAccounts)++] = newAccount; // Add new account and increment count
        printf("Account created successfully with account number %d!\n", newAccount.accountNumber);
    }
    else
    {
        printf("Maximum number of accounts (%d) reached. Cannot create more accounts.\n", MAX_ACCOUNTS);
    }
}

// Function to find an account by its number and return its index
int findAccount(struct Account accounts[], int numAccounts, int accountNumber)
{
    for (int i = 0; i < numAccounts; i++)
    {
        if (accounts[i].accountNumber == accountNumber)
        {
            return i;
        }
    }
    return -1; // Account not found
}

// Function to add a transaction to an account's history (linked list)
void addTransaction(struct Account *account, const char *type, double amount)
{
    struct Transaction *newTransaction = (struct Transaction *)malloc(sizeof(struct Transaction));
    if (newTransaction == NULL)
    {
        perror("Memory allocation failed for transaction"); 
        return;
    }
    strcpy(newTransaction->type, type);
    newTransaction->amount = amount;
    newTransaction->timestamp = time(NULL); // Get current timestamp
    newTransaction->next = account->history; // Add to the beginning of the list
    account->history = newTransaction;
}

// Function to deposit money into an account
void deposit(struct Account accounts[], int numAccounts, int loggedInAccountIndex)
{
    if (loggedInAccountIndex == -1) // Should not happen if called after successful login
    {
        printf("Error: No account is logged in.\n");
        return;
    }
    double amount;
    printf("Enter amount to deposit: ");
    if (scanf("%lf", &amount) != 1 || amount <= 0)
    {
        printf("Invalid deposit amount. Amount must be positive.\n");
        while (getchar() != '\n');
        return;
    }
    accounts[loggedInAccountIndex].balance += amount;
    addTransaction(&accounts[loggedInAccountIndex], "DEPOSIT", amount);
    printf("Deposit successful. Current balance: %.2lf\n", accounts[loggedInAccountIndex].balance);
}

// Function to withdraw money from an account
void withdraw(struct Account accounts[], int numAccounts, int loggedInAccountIndex)
{
    if (loggedInAccountIndex == -1)
    {
        printf("Error: No account is logged in.\n");
        return;
    }
    double amount;
    printf("Enter amount to withdraw: ");
    if (scanf("%lf", &amount) != 1 || amount <= 0)
    {
        printf("Invalid withdrawal amount. Amount must be positive.\n");
        while (getchar() != '\n');
        return;
    }
    if (amount > accounts[loggedInAccountIndex].balance)
    {
        printf("Insufficient funds. Current balance: %.2lf\n", accounts[loggedInAccountIndex].balance);
        return;
    }
    accounts[loggedInAccountIndex].balance -= amount;
    addTransaction(&accounts[loggedInAccountIndex], "WITHDRAW", amount);
    printf("Withdrawal successful. Current balance: %.2lf\n", accounts[loggedInAccountIndex].balance);
}

// Function to transfer funds between accounts
void transfer(struct Account accounts[], int numAccounts, int loggedInAccountIndex)
{
    if (loggedInAccountIndex == -1)
    {
        printf("Error: No account is logged in.\n");
        return;
    }
    int toAccountNumber;
    double amount;
    int toIndex;

    printf("Enter recipient's Account Number: ");
    if (scanf("%d", &toAccountNumber) != 1)
    {
        printf("Invalid input for recipient account number.\n");
        while (getchar() != '\n');
        return;
    }

    toIndex = findAccount(accounts, numAccounts, toAccountNumber);
    if (toIndex == -1)
    {
        printf("Recipient account not found.\n");
        return;
    }

    if (loggedInAccountIndex == toIndex)
    {
        printf("Cannot transfer to the same account you are logged into.\n");
        return;
    }

    printf("Enter amount to transfer: ");
    if (scanf("%lf", &amount) != 1 || amount <= 0)
    {
        printf("Invalid transfer amount. Amount must be positive.\n");
        while (getchar() != '\n');
        return;
    }
    if (amount > accounts[loggedInAccountIndex].balance)
    {
        printf("Insufficient funds for transfer. Your current balance: %.2lf\n", accounts[loggedInAccountIndex].balance);
        return;
    }

    accounts[loggedInAccountIndex].balance -= amount;
    accounts[toIndex].balance += amount;
    addTransaction(&accounts[loggedInAccountIndex], "TRANSFER_OUT", amount);
    addTransaction(&accounts[toIndex], "TRANSFER_IN", amount);
    printf("Transfer successful. Your current balance: %.2lf\n", accounts[loggedInAccountIndex].balance);
}

// Function to check the balance of the logged-in account
void checkBalance(struct Account accounts[], int numAccounts, int loggedInAccountIndex)
{
    if (loggedInAccountIndex == -1)
    {
        printf("Error: No account is logged in.\n");
        return;
    }
    printf("Current Balance for account %d: %.2lf\n", accounts[loggedInAccountIndex].accountNumber, accounts[loggedInAccountIndex].balance);
}

// Function to display details of the logged-in account
void displayAccountDetails(struct Account accounts[], int numAccounts, int loggedInAccountIndex)
{
    if (loggedInAccountIndex == -1)
    {
        printf("Error: No account is logged in.\n");
        return;
    }
    printf("\n--- Account Details ---\n");
    printf("Account Number: %d\n", accounts[loggedInAccountIndex].accountNumber);
    printf("Account Holder Name: %s\n", accounts[loggedInAccountIndex].name);
    printf("Balance: %.2lf\n", accounts[loggedInAccountIndex].balance);
    // PIN is sensitive, not displayed here for security reasons.
}

// Function to display the transaction history of the logged-in account
void displayTransactionHistory(struct Account accounts[], int numAccounts, int loggedInAccountIndex)
{
    if (loggedInAccountIndex == -1)
    {
        printf("Error: No account is logged in.\n");
        return;
    }
    printf("\n--- Transaction History for Account %d ---\n", accounts[loggedInAccountIndex].accountNumber);
    struct Transaction *current = accounts[loggedInAccountIndex].history;
    if (current == NULL)
    {
        printf("No transactions recorded for this account.\n");
    }
    else
    {
        // Iterate and print transactions from newest to oldest (due to add to front)
        while (current != NULL)
        {
            char timestampStr[30];
            strftime(timestampStr, sizeof(timestampStr), "%Y-%m-%d %H:%M:%S", localtime(&current->timestamp));
            printf("%-12s: %.2lf on %s\n", current->type, current->amount, timestampStr);
            current = current->next;
        }
    }
}

// Function to free the memory allocated for a single account's transaction history
void freeTransactionHistory(struct Account *account)
{
    struct Transaction *current = account->history;
    struct Transaction *next;
    while (current != NULL)
    {
        next = current->next; // Save pointer to next node
        free(current);       // Free current node
        current = next;      // Move to next node
    }
    account->history = NULL; // Set head to NULL after freeing all nodes
}

// --- Admin Panel Function Definitions ---

// Function to handle admin login
bool adminLogin()
{
    char username[50];
    char password[50];
    printf("\n--- Admin Login ---\n");
    printf("Enter Admin Username: ");
    scanf("%s", username);
    printf("Enter Admin Password: ");
    scanf("%s", password);

    if (strcmp(username, ADMIN_USERNAME) == 0 && strcmp(password, ADMIN_PASSWORD) == 0)
    {
        printf("Admin login successful!\n");
        return true;
    }
    else
    {
        printf("Invalid admin credentials.\n");
        return false;
    }
}

// Main admin panel loop
void adminPanel(struct Account accounts[], int *numAccounts)
{
    int adminChoice;
    do
    {
        printf("\n--- Admin Panel ---\n");
        printf("1. View All User Accounts\n");
        printf("2. Create New User Account (Admin)\n"); // Admin can also create
        printf("3. Modify User Account\n");
        printf("4. Delete User Account\n");
        printf("5. Search for User Account\n");
        printf("6. Logout from Admin Panel\n");
        printf("Enter your choice: ");
        if (scanf("%d", &adminChoice) != 1)
        {
            printf("Invalid input. Please enter a number.\n");
            while (getchar() != '\n'); // Clear invalid input
            adminChoice = -1;
            continue;
        }

        switch (adminChoice)
        {
        case 1:
            viewAllAccounts(accounts, *numAccounts);
            break;
        case 2:
            createAccount(accounts, numAccounts); // Reuse existing createAccount function
            break;
        case 3:
            modifyAccount(accounts, *numAccounts);
            break;
        case 4:
            deleteAccount(accounts, numAccounts);
            break;
        case 5:
            searchAccount(accounts, *numAccounts);
            break;
        case 6:
            printf("Logged out from Admin Panel.\n");
            break;
        default:
            printf("Invalid choice. Please try again.\n");
        }
    } while (adminChoice != 6);
}

// Admin function to view all accounts
void viewAllAccounts(struct Account accounts[], int numAccounts)
{
    printf("\n--- All User Accounts ---\n");
    if (numAccounts == 0)
    {
        printf("No accounts registered yet.\n");
        return;
    }

    for (int i = 0; i < numAccounts; i++)
    {
        printf("\nAccount Index: %d\n", i);
        printf("  Account Number: %d\n", accounts[i].accountNumber);
        printf("  Account Holder Name: %s\n", accounts[i].name);
        printf("  PIN: %d\n", accounts[i].pin); // Admin can see PIN
        printf("  Balance: %.2lf\n", accounts[i].balance);
        
        // Optionally display transaction history for each account (can be verbose for many accounts)
        printf("  --- Transaction History (for account %d) ---\n", accounts[i].accountNumber);
        struct Transaction *current = accounts[i].history;
        if (current == NULL)
        {
            printf("    No transactions.\n");
        }
        else
        {
            while (current != NULL)
            {
                char timestampStr[30];
                strftime(timestampStr, sizeof(timestampStr), "%Y-%m-%d %H:%M:%S", localtime(&current->timestamp));
                printf("    %-12s: %.2lf on %s\n", current->type, current->amount, timestampStr);
                current = current->next;
            }
        }
    }
}

// Admin function to delete a user account
void deleteAccount(struct Account accounts[], int *numAccounts)
{
    if (*numAccounts == 0)
    {
        printf("No accounts to delete.\n");
        return;
    }

    int accountNumberToDelete;
    printf("Enter Account Number to delete: ");
    if (scanf("%d", &accountNumberToDelete) != 1)
    {
        printf("Invalid input for account number.\n");
        while (getchar() != '\n');
        return;
    }

    int indexToDelete = findAccount(accounts, *numAccounts, accountNumberToDelete);
    if (indexToDelete != -1)
    {
        // Free transaction history linked list before deleting the account data
        freeTransactionHistory(&accounts[indexToDelete]);

        // Shift accounts to fill the gap
        for (int i = indexToDelete; i < *numAccounts - 1; i++)
        {
            accounts[i] = accounts[i + 1];
        }
        (*numAccounts)--; // Decrement total number of accounts
        printf("Account %d deleted successfully.\n", accountNumberToDelete);
    }
    else
    {
        printf("Account %d not found.\n", accountNumberToDelete);
    }
}

// Admin function to modify a user account
void modifyAccount(struct Account accounts[], int numAccounts)
{
    if (numAccounts == 0)
    {
        printf("No accounts to modify.\n");
        return;
    }

    int accountNumberToModify;
    printf("Enter Account Number to modify: ");
    if (scanf("%d", &accountNumberToModify) != 1)
    {
        printf("Invalid input for account number.\n");
        while (getchar() != '\n');
        return;
    }

    int indexToModify = findAccount(accounts, numAccounts, accountNumberToModify);
    if (indexToModify != -1)
    {
        int modifyChoice;
        do
        {
            printf("\n--- Modify Account %d ---\n", accountNumberToModify);
            printf("1. Change Account Holder Name\n");
            printf("2. Change PIN\n");
            printf("3. Adjust Balance\n");
            printf("4. Back to Admin Panel\n");
            printf("Enter your choice: ");
            if (scanf("%d", &modifyChoice) != 1)
            {
                printf("Invalid input. Please enter a number.\n");
                while (getchar() != '\n');
                modifyChoice = -1;
                continue;
            }

            switch (modifyChoice)
            {
            case 1:
                printf("Enter new Account Holder Name: ");
                getchar(); // Consume newline
                fgets(accounts[indexToModify].name, sizeof(accounts[indexToModify].name), stdin);
                accounts[indexToModify].name[strcspn(accounts[indexToModify].name, "\n")] = '\0';
                printf("Account name updated successfully.\n");
                break;
            case 2:
                printf("Enter new PIN (4 digits): ");
                int newPin;
                if (scanf("%d", &newPin) != 1 || newPin < 1000 || newPin > 9999)
                {
                    printf("Invalid PIN. PIN must be a 4-digit number.\n");
                    while (getchar() != '\n');
                }
                else
                {
                    accounts[indexToModify].pin = newPin;
                    printf("PIN updated successfully.\n");
                }
                break;
            case 3:
                printf("Enter new Balance: ");
                double newBalance;
                if (scanf("%lf", &newBalance) != 1 || newBalance < 0)
                {
                    printf("Invalid balance. Balance cannot be negative.\n");
                    while (getchar() != '\n');
                }
                else
                {
                    accounts[indexToModify].balance = newBalance;
                    printf("Balance updated successfully.\n");
                }
                break;
            case 4:
                printf("Returning to Admin Panel.\n");
                break;
            default:
                printf("Invalid choice. Please try again.\n");
            }
        } while (modifyChoice != 4);
    }
    else
    {
        printf("Account %d not found.\n", accountNumberToModify);
    }
}

// Admin function to search for a specific account and display its details
void searchAccount(struct Account accounts[], int numAccounts)
{
    if (numAccounts == 0)
    {
        printf("No accounts to search from.\n");
        return;
    }

    int accountNumberToSearch;
    printf("Enter Account Number to search: ");
    if (scanf("%d", &accountNumberToSearch) != 1)
    {
        printf("Invalid input for account number.\n");
        while (getchar() != '\n');
        return;
    }

    int index = findAccount(accounts, numAccounts, accountNumberToSearch);
    if (index != -1)
    {
        printf("\n--- Account Found (Account Number: %d) ---\n", accounts[index].accountNumber);
        printf("  Account Holder Name: %s\n", accounts[index].name);
        printf("  PIN: %d\n", accounts[index].pin);
        printf("  Balance: %.2lf\n", accounts[index].balance);

        // Display transaction history for the found account
        printf("  --- Transaction History ---\n");
        struct Transaction *current = accounts[index].history;
        if (current == NULL)
        {
            printf("    No transactions recorded.\n");
        }
        else
        {
            while (current != NULL)
            {
                char timestampStr[30];
                strftime(timestampStr, sizeof(timestampStr), "%Y-%m-%d %H:%M:%S", localtime(&current->timestamp));
                printf("    %-12s: %.2lf on %s\n", current->type, current->amount, timestampStr);
                current = current->next;
            }
        }
    }
    else
    {
        printf("Account %d not found.\n", accountNumberToSearch);
    }
}