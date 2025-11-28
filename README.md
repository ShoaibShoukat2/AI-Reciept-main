# Receipt Spending Analyzer API

## 📌 Introduction

The **Receipt Spending Analyzer API** is a Flask-based service that allows users to scan receipts, automatically categorize purchases using AI, generate insightful spending reports, and receive personalized financial advice. It integrates LLM-based categorization, CSV-based storage for lightweight persistence, and data visualization capabilities to help users better understand and optimize their spending habits.

---

## ✨ Features

* **Workspace Management** – Create, list, update, and delete budget workspaces.
* **Category Management** – Add, rename, and remove expense categories.
* **Receipt Processing** – Upload, parse, and correct scanned receipts.
* **Transactions & Budgets** – Query transactions and set spending limits.
* **Reports & Analytics** – Generate numeric reports, charts, and CSV exports.
* **AI Insights & Advice** – Get spending forecasts, anomaly detection, and tips.
* **Health Check** – Ensure the service is running.

---

## 🛠 Tech Stack

* **Backend Framework**: Flask (Python)
* **AI Processing**: OpenAI API
* **Data Handling**: Pandas (CSV-based storage)
* **Image Processing**: OpenAI Vision / Multi-Modal LLM
* **Visualization**: Matplotlib / Plotly
* **Environment**: Python 3.9+

---

## 📡 API Endpoints

### **1 Workspace / Instance Management**

* `POST /v1/instances` – Create Workspace
* `GET /v1/instances` – List Workspaces
* `GET /v1/instances/{id}` – Get Workspace Details
* `PUT /v1/instances/{id}` – Rename / Update Workspace
* `DELETE /v1/instances/{id}` – Delete Workspace

### **2 Category Management**

* `POST /v1/instances/{id}/initialize` – Bulk Initialise Categories
* `POST /v1/instances/{id}/categories` – Add Single Category
* `PUT /v1/categories/{cat_id}` – Rename Category
* `DELETE /v1/categories/{cat_id}` – Delete Category

### **3 Receipt Upload & Parsing**

* `POST /v1/receipts` – Upload & Parse Receipt
* `GET /v1/receipts/{receipt_id}` – Retrieve Parsed Receipt
* `PATCH /v1/receipts/{receipt_id}` – Correct Parsed Receipt

### **4 Transactions & Budgets**

* `GET /v1/instances/{id}/transactions` – List Transactions
* `POST /v1/instances/{id}/budgets` – Create / Update Budget
* `GET /v1/instances/{id}/budgets` – Get Budget Utilisation

### **5 Reports, Graphs, Export**

* `GET /v1/instances/{id}/reports` – Numeric Reports
* `GET /v1/instances/{id}/graphs` – Chart Generator
* `GET /v1/instances/{id}/export` – CSV Export

### **6 Insights & Advice**

* `POST /v1/instances/{id}/advice` – Generate Advice
* `POST /v1/instances/{id}/chat` – Conversational Chat
* `GET /v1/instances/{id}/insights` – Predictive Insights

### **7 Health Check**

* `GET /v1/health` – Service Liveness

### Transaction Management

#### Add Manual Transaction
```http
POST /v1/instances/{id}/transactions
Authorization: Bearer {token}
Content-Type: application/json

{
  "text": "Coffee Shop",
  "amount": 4.50,
  "category_id": 1,
  "date": "2024-01-15",
  "receipt_id": "manual_entry"
}
```

**Response:**
```json
{
  "message": "Transaction added successfully",
  "transaction": {
    "date": "2024-01-15",
    "text": "Coffee Shop",
    "amount": 4.50,
    "category": "Food & Dining",
    "category_id": 1,
    "receipt_id": "manual_entry"
  }
}
```

**Required Fields:**
- `text` - Description of the transaction
- `amount` - Transaction amount (must be > 0)
- `category_id` - Valid category ID for this instance

**Optional Fields:**
- `date` - Transaction date in YYYY-MM-DD format (defaults to current date)
- `receipt_id` - Custom receipt identifier (defaults to "manual_entry")

#### Frontend Usage Example
```javascript
// Add a manual transaction
const addManualTransaction = async (instanceId, transactionData) => {
  const response = await fetch(`https://recai.applytocollege.pk/v1/instances/${instanceId}/transactions`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${userToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      text: transactionData.description,
      amount: parseFloat(transactionData.amount),
      category_id: parseInt(transactionData.categoryId),
      date: transactionData.date || new Date().toISOString().split('T')[0], // YYYY-MM-DD
      receipt_id: transactionData.receiptId || 'manual_entry'
    })
  });
  
  const result = await response.json();
  
  if (response.ok) {
    console.log('✅ Transaction added:', result.transaction);
    return result.transaction;
  } else {
    console.error('❌ Failed to add transaction:', result.error);
    throw new Error(result.error);
  }
};

// Usage example
try {
  const newTransaction = await addManualTransaction('your-instance-id', {
    description: 'Lunch at cafe',
    amount: '12.50',
    categoryId: '1',
    date: '2024-01-15'
  });
  
  // Update your UI with the new transaction
  refreshTransactionsList();
} catch (error) {
  showErrorMessage(`Failed to add transaction: ${error.message}`);
}
```

#### List Transactions with Indices
```http
GET /v1/instances/{id}/transactions/detailed?limit=50&offset=0
Authorization: Bearer {token}
```

**Response:**
```json
{
  "transactions": [
    {
      "index": 0,
      "date": "2024-01-15",
      "text": "Coffee",
      "amount": 4.50,
      "category": "Food & Dining",
      "category_id": 1,
      "receipt_id": "receipt_123"
    }
  ],
  "total_count": 25,
  "offset": 0,
  "limit": 50
}
```

#### Delete Individual Transaction
```http
DELETE /v1/instances/{id}/transactions/{transaction_index}
Authorization: Bearer {token}
```

**Response:**
```json
{
  "message": "Transaction deleted successfully",
  "deleted_transaction": {
    "index": 5,
    "text": "Coffee",
    "amount": 4.50,
    "date": "2024-01-15",
    "receipt_id": "receipt_123"
  },
  "remaining_count": 24
}
```

#### Delete All Transactions from a Receipt
```http
DELETE /v1/instances/{id}/receipts/{receipt_id}/transactions
Authorization: Bearer {token}
```

**Response:**
```json
{
  "message": "All transactions for receipt receipt_123 deleted successfully",
  "receipt_id": "receipt_123",
  "deleted_count": 3,
  "deleted_items": [
    {"text": "Coffee", "amount": 4.50, "date": "2024-01-15"},
    {"text": "Sandwich", "amount": 8.99, "date": "2024-01-15"}
  ],
  "remaining_count": 21
}
```

---

## 🔑 Environment Variables

Create a `.env` file in the root of the project:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

---

## ⚙️ Installation Guide

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/receipt-spending-analyzer.git
cd receipt-spending-analyzer
```

### 2️⃣ Create a Virtual Environment

```bash
python -m venv venv
```

### 3️⃣ Activate the Environment

* **Windows**

```bash
venv\Scripts\activate
```

* **Mac/Linux**

```bash
source venv/bin/activate
```

### 4️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

### 5️⃣ Set Environment Variables

Create `.env` file and add:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 6️⃣ Run the Flask Server

```bash
flask run
```

The API will be available at `http://127.0.0.1:5000`.

---

## 📜 License

This project is licensed under the **MIT License** – you’re free to use, modify, and distribute it as long as attribution is provided.


