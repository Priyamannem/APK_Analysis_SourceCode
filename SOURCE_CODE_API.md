# 📄 Source Code API Documentation

## New API Endpoints for Accessing Decompiled Source Code

After an APK analysis is completed, you can access the decompiled Java source code through these endpoints:

---

## 📋 **1. Get Source Code Directory Tree**

### **Endpoint:**
```
GET /api/analysis/{analysis_id}/source/tree
```

### **Description:**
Returns the complete directory structure of the decompiled source code.

### **Parameters:**
- `analysis_id` (path): The ID of the completed analysis

### **Response:**
```json
{
  "analysis_id": 1,
  "package_name": "com.example.app",
  "total_files": 245,
  "tree": [
    {
      "name": "com",
      "type": "directory",
      "path": "com",
      "children": [
        {
          "name": "MainActivity.java",
          "type": "file",
          "path": "com/example/MainActivity.java",
          "size": 5432,
          "extension": ".java"
        }
      ]
    }
  ]
}
```

### **Example:**
```bash
curl http://127.0.0.1:8000/api/analysis/1/source/tree
```

---

## 📄 **2. Get Specific Source File**

### **Endpoint:**
```
GET /api/analysis/{analysis_id}/source/file?file_path={path}
```

### **Description:**
Returns the content of a specific Java source file.

### **Parameters:**
- `analysis_id` (path): The ID of the completed analysis
- `file_path` (query): Relative path to the file (e.g., `com/example/MainActivity.java`)

### **Response:**
```json
{
  "analysis_id": 1,
  "file_path": "com/example/MainActivity.java",
  "file_name": "MainActivity.java",
  "size": 5432,
  "lines": 187,
  "content": "package com.example;\n\nimport android.app.Activity;\n..."
}
```

### **Example:**
```bash
curl "http://127.0.0.1:8000/api/analysis/1/source/file?file_path=com/example/MainActivity.java"
```

### **JavaScript Example:**
```javascript
const response = await fetch(
  `/api/analysis/1/source/file?file_path=${encodeURIComponent('com/example/MainActivity.java')}`
);
const data = await response.json();
console.log(data.content); // Java source code
```

---

## 🔍 **3. Search Source Code**

### **Endpoint:**
```
GET /api/analysis/{analysis_id}/source/search?query={term}&case_sensitive={bool}&regex={bool}
```

### **Description:**
Search for text or patterns within the decompiled source code.

### **Parameters:**
- `analysis_id` (path): The ID of the completed analysis
- `query` (query, required): Search term or regex pattern
- `case_sensitive` (query, optional): Whether search is case sensitive (default: `false`)
- `regex` (query, optional): Whether query is a regex pattern (default: `false`)

### **Response:**
```json
{
  "analysis_id": 1,
  "query": "password",
  "case_sensitive": false,
  "regex": false,
  "total_matches": 12,
  "matches": [
    {
      "file": "com/example/LoginActivity.java",
      "line": 45,
      "content": "String password = editText.getText().toString();",
      "matched": ["password"]
    },
    {
      "file": "com/example/Utils.java",
      "line": 23,
      "content": "private static final String PASSWORD_KEY = \"pwd\";",
      "matched": ["PASSWORD"]
    }
  ],
  "truncated": false
}
```

### **Example - Simple Text Search:**
```bash
curl "http://127.0.0.1:8000/api/analysis/1/source/search?query=password"
```

### **Example - Case-Sensitive Search:**
```bash
curl "http://127.0.0.1:8000/api/analysis/1/source/search?query=API_KEY&case_sensitive=true"
```

### **Example - Regex Search:**
```bash
curl "http://127.0.0.1:8000/api/analysis/1/source/search?query=http.*://.*&regex=true"
```

### **JavaScript Examples:**
```javascript
// Simple search
const searchResults = await fetch(
  `/api/analysis/1/source/search?query=password`
).then(r => r.json());

// Regex search for URLs
const urlResults = await fetch(
  `/api/analysis/1/source/search?query=${encodeURIComponent('https?://[^\\s]+'  )}&regex=true`
).then(r => r.json());

// Case-sensitive search
const apiKeyResults = await fetch(
  `/api/analysis/1/source/search?query=API_KEY&case_sensitive=true`
).then(r => r.json());
```

---

## 🔒 **Security Features**

All source code endpoints include:
- **Path Traversal Prevention**: Requests for files outside the source directory are blocked
- **Analysis Validation**: Only completed analyses can be accessed
- **Result Limiting**: Search results are capped at 500 matches to prevent overwhelming responses
- **Error Handling**: Proper error messages for missing files, invalid patterns, etc.

---

## 🎯 **Use Cases**

### **1. Code Review**
```javascript
// Get the file tree
const tree = await fetch('/api/analysis/1/source/tree').then(r => r.json());

// Browse specific files
const mainActivity = await fetch(
  '/api/analysis/1/source/file?file_path=com/example/MainActivity.java'
).then(r => r.json());

console.log(mainActivity.content);
```

### **2. Security Scanning**
```javascript
// Search for hardcoded secrets
const secrets = await fetch(
  '/api/analysis/1/source/search?query=api[_-]?key&regex=true'
).then(r => r.json());

// Search for SQL queries
const sqlQueries = await fetch(
  '/api/analysis/1/source/search?query=SELECT.*FROM&regex=true'
).then(r => r.json());

// Search for network calls
const networkCalls = await fetch(
  '/api/analysis/1/source/search?query=HttpURLConnection'
).then(r => r.json());
```

### **3. Malware Detection**
```javascript
// Search for suspicious permissions
const permRequests = await fetch(
  '/api/analysis/1/source/search?query=requestPermissions'
).then(r => r.json());

// Search for runtime exec
const execCalls = await fetch(
  '/api/analysis/1/source/search?query=Runtime\\.getRuntime\\(\\)\\.exec&regex=true'
).then(r => r.json());

// Search for reflection usage
const reflectionUsage = await fetch(
  '/api/analysis/1/source/search?query=Class\\.forName&regex=true'
).then(r => r.json());
```

---

## 📊 **API Response Status Codes**

| Code | Description |
|------|-------------|
| **200** | Success - Data returned |
| **400** | Bad Request - Invalid parameters (e.g., bad regex, analysis not completed) |
| **403** | Forbidden - Path traversal attempt blocked |
| **404** | Not Found - Analysis not found or source code not available |
| **500** | Server Error - File read error or other server issue |

---

## 🌐 **Access from Frontend**

You can easily integrate these APIs into your React app:

```javascript
// In your API service (src/services/api.js)
export const getSourceTree = async (analysisId) => {
  const response = await api.get(`/api/analysis/${analysisId}/source/tree`);
  return response.data;
};

export const getSourceFile = async (analysisId, filePath) => {
  const response = await api.get(
    `/api/analysis/${analysisId}/source/file`,
    { params: { file_path: filePath } }
  );
  return response.data;
};

export const searchSource = async (analysisId, query, options = {}) => {
  const response = await api.get(
    `/api/analysis/${analysisId}/source/search`,
    { 
      params: { 
        query,
        case_sensitive: options.caseSensitive || false,
        regex: options.regex || false
      } 
    }
  );
  return response.data;
};
```

---

## ✅ **Testing the APIs**

### Via Swagger UI:
Visit **http://127.0.0.1:8000/docs** to test these endpoints interactively!

### Via Command Line:
```bash
# Get source tree
curl http://127.0.0.1:8000/api/analysis/1/source/tree

# Get specific file
curl "http://127.0.0.1:8000/api/analysis/1/source/file?file_path=com/example/MainActivity.java"

# Search for "password"
curl "http://127.0.0.1:8000/api/analysis/1/source/search?query=password"
```

---

**The source code APIs are now live! 🚀**

Access them at: **http://127.0.0.1:8000/api/analysis/{id}/source/**
