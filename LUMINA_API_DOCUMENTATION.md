# LUMINA - API Documentation and Data Contracts

**Complete API Reference for LUMINA AI-Powered Pharmaceutical Chatbot**

---

## 📋 Table of Contents

1. [API Overview](#api-overview)
2. [Integration Endpoints](#integration-endpoints)
3. [Chat API - Core Functionality](#chat-api---core-functionality)
4. [System Information Endpoints](#system-information-endpoints)
5. [Chart Configurations](#chart-configurations)
6. [Error Handling](#error-handling)
7. [Integration Guide](#integration-guide)
8. [Rate Limiting and Performance](#rate-limiting-and-performance)
9. [Security Considerations](#security-considerations)

---

## 🔌 API Overview

LUMINA API is built on FastAPI and provides RESTful endpoints for integrating the AI-powered pharmaceutical chatbot into any dashboard or application. The API is designed for easy integration with existing systems.

**Base URL**: `http://localhost:8001`
**Content-Type**: `application/json`
**CORS**: Configurable for cross-origin integration
**Integration**: Supports iframe embedding, direct API calls, and JavaScript widget integration

### Integration Methods

1. **Direct API Integration**: Call endpoints directly from your application
2. **iframe Embedding**: Embed the chatbot interface in an iframe
3. **JavaScript Widget**: Include chatbot as a JavaScript component
4. **Webhook Integration**: Receive notifications and updates via webhooks

---

## 1. Integration Endpoints

### `GET /`
**Description**: Demo interface for chatbot testing and demonstration

**Request**: No parameters
**Response**: HTML page with embedded chatbot
**Headers**: 
- `Cache-Control: no-cache`
- `Content-Type: text/html`

**Usage**: Development and demonstration purposes only
**Integration**: Not recommended for production integration

### `GET /chat-widget`
**Description**: Embeddable chatbot widget for iframe integration

**Request**: No parameters
**Response**: Lightweight HTML chatbot interface
**Headers**: `X-Frame-Options: ALLOWALL` (for iframe embedding)

**Usage Example**:
```html
<iframe src="http://localhost:8001/chat-widget" 
        width="100%" height="600px" frameborder="0">
</iframe>
```

### `GET /chat-widget.js`
**Description**: JavaScript widget for direct integration

**Request**: No parameters
**Response**: JavaScript file for chatbot integration
**Headers**: `Content-Type: application/javascript`

**Usage Example**:
```html
<div id="lumina-chatbot"></div>
<script src="http://localhost:8001/chat-widget.js"></script>
<script>
  LuminaChatbot.init({
    container: '#lumina-chatbot',
    width: '100%',
    height: '600px'
  });
</script>
```

---

## 2. Chat API - Core Functionality

### `POST /chat`
**Description**: Main endpoint for AI Assistant communication. Handles all types of user queries and returns formatted responses with data and visualizations.

#### Request Model (`ChatMessage`)
```json
{
  "message": "string",           // REQUIRED: User query in natural language
  "conversation_id": "string"    // OPTIONAL: Conversation ID (currently unused)
}
```

**Request Validation**:
- `message`: Minimum 1 character, maximum 2000 characters
- `conversation_id`: Optional, UUID format (if provided)

#### Response Model (`ChatResponse`)
```json
{
  "response": "string",                    // Text response for user
  "data": [                               // Tabular data (can be empty list)
    {
      "column_name": "value",             // Dynamic columns with natural names
      "another_column": "value"
    }
  ],
  "chart_config": {                       // Chart configuration (can be null)
    "chart_type": "line|bar|pie",
    "title": "string",
    "chart_data": [
      {
        "label": "string",
        "value": "number|string"
      }
    ],
    "x_axis": "string",
    "y_axis": "string",
    "category": "string",                 // Only for pie charts
    "value": "string"                     // Only for pie charts
  },
  "suggestions": [                        // List of next query suggestions (3-5 items)
    "string"
  ],
  "data_count": "number",                 // Number of returned records
  "query_type": "meta_information|transactional|visualization|insights|unclear",
  "query_explanation": "string",         // Query explanation (optional)
  "target_table": "string",              // Target table (optional)
  "conversation_id": "string",           // Conversation ID (optional)
  "show_in_right_panel": "boolean",      // Whether to show right panel
  "user_query": "string",                // Original user query
  "is_capa_focused": "boolean"           // Whether query is CAPA-focused
}
```

#### Detailed Query Types

**1. Meta-Information (`meta_information`)**
- **Purpose**: Information about available data
- **Examples**: "What data do you have?", "Tell me about CAPA data"
- **Response**: `show_in_right_panel: false`, `data: []`, `chart_config: null`

**2. Transactional (`transactional`)**
- **Purpose**: Record lists, data tables
- **Examples**: "Show deviations from last month", "List open CAPAs"
- **Response**: `show_in_right_panel: true`, `data: [...]`, `chart_config: null`

**3. Visualization (`visualization`)**
- **Purpose**: Charts, trends, distributions
- **Examples**: "Show deviation trends", "Create pie chart of risk levels"
- **Response**: `show_in_right_panel: true`, `data: []`, `chart_config: {...}`

**4. Insights (`insights`)**
- **Purpose**: Analysis, conclusions, recommendations
- **Examples**: "Analyze CAPA effectiveness", "What are the main issues?"
- **Response**: `show_in_right_panel: true`, `data: [...]`, `chart_config: null`

**5. Unclear (`unclear`)**
- **Purpose**: Ambiguous or incorrect queries
- **Response**: Helpful suggestions and examples

#### Status Codes
- `200`: Success - query processed
- `422`: Validation Error - incorrect request format
- `500`: Internal Server Error - processing error

#### Request/Response Examples

**Example 1: Transactional Query**
```json
// REQUEST
{
  "message": "Show high-risk deviations from last month"
}

// RESPONSE
{
  "response": "Found 45 high-risk deviations from last month (August 2025). 12 are still open and require immediate attention.",
  "data": [
    {
      "Deviation ID": "DEV-2025-001",
      "Risk Level": "Critical", 
      "Site": "New Jersey Plant",
      "Product": "Amlodipine 10mg",
      "Status": "Open",
      "Deviation Date": "2025-08-15",
      "Description": "Temperature excursion during storage..."
    }
  ],
  "chart_config": null,
  "suggestions": [
    "Show CAPA effectiveness for these deviations",
    "Analyze root causes of high-risk deviations", 
    "Compare sites by deviation count"
  ],
  "data_count": 45,
  "query_type": "transactional",
  "show_in_right_panel": true,
  "is_capa_focused": false
}
```

**Example 2: Visualization Query**
```json
// REQUEST
{
  "message": "Create a trend chart of deviations over the last 2 years"
}

// RESPONSE
{
  "response": "Here's the deviation trend over the last 24 months. The data shows seasonal patterns with peaks in Q2 and Q4.",
  "data": [],
  "chart_config": {
    "chart_type": "line",
    "title": "Deviation Trends Over Last 24 Months",
    "chart_data": [
      {"label": "2023-10", "value": 45},
      {"label": "2023-11", "value": 52},
      {"label": "2023-12", "value": 38}
    ],
    "x_axis": "Month",
    "y_axis": "Deviation Count"
  },
  "suggestions": [
    "Analyze seasonal patterns in more detail",
    "Show breakdown by risk level",
    "Compare with CAPA implementation trends"
  ],
  "data_count": 0,
  "query_type": "visualization", 
  "show_in_right_panel": true,
  "is_capa_focused": false
}
```

**Example 3: Meta-Information Query**
```json
// REQUEST
{
  "message": "What can you tell me about CAPA data?"
}

// RESPONSE
{
  "response": "I have comprehensive CAPA (Corrective and Preventive Action) data with 6,941 records...",
  "data": [],
  "chart_config": null,
  "suggestions": [
    "List all CAPAs from last month",
    "Show CAPA effectiveness trends",
    "Analyze CAPA types distribution"
  ],
  "data_count": 0,
  "query_type": "meta_information",
  "show_in_right_panel": false,
  "is_capa_focused": true
}
```

---

## 3. System Information Endpoints

### `GET /api`
**Description**: Basic API and system information

**Request**: No parameters
**Response**:
```json
{
  "message": "LUMINA Intelligent Chatbot API is running",
  "version": "3.0.0",
  "architecture": "LLM-powered agents with 3-tier database architecture",
  "ai_engine": "OpenAI GPT-4|OLLAMA",
  "status": "operational"
}
```

### `GET /health`
**Description**: Detailed health check of all system components

**Request**: No parameters
**Response**:
```json
{
  "status": "healthy|unhealthy",
  "database": "connected|disconnected",
  "database_type": "snowflake_layered",
  "database_architecture": "Single-layer (PUBLISH only)",
  "api": "running",
  "ai_engine": "openai|ollama",
  "ai_status": "connected|disconnected|not_configured",
  "architecture": "LLM-powered intelligent agents",
  "version": "3.0.0",
  "timestamp": "2025-01-13T10:30:00Z",
  "uptime_seconds": 3600
}
```

**Status Codes**:
- `200`: System healthy
- `503`: System unhealthy (database or AI service unavailable)

### `GET /config`
**Description**: System configuration (without sensitive data)

**Request**: No parameters
**Response**:
```json
{
  "database_type": "snowflake",
  "database": "DEVIATIONS_DEV", 
  "schema": "PUBLISH_LAYER",
  "ai_service": "openai|ollama",
  "ai_model": "gpt-4o-mini|llama3.2:latest",
  "debug": false,
  "architecture": "agent-based",
  "reference_date": "2025-09-30",
  "reference_date_source": "config|system",
  "default_trends_months": 24,
  "default_table_months": 3,
  "max_tokens": 2000
}
```

### `GET /chat/context-summary`
**Description**: Conversation context summary (currently disabled)

**Request**: No parameters
**Response**:
```json
{
  "has_context": false,
  "entities_count": 0,
  "flow_steps": 0,
  "last_query_available": false,
  "session_duration": "N/A - conversation history disabled",
  "message": "Conversation history and context management has been disabled. Each query is processed independently.",
  "feature_status": "disabled"
}
```

---

## 4. Chart Configurations

### Line Chart Configuration
**Usage**: Time trends, data series
```json
{
  "chart_type": "line",
  "title": "Deviation Trends Over Time",
  "chart_data": [
    {
      "label": "2025-01",
      "value": 45
    },
    {
      "label": "2025-02", 
      "value": 38
    },
    {
      "label": "2025-03",
      "value": 52
    }
  ],
  "x_axis": "Month",
  "y_axis": "Count"
}
```

### Bar Chart Configuration
**Usage**: Category comparisons, distributions
```json
{
  "chart_type": "bar",
  "title": "Deviations by Site",
  "chart_data": [
    {
      "label": "New Jersey Plant",
      "value": 123
    },
    {
      "label": "Frankfurt Site", 
      "value": 89
    },
    {
      "label": "Singapore Facility",
      "value": 67
    }
  ],
  "x_axis": "Site",
  "y_axis": "Count"
}
```

### Pie Chart Configuration
**Usage**: Percentage distributions, parts of whole
```json
{
  "chart_type": "pie",
  "title": "Risk Distribution",
  "chart_data": [
    {
      "label": "Critical",
      "value": 25
    },
    {
      "label": "Major",
      "value": 45
    },
    {
      "label": "Minor",
      "value": 30
    }
  ],
  "category": "Risk Level",
  "value": "Count"
}
```

---

## 5. Error Handling

### Standard HTTP Error Response
```json
{
  "detail": "Internal server error",
  "status_code": 500,
  "timestamp": "2025-01-13T10:30:00Z",
  "path": "/chat"
}
```

### Chat-Specific Error Response
**When system cannot process query, returns graceful error response:**
```json
{
  "response": "I apologize, but I'm currently unable to process your request. Please try again in a moment or rephrase your question.",
  "data": [],
  "chart_config": null,
  "suggestions": [
    "Try asking about deviation data",
    "Ask for CAPA information", 
    "Request system status"
  ],
  "data_count": 0,
  "query_type": "unclear",
  "query_explanation": "System error occurred during processing",
  "show_in_right_panel": false,
  "error_type": "processing_error"
}
```

### Validation Error Response (422)
```json
{
  "detail": [
    {
      "loc": ["body", "message"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

---

## 6. Integration Guide

### Method 1: Direct API Integration

**Step 1: Initialize Connection**
```javascript
const LUMINA_API_BASE = 'http://localhost:8001';

async function queryLumina(message) {
    const response = await fetch(`${LUMINA_API_BASE}/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message: message,
            conversation_id: null
        })
    });
    return await response.json();
}
```

**Step 2: Handle Response**
```javascript
queryLumina("Show high-risk deviations from last month")
    .then(data => {
        // Display text response
        displayMessage(data.response);
        
        // Handle data table
        if (data.data && data.data.length > 0) {
            renderTable(data.data);
        }
        
        // Handle chart
        if (data.chart_config) {
            renderChart(data.chart_config);
        }
        
        // Display suggestions
        displaySuggestions(data.suggestions);
    });
```

### Method 2: iframe Integration

**Basic iframe Embedding**:
```html
<div class="chatbot-container">
    <iframe 
        src="http://localhost:8001/chat-widget"
        width="100%" 
        height="600px" 
        frameborder="0"
        allow="clipboard-read; clipboard-write">
    </iframe>
</div>
```

**Responsive iframe**:
```css
.chatbot-container {
    position: relative;
    width: 100%;
    height: 600px;
    min-height: 400px;
}

.chatbot-container iframe {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    border: none;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}
```

### Method 3: JavaScript Widget Integration

**Include Widget Script**:
```html
<script src="http://localhost:8001/chat-widget.js"></script>
```

**Initialize Widget**:
```javascript
const chatbot = new LuminaChatbot({
    container: '#my-chatbot-container',
    apiBase: 'http://localhost:8001',
    theme: {
        primaryColor: '#007bff',
        backgroundColor: '#ffffff',
        textColor: '#333333'
    },
    onResponse: function(data) {
        // Custom response handling
        console.log('Chatbot response:', data);
    }
});
```

### Integration Best Practices

1. **Error Handling**: Always implement proper error handling for API calls
2. **Loading States**: Show loading indicators during query processing
3. **Responsive Design**: Ensure chatbot adapts to different screen sizes
4. **Security**: Use HTTPS in production and configure CORS properly
5. **Performance**: Implement request debouncing for better user experience

---

## 7. Rate Limiting and Performance

### Request Limits
- **Rate Limit**: 60 requests/minute per IP (development)
- **Timeout**: 30 seconds per request
- **Max Request Size**: 10KB
- **Concurrent Requests**: 10 per IP

### Performance Metrics
- **Average Response Time**: < 5 seconds
- **Database Query Time**: < 2 seconds  
- **AI Processing Time**: < 3 seconds
- **Chart Generation**: < 500ms

### Caching Strategy
- **Semantic Model**: Cached in memory, hot-reload on file changes
- **Database Schema**: Cached for 1 hour
- **Static Assets**: Browser cache 24 hours
- **API Responses**: No caching (real-time data)

---

## 8. Security Considerations

### Input Validation
- **SQL Injection Protection**: Parametrized queries only
- **XSS Prevention**: Input sanitization
- **CSRF Protection**: SameSite cookies
- **Request Size Limits**: 10KB maximum

### Data Protection
- **No PII Logging**: Personal data excluded from logs
- **Database Credentials**: Environment variables only
- **API Keys**: Encrypted storage
- **Audit Trail**: All queries logged for compliance

### CORS Configuration
```python
# Development
CORS_ORIGINS = ["*"]

# Production  
CORS_ORIGINS = [
    "https://yourdomain.com",
    "https://app.yourdomain.com"
]
```

---

**© 2024 LUMINA - Pharmaceutical Deviation Management System**
**API Documentation - Version 3.0.0**