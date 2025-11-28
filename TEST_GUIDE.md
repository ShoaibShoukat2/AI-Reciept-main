# API Testing Guide

## Overview
The `test.py` script provides comprehensive testing for all Receipt Spending Analyzer API endpoints.

## Prerequisites

1. **Server Running**: Make sure your Flask server is running at `http://192.168.100.186:5015`
2. **Test Image**: Ensure `test.jpg` exists in the project root directory
3. **Dependencies**: Install required packages:
   ```bash
   pip install requests
   ```

## Running the Tests

### Full Test Suite
```bash
python test.py
```

This will test all endpoints in sequence:
- ✅ Health Check
- ✅ CORS Testing  
- ✅ Workspace Management (Create, List, Get, Update, Delete)
- ✅ Category Management (Initialize, Add)
- ✅ Receipt Processing (Upload, Parse, Correct)
- ✅ Transactions & Budgets (List, Create Budget, Get Utilization)
- ✅ Reports & Analytics (Reports, Charts)
- ✅ AI Insights & Advice (Advice, Chat, Insights)

### Configuration

Edit these variables in `test.py` if needed:
```python
BASE_URL = "http://192.168.100.186:5015"    # Your server URL
TEST_TOKEN = "test-user-api-demo"            # Test authentication token
TEST_IMAGE_PATH = "test.jpg"                 # Path to test receipt image
```

## What the Script Tests

### 1. Health & CORS
- `GET /v1/health` - Server health check
- `GET /v1/cors-test` - CORS functionality

### 2. Workspace Management
- `POST /v1/instances` - Create workspace
- `GET /v1/instances` - List workspaces  
- `GET /v1/instances/{id}` - Get workspace details
- `PUT /v1/instances/{id}` - Update workspace
- `DELETE /v1/instances/{id}` - Delete workspace

### 3. Category Management
- `POST /v1/instances/{id}/initialize` - Bulk add categories
- `POST /v1/instances/{id}/categories` - Add single category

### 4. Receipt Processing
- `POST /v1/reciepts` - Upload & parse receipt (uses test.jpg)
- `GET /v1/reciepts/{id}` - Get parsed receipt
- `PATCH /v1/reciepts/{id}` - Correct parsed receipt

### 5. Transactions & Budgets
- `GET /v1/instances/{id}/transactions` - List transactions
- `POST /v1/instances/{id}/budgets` - Create/update budget
- `GET /v1/instances/{id}/budgets` - Get budget utilization

### 6. Reports & Analytics
- `GET /v1/instances/{id}/reports` - Get instance reports
- `GET /v1/instances/{id}/graphs` - Get chart data (pie, bar, line)

### 7. AI Features
- `POST /v1/instances/{id}/advice` - Generate financial advice
- `POST /v1/instances/{id}/chat` - Chat with AI assistant
- `GET /v1/instances/{id}/insights` - Get predictive insights

## Expected Output

The script provides detailed output for each test:
```
============================================================
  WORKSPACE MANAGEMENT
============================================================

🧪 Testing: Create Workspace
   POST /v1/instances
   Status: 201
   ✅ Success: {"instance_id": "abc-123", "created_at": "2024...
   📝 Workspace ID: abc-123

🧪 Testing: List Workspaces
   GET /v1/instances
   Status: 200
   ✅ Success: {"instances": [{"id": "abc-123", "name": "Test...
```

## Cleanup

The script automatically cleans up created resources:
- Deletes test workspace at the end
- Handles interruption gracefully (Ctrl+C)
- Shows summary of created resources

## Error Handling

- ✅ **401 Errors**: Check if Authorization header is properly set
- ✅ **404 Errors**: Endpoint might not exist or be implemented  
- ✅ **500 Errors**: Server-side issues (check server logs)
- ✅ **Connection Errors**: Verify server is running at correct URL

## Manual Testing

You can also test individual endpoints manually using curl:

```bash
# Health check
curl http://192.168.100.186:5015/v1/health

# Create workspace
curl -X POST http://192.168.100.186:5015/v1/instances \
  -H "Authorization: Bearer test-user" \
  -H "Content-Type: application/json" \
  -d '{"name": "Test Workspace"}'

# Upload receipt
curl -X POST http://192.168.100.186:5015/v1/reciepts \
  -H "Authorization: Bearer test-user" \
  -F "reciept=@test.jpg" \
  -F "instance_id=your-workspace-id"
```

## Troubleshooting

### Common Issues
1. **Server not running**: Make sure Flask app is running on port 5015
2. **Missing test.jpg**: Place a receipt image named `test.jpg` in project root
3. **Permission errors**: Ensure proper file permissions for test.jpg
4. **Network issues**: Verify the server IP address is correct

### Debug Mode
For more detailed debugging, you can add print statements in the `make_request()` function to see raw responses. 