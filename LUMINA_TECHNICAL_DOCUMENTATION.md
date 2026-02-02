# LUMINA - Complete Technical Documentation

**Pharmaceutical Deviation Management System with AI-powered Chatbot**

---

## 📋 Table of Contents

1. [System Overview](#system-overview)
2. [Functional Requirements - Frontend](#functional-requirements---frontend)
3. [Functional Requirements - Chatbot](#functional-requirements---chatbot)
4. [Functional Requirements - Agents](#functional-requirements---agents)
5. [API Endpoints and Data Contracts](#api-endpoints-and-data-contracts)
6. [Non-Functional Requirements](#non-functional-requirements)
7. [System Requirements](#system-requirements)
8. [System Architecture](#system-architecture)
9. [Module Structure](#module-structure)
10. [Folder Structure](#folder-structure)

---

## 🎯 System Overview

### System Purpose
LUMINA is an intelligent AI-powered chatbot for pharmaceutical deviation management that can be integrated into any existing dashboard or application. The system leverages artificial intelligence (OpenAI GPT-4) to analyze quality data through natural language processing, providing instant insights and visualizations.

### Key Features
- **Embeddable AI Chatbot**: Can be integrated into any dashboard or web application
- **Natural Language Processing**: Understands queries in Polish and English
- **Intelligent Classification**: 4 query types (meta-information, data, visualizations, insights)
- **Dynamic Visualizations**: Automatic chart generation (line, bar, pie charts)
- **Pharmaceutical Expertise**: Specialized in GMP/FDA compliance and quality data
- **RESTful API**: Clean API for easy integration with existing systems
- **Real-time Analysis**: Instant data processing and response generation

### Integration Capabilities
- **Flexible Deployment**: Can be embedded in existing dashboards, portals, or applications
- **API-First Design**: RESTful endpoints for seamless integration
- **Responsive Interface**: Adapts to different screen sizes and container dimensions
- **Customizable Styling**: Can be styled to match existing application themes
- **Independent Operation**: Self-contained system requiring only API calls

### Core Technologies
- **Backend**: Python 3.8+, FastAPI, Pydantic
- **AI Engine**: OpenAI GPT-4 / OLLAMA (fallback)
- **Database**: Snowflake (3-tier architecture)
- **Frontend**: React 18, TailwindCSS, Recharts (modern responsive UI)
- **Semantic Model**: YAML-based configuration

---

## 🖥️ Functional Requirements - Frontend

### F-FE-001: Modern React Chatbot Interface
**Description**: AI Assistant built with React for modern, responsive user experience
- **Requirements**:
  - React 18 with functional components and hooks
  - TailwindCSS for responsive, utility-first styling
  - Self-contained chatbot component architecture
  - Embeddable via build output or iframe integration
  - Configurable theming and dimensions
  - No dependency on specific dashboard framework
  - Mobile-first responsive design

### F-FE-002: Two-Panel Chat Interface
**Description**: Intelligent dual-panel layout for conversation and data display
- **Requirements**:
  - **Left Panel**: Conversation interface (40% width)
  - **Right Panel**: Data/charts display (60% width)
  - Dynamic panel management (auto-hide right panel when not needed)
  - Smooth transitions and animations
  - Responsive breakpoints for mobile devices
  - Horizontal scrolling for wide data tables

### F-FE-003: Data Visualization with Recharts
**Description**: Dynamic display of query results and visualizations using modern charting
- **Requirements**:
  - **Tables**: Auto-formatted with natural column names and responsive design
  - **Charts**: Recharts integration (line, bar, pie charts) with interactive tooltips
  - **Smart Formatting**: Description columns with proper text wrapping
  - **Natural Headers**: Business-friendly column names
  - **Responsive Layout**: Adapts to container dimensions with proper overflow handling

### F-FE-004: Integration Features
**Description**: Features supporting integration with existing systems
- **Requirements**:
  - **API-driven**: All functionality accessible via REST API
  - **Customizable Styling**: CSS variables for theme customization
  - **Event Callbacks**: JavaScript events for parent application integration
  - **Loading States**: Professional loading indicators
  - **Error Handling**: Graceful error display and recovery

### F-FE-005: Standalone Demo Interface
**Description**: Optional standalone interface for testing and demonstration
- **Requirements**:
  - Simple HTML page for chatbot demonstration
  - Basic branding and styling
  - Full chatbot functionality showcase
  - Used for development and client demonstrations only

---

## 💬 Functional Requirements - Chatbot

### F-CB-001: Query Classification
**Description**: Intelligent classification of user queries into 4 types
- **Query Types**:
  1. **Meta-information** (`meta_information`): About available data
  2. **Transactional data** (`transactional`): Lists, data tables
  3. **Visualizations** (`visualization`): Charts, trends
  4. **Insights** (`insights`): Analysis, recommendations

### F-CB-002: Natural Language Processing
**Description**: Analysis and interpretation of natural language queries
- **Requirements**:
  - User intent recognition
  - Business term mapping to database structure
  - Support for Polish and English queries
  - Date and time period recognition

### F-CB-003: Response Generation
**Description**: Creating natural responses for users
- **Requirements**:
  - Professional pharmaceutical language
  - Hiding technical details
  - Contextual suggestions for next queries
  - Information about applied filters

### F-CB-004: Error Handling
**Description**: Elegant handling of errors and unclear queries
- **Requirements**:
  - `unclear` classification for ambiguous queries
  - Helpful suggestions for users
  - Graceful degradation on system errors
  - Information about system limitations

### F-CB-005: Default Suggestions
**Description**: List of example queries for users
- **Requirements**:
  - 7 example queries of different types
  - Updates based on available data
  - Clickable links in interface
  - Variety of query types

---

## 🤖 Functional Requirements - Agents

### F-AG-001: Orchestrator Agent
**Description**: Main coordinator of processing flow
- **Requirements**:
  - Coordination between SQL Agent and Visualization Agent
  - Data flow management
  - Final response formatting
  - Error handling and fallback scenarios

### F-AG-002: SQL Agent
**Description**: SQL query generation and optimization
- **Requirements**:
  - Natural language to SQL conversion
  - Query type classification
  - Automatic time filters
  - Query performance optimization
  - CAPA status handling (open/closed)

### F-AG-003: Dynamic Visualization Agent
**Description**: Automatic chart configuration generation
- **Requirements**:
  - Data structure analysis
  - Automatic chart type selection
  - Axis and label configuration
  - Support for all data types without hardcoded lists

### F-AG-004: Semantic Model Integration
**Description**: Integration with semantic model
- **Requirements**:
  - Technical to business name mapping
  - Available column validation
  - Filter and attribute configuration
  - Hot-reload configuration

---

## 🔌 API Endpoints and Data Contracts

### API Overview

LUMINA API is built on FastAPI and provides RESTful endpoints for communication between frontend and backend. The system exposes a clean, well-documented REST API with comprehensive data contracts.

**Base URL**: `http://localhost:8001`
**Content-Type**: `application/json`
**Documentation**: Available via Swagger UI and ReDoc

> **📖 Complete API Reference**: For detailed endpoint specifications, request/response schemas, examples, and integration guides, see [LUMINA_API_DOCUMENTATION.md](./LUMINA_API_DOCUMENTATION.md)

---

### Endpoint Summary

#### 1. Dashboard Endpoints
- **`GET /`** - Main dashboard page (application entry point)
- **`GET /dashboard`** - Alternative dashboard URL
- **`GET /dashboard.html`** - Direct HTML file access

#### 2. Chat API (Core Functionality)
- **`POST /chat`** - Main AI Assistant endpoint
  - Handles all query types: meta-information, transactional, visualization, insights
  - Returns formatted responses with data and chart configurations
  - Supports natural language processing in Polish and English

#### 3. System Information
- **`GET /api`** - Basic API information and status
- **`GET /health`** - Comprehensive system health check
- **`GET /config`** - System configuration (non-sensitive data)
- **`GET /chat/context-summary`** - Conversation context status

#### 4. Interactive Documentation
- **`GET /docs`** - Swagger UI (interactive API documentation)
- **`GET /redoc`** - ReDoc (alternative API documentation)

---

### Key Data Models

#### ChatMessage (Request)
```json
{
  "message": "string",           // User query in natural language
  "conversation_id": "string"    // Optional conversation ID
}
```

#### ChatResponse (Response)
```json
{
  "response": "string",          // Natural language response
  "data": [...],                 // Tabular data (if applicable)
  "chart_config": {...},         // Chart configuration (if applicable)
  "suggestions": [...],          // Next query suggestions
  "query_type": "string",        // Classification result
  "show_in_right_panel": boolean // UI panel control
}
```

---

### Query Types and Responses

| Query Type | Purpose | Response Content | Panel Display |
|------------|---------|------------------|---------------|
| `meta_information` | System/data information | Text response + suggestions | Left only |
| `transactional` | Data tables/lists | Text + data table | Both panels |
| `visualization` | Charts/trends | Text + chart config | Both panels |
| `insights` | Analysis/recommendations | Text + data + analysis | Both panels |
| `unclear` | Error/ambiguous queries | Help text + suggestions | Left only |

---

### Chart Types Supported

- **Line Charts**: Time series, trends, continuous data
- **Bar Charts**: Category comparisons, discrete data
- **Pie Charts**: Percentage distributions, parts of whole

---

### Performance & Security

#### Performance Targets
- **Response Time**: < 5 seconds average
- **Database Queries**: < 2 seconds
- **AI Processing**: < 3 seconds
- **Chart Generation**: < 500ms

#### Security Features
- SQL injection protection via parametrized queries
- Input validation and sanitization
- Rate limiting (60 requests/minute in development)
- CORS configuration for cross-origin requests
- Audit trail for compliance

---

### Error Handling

The API provides comprehensive error handling with:
- Standard HTTP status codes (200, 422, 500, 503)
- Graceful degradation for system errors
- User-friendly error messages
- Helpful suggestions for unclear queries

---

**For complete API specifications, detailed examples, and integration guides, refer to [LUMINA_API_DOCUMENTATION.md](./LUMINA_API_DOCUMENTATION.md)**

---

## 🔒 Non-Functional Requirements

### NF-001: Security
**Description**: Data and system protection
- **Requirements**:
  - Hide technical column names from users
  - Parametrized SQL queries (SQL injection protection)
  - Validate all user inputs
  - Connection encryption (HTTPS/TLS)
  - Audit trail for regulatory compliance

### NF-002: Data Privacy
**Description**: Sensitive information protection
- **Requirements**:
  - No sensitive data logging
  - Personal data masking in logs
  - Database access control
  - GMP and FDA 21 CFR compliance

### NF-003: Performance
**Description**: System performance optimization
- **Requirements**:
  - Response time < 5 seconds for standard queries
  - SQL query optimization
  - Asynchronous processing
  - Semantic configuration caching

### NF-004: Scalability
**Description**: System scaling capability
- **Requirements**:
  - Stateless architecture
  - Snowflake database for enterprise-scale
  - Load balancing capability
  - Horizontal scaling capability

### NF-005: Reliability
**Description**: System stability and availability
- **Requirements**:
  - Graceful error handling
  - OpenAI to OLLAMA fallback
  - Health check endpoints
  - Comprehensive logging

### NF-006: Usability
**Description**: System ease of use
- **Requirements**:
  - Intuitive user interface
  - Natural responses in business language
  - Helpful suggestions and examples
  - Responsive design

---

## ⚙️ System Requirements

### S-001: System Layers
**Description**: System layered architecture
- **Layers**:
  1. **Presentation Layer**: Frontend (HTML/CSS/JS)
  2. **API Layer**: FastAPI endpoints
  3. **Business Logic Layer**: AI Agents
  4. **Data Access Layer**: Database connections
  5. **Data Layer**: Snowflake database

### S-002: LLM Models
**Description**: Language model requirements
- **Primary**: OpenAI GPT-4o-mini
  - High-quality natural language processing
  - Fast response times
  - Stable API
- **Fallback**: OLLAMA (llama3.2:latest)
  - Local deployment capability
  - Offline functionality
  - Privacy compliance

### S-003: Database
**Description**: Database requirements
- **Snowflake Database**:
  - Enterprise-grade scalability
  - 3-tier architecture support
  - SQL compliance
  - High availability
- **Structure**:
  - 9,921 deviation records
  - 6,941 CAPA records
  - 154 columns in full schema
  - Multi-year historical data

### S-004: Semantic Model
**Description**: Semantic model requirements
- **YAML-based Configuration**:
  - `complete_schema_structure.yaml`: Database structure
  - `pharmaceutical_domain.yaml`: Domain knowledge
  - `business_rules.yaml`: Business rules
  - `semantic_mappings.yaml`: Integration mappings
- **Features**:
  - Hot-reload capability
  - Cross-validation between files
  - Environment-specific overrides

### S-005: Runtime Environment
**Description**: Runtime environment requirements
- **Python**: 3.8+
- **Dependencies**: requirements.txt
- **Virtual Environment**: Dependency isolation
- **Environment Variables**: .env configuration
- **Startup Scripts**: start.bat/start.sh

---

## 🏗️ System Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API Layer     │    │  Business Logic │
│                 │    │                 │    │                 │
│ • Dashboard     │◄──►│ • FastAPI       │◄──►│ • Orchestrator  │
│ • Chat Popup    │    │ • CORS          │    │ • SQL Agent     │
│ • Chart.js      │    │ • Pydantic      │    │ • Viz Agent     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                       ┌─────────────────┐             │
                       │   AI Services   │◄────────────┘
                       │                 │
                       │ • OpenAI GPT-4  │
                       │ • OLLAMA        │
                       └─────────────────┘
                                │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Semantic Model  │    │  Data Access    │    │   Data Layer    │
│                 │    │                 │    │                 │
│ • YAML Config   │◄──►│ • Layered DB    │◄──►│ • Snowflake     │
│ • Mappings      │    │ • Query Opt     │    │ • 3-tier Arch   │
│ • Validation    │    │ • Async Exec    │    │ • 9,921 records │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Query Processing Flow

```
User Query
    │
    ▼
┌─────────────────┐
│ Orchestrator    │
│ Agent           │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐    ┌─────────────────┐
│ SQL Agent       │    │ Semantic Model  │
│ • Classify      │◄──►│ • Map Terms     │
│ • Generate SQL  │    │ • Validate      │
│ • Add Filters   │    │ • Configure     │
└─────────┬───────┘    └─────────────────┘
          │
          ▼
┌─────────────────┐
│ Database        │
│ • Execute SQL   │
│ • Return Data   │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Visualization   │
│ Agent           │
│ • Analyze Data  │
│ • Create Config │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│ Response        │
│ Formatter       │
│ • Format Data   │
│ • Generate Text │
└─────────┬───────┘
          │
          ▼
    User Response
```
---

## 📦 Module Structure

### Backend Modules

#### 1. Agents (`backend/agents/`)
- **`orchestrator_agent.py`**: Main coordinator
  - Processing flow management
  - Agent coordination
  - Final response formatting
  
- **`sql_agent.py`**: SQL Agent
  - Query classification (4 types)
  - SQL query generation
  - Business term mapping
  - Time and status filters
  
- **`dynamic_visualization_agent.py`**: Visualization Agent
  - Data structure analysis
  - Automatic chart type selection
  - Chart configuration

#### 2. AI Services (`backend/ai/`)
- **`llm_service.py`**: LLM Services
  - OpenAI GPT-4 integration
  - OLLAMA fallback
  - Token management
  - Error handling

#### 3. API Layer (`backend/api/`)
- **`main.py`**: FastAPI application
  - REST endpoints
  - Request/Response models
  - CORS configuration
  - Error handling

#### 4. Configuration (`backend/config/`)
- **`settings.py`**: System configuration
  - Environment variables
  - Database settings
  - AI service configuration
  - Reference date management

#### 5. Database (`backend/database/`)
- **`layered_connection.py`**: Database connection
  - Snowflake connection
  - Query execution
  - Connection pooling
  - Error handling

#### 6. Semantic Model (`backend/semantic/`)
- **`unified_semantic_model.py`**: Semantic model
  - YAML configuration loading
  - Cross-validation
  - Hot-reload capability
  - Environment overrides

#### 7. Utilities (`backend/utils/`)
- **`response_formatter.py`**: Response formatting
  - Data formatting
  - Column mapping
  - Natural language responses
  - Default suggestions

- **`data_analyzer.py`**: Data analysis
  - Statistical analysis
  - Data insights
  - Pattern recognition

- **`insights_generator.py`**: Insight generation
  - Business insights
  - Recommendations
  - Trend analysis

- **`query_optimizer.py`**: Query optimization
  - SQL optimization
  - Async execution
  - Performance monitoring

### Frontend Modules

#### 1. React Application (`frontend/src/`)
- **`App.js`**: Main application component
  - State management for chat interface
  - Dashboard and chat integration
  - React Router ready

- **`components/Dashboard.js`**: Landing page component
  - Modern gradient design with TailwindCSS
  - Responsive layout
  - Chat activation button

- **`components/ChatInterface.js`**: Main chat interface
  - Two-panel layout management
  - Message state management
  - API integration for chat functionality

- **`components/ChatMessages.js`**: Message display component
  - Message formatting and rendering
  - Example query handling
  - Structured response display

- **`components/ChatInput.js`**: Input component
  - Message input with validation
  - Loading states
  - Keyboard shortcuts

- **`components/RightPanel.js`**: Data display panel
  - Chart and table coordination
  - Panel visibility management
  - Responsive data presentation

- **`components/DataTable.js`**: Table component
  - Responsive table with horizontal scrolling
  - Smart column detection
  - Data formatting and truncation

- **`components/ChartComponent.js`**: Chart visualization
  - Recharts integration (Bar, Line, Pie)
  - Interactive tooltips and legends
  - Responsive chart sizing

#### 2. Build System (`frontend/`)
- **`package.json`**: Dependencies and scripts
  - React 18, TailwindCSS, Recharts
  - Build and development scripts
  - Proxy configuration for API

- **`tailwind.config.js`**: TailwindCSS configuration
  - Custom color palette
  - Animation utilities
  - Responsive breakpoints

- **`build/`**: Production build output
  - Optimized static files
  - Served by FastAPI backend

---

## 📁 Folder Structure

```
lumina-chatbot/
├── 📁 backend/                          # Backend Python
│   ├── 📁 agents/                       # AI Agents
│   │   ├── 🐍 orchestrator_agent.py     # Main coordinator
│   │   ├── 🐍 sql_agent.py              # SQL Agent
│   │   └── 🐍 dynamic_visualization_agent.py # Visualization Agent
│   ├── 📁 ai/                           # AI Services
│   │   └── 🐍 llm_service.py            # OpenAI/OLLAMA service
│   ├── 📁 api/                          # API Layer
│   │   └── 🐍 main.py                   # FastAPI endpoints
│   ├── 📁 config/                       # Configuration
│   │   └── 🐍 settings.py               # System settings
│   ├── 📁 database/                     # Data access
│   │   └── 🐍 layered_connection.py     # Snowflake connection
│   ├── 📁 semantic/                     # Semantic model
│   │   ├── 📁 config/                   # YAML configurations
│   │   │   ├── 📄 complete_schema_structure.yaml # Database schema
│   │   │   ├── 📄 pharmaceutical_domain.yaml     # Domain knowledge
│   │   │   ├── 📄 business_rules.yaml            # Business rules
│   │   │   └── 📄 semantic_mappings.yaml         # Mappings
│   │   └── 🐍 unified_semantic_model.py # Main model
│   └── 📁 utils/                        # Utilities
│       ├── 🐍 response_formatter.py     # Response formatting
│       ├── 🐍 data_analyzer.py          # Data analysis
│       ├── 🐍 insights_generator.py     # Insight generation
│       └── 🐍 query_optimizer.py        # Query optimization
├── 📁 frontend/                         # React Frontend
│   ├── 📁 public/                          # Public assets
│   │   └── 🌐 index.html                   # HTML template
│   ├── 📁 src/                             # React source code
│   │   ├── 📁 components/                  # React components
│   │   │   ├── ⚛️ Dashboard.js             # Landing page component
│   │   │   ├── ⚛️ ChatInterface.js         # Main chat interface
│   │   │   ├── ⚛️ ChatMessages.js          # Message display
│   │   │   ├── ⚛️ ChatInput.js             # Input component
│   │   │   ├── ⚛️ RightPanel.js            # Data display panel
│   │   │   ├── ⚛️ DataTable.js             # Table component
│   │   │   └── ⚛️ ChartComponent.js        # Chart visualization
│   │   ├── ⚛️ App.js                       # Main app component
│   │   ├── ⚛️ index.js                     # React entry point
│   │   └── 🎨 index.css                    # TailwindCSS styles
│   ├── 📁 build/                           # Production build (generated)
│   ├── 📦 package.json                     # Dependencies & scripts
│   ├── ⚙️ tailwind.config.js               # TailwindCSS config
│   ├── ⚙️ postcss.config.js                # PostCSS config
│   └── 🌐 dashboard.html                   # Legacy fallback
├── 📁 docs/                             # Documentation
├── 📁 tests/                            # Tests
│   ├── 🧪 comprehensive_test_suite.py   # Complete tests
│   ├── 🧪 quick_system_test.py          # Quick tests
│   └── 🧪 test_*.py                     # Unit tests
├── 📁 venv/                             # Virtual environment
├── ⚙️ .env                              # Environment configuration
├── ⚙️ .env.example                      # Configuration example
├── 📄 requirements.txt                  # Python dependencies
├── 🐍 run.py                            # Application launcher
├── 🪟 start.bat                         # Startup script (Windows)
├── 🐧 start.sh                          # Startup script (Linux/macOS)
├── 📖 README.md                         # Basic documentation
└── 📖 LUMINA_TECHNICAL_DOCUMENTATION.md # Technical documentation
```

### Detailed Folder Descriptions

#### `/backend/agents/`
Intelligent AI agents responsible for query processing:
- **Orchestrator**: Coordinates flow between agents
- **SQL Agent**: Converts natural language to SQL
- **Visualization Agent**: Creates chart configurations

#### `/backend/semantic/config/`
Semantic model configurations in YAML format:
- **Schema Structure**: 154 database columns
- **Domain Knowledge**: Pharmaceutical terminology
- **Business Rules**: Business rules and KPIs
- **Mappings**: Layer-to-layer mappings

#### `/backend/utils/`
Supporting utilities:
- **Response Formatter**: Data formatting for frontend
- **Data Analyzer**: Statistical data analysis
- **Query Optimizer**: SQL performance optimization

#### `/tests/`
Comprehensive system tests:
- **System Tests**: End-to-end tests
- **Unit Tests**: Module unit tests
- **Integration Tests**: Integration tests
---

## 🧠 Semantic Model

### Model Architecture

LUMINA semantic model consists of 4 main configuration files:

#### 1. `complete_schema_structure.yaml`
**Purpose**: Database structure definition
```yaml
database_info:
  name: "DEVIATIONS_DEV"
  total_tables: 9
  total_columns: 154

tables:
  DEVIATION_AGGREGATION_DATA:
    type: "BASE TABLE"
    description: "Main deviation data"
    columns: 35
    primary_table: true

column_definitions:
  PR_ID:
    business_name: "Deviation ID"
    data_type: "VARCHAR"
    description: "Unique deviation identifier"
```

#### 2. `pharmaceutical_domain.yaml`
**Purpose**: Pharmaceutical domain knowledge
```yaml
terminology:
  gmp_terms:
    - "Good Manufacturing Practice"
    - "Quality Control"
    - "Validation"
  
risk_classifications:
  - "Critical"
  - "Major" 
  - "Minor"

compliance_frameworks:
  - "FDA 21 CFR"
  - "ICH Q9"
  - "EU GMP"
```

#### 3. `business_rules.yaml`
**Purpose**: Business rules and KPIs
```yaml
kpis:
  capa_effectiveness:
    threshold_high: 0.8
    threshold_low: 0.3
    
time_filters:
  default_table_months: 3
  default_trends_months: 24
  
status_mappings:
  open_capa: "CAPA_CLOSED_DT IS NULL"
  closed_capa: "CAPA_CLOSED_DT IS NOT NULL"
```

#### 4. `semantic_mappings.yaml`
**Purpose**: Layer-to-layer mappings
```yaml
column_mappings:
  technical_to_business:
    PR_ID: "Deviation ID"
    CAPA_EFFECTIVENESS_SCORE: "Effectiveness Score"
    
query_patterns:
  high_risk: "FINAL_RISK_CLASSIFICATION = 'Critical'"
  recent: "last 3 months"
```

### Model Features

#### Hot-Reload Configuration
- Automatic reloading of YAML file changes
- No system restart required
- Real-time configuration validation

#### Cross-Validation
- Consistency checking between files
- Column reference validation
- Missing mapping warnings

#### Environment Overrides
- Different configurations for dev/test/prod
- Base setting override capability
- Flexible deployment configuration

---

## 🗄️ Database

### Snowflake Database Architecture

#### 3-tier Structure
```
┌─────────────────────────────────────────┐
│           PUBLISH LAYER                 │
│  ┌─────────────────────────────────────┐│
│  │     Business Views                  ││
│  │  • VW_DEVIATION_AGGREGATION_DATA    ││
│  │  • VW_CAPA_EFFECTIVENESS_SUMMARY    ││
│  │  • VW_DEVIATION_TRENDS_MONTHLY      ││
│  └─────────────────────────────────────┘│
└─────────────────────────────────────────┘
```

#### Main Tables

##### DEVIATION_AGGREGATION_DATA (9,921 records)
**Description**: Main deviation table with full production context
- **Columns**: 35 fields
- **Key Fields**:
  - `PR_ID`: Unique deviation identifier
  - `SITE_NAME`: Production facility name
  - `PRODUCT_NAME`: Product name
  - `FINAL_RISK_CLASSIFICATION`: Risk classification
  - `DEVIATION_STATUS`: Deviation status
  - `ROOT_CAUSE_CATEGORY`: Root cause category

##### CAPA_AGGREGATION_DATA (6,941 records)
**Description**: CAPA data with effectiveness assessment
- **Columns**: 28 fields
- **Key Fields**:
  - `CAPA_ID`: Unique CAPA identifier
  - `PR_ID`: Deviation link
  - `CAPA_EFFECTIVENESS_SCORE`: Effectiveness score (0-1)
  - `CAPA_CLOSED_DT`: Closure date (NULL = open)
  - `CAPA_TYPE`: Action type (Corrective/Preventive)

#### Connection Configuration
```python
SNOWFLAKE_ACCOUNT = "ghbixel-jyb61542"
SNOWFLAKE_DATABASE = "DEVIATIONS_DEV"
SNOWFLAKE_SCHEMA = "PUBLISH_LAYER"
SNOWFLAKE_WAREHOUSE = "DEVIATIONS_DEV_WH"
```

---

## ⚙️ Configuration

### .env File

#### Snowflake Database (Required)
```env
SNOWFLAKE_ACCOUNT=ghbixel-jyb61542
SNOWFLAKE_USER=DEVIATIONS_DEV
SNOWFLAKE_PASSWORD=Deviations@12345678
SNOWFLAKE_DATABASE=DEVIATIONS_DEV
SNOWFLAKE_SCHEMA=PUBLISH_LAYER
SNOWFLAKE_WAREHOUSE=DEVIATIONS_DEV_WH
```

#### OpenAI Configuration (Recommended)
```env
USE_OPENAI=true
OPENAI_API_KEY=sk-your-actual-openai-key-here
OPENAI_MODEL=gpt-4o-mini
MAX_TOKENS=2000
```

#### OLLAMA Fallback
```env
USE_OPENAI=false
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:latest
```

#### System Configuration
```env
# API Settings
API_HOST=0.0.0.0
API_PORT=8001
DEBUG=false

# Time Configuration
DASHBOARD_REFERENCE_DATE=2025-09-30
DEFAULT_TRENDS_MONTHS_BACK=24
DEFAULT_TABLE_MONTHS_BACK=3

# Logging
LOG_LEVEL=INFO
LOG_FILE=lumina.log
```

---

## 🧪 Testing

### Test Structure

#### 1. Comprehensive Test Suite
**File**: `tests/comprehensive_test_suite.py`
- **Purpose**: Complete system tests
- **Scope**: 29 tests of all components
- **Result**: 89.7% success rate (26/29 passed)

#### 2. Quick System Test
**File**: `tests/quick_system_test.py`
- **Purpose**: Quick system validation
- **Scope**: Basic functionality
- **Time**: < 30 seconds

#### 3. Unit Tests
**Files**: `tests/test_*.py`
- **Purpose**: Module unit tests
- **Scope**: Individual components
- **Coverage**: > 80%

### Running Tests

#### All Tests
```bash
python tests/comprehensive_test_suite.py
```

#### Quick Tests
```bash
python tests/quick_system_test.py
```

#### Specific Tests
```bash
python -m pytest tests/test_sql_agent.py -v
```

---

## 🚀 Deployment

### Environment Requirements

#### System Requirements
- **OS**: Windows 10+, Linux (Ubuntu 18+), macOS 10.15+
- **Python**: 3.8+
- **Memory**: 4GB RAM minimum, 8GB recommended
- **Storage**: 2GB free space
- **Network**: Internet access for OpenAI API

#### Local Development
```bash
# Clone repository
git clone <repository-url>
cd lumina-chatbot

# One-step setup
./start.sh  # Linux/macOS
start.bat   # Windows
```

### Production Configuration

#### Environment Variables
```env
# Production Settings
DEBUG=false
LOG_LEVEL=WARNING
API_HOST=0.0.0.0
API_PORT=8001

# Security
CORS_ORIGINS=["https://yourdomain.com"]
HTTPS_ONLY=true

# Database
SNOWFLAKE_ACCOUNT=<production-account>
SNOWFLAKE_USER=<production-user>
SNOWFLAKE_PASSWORD=<secure-password>

# AI Service
OPENAI_API_KEY=<production-key>
```

---

## 📊 Metrics and Monitoring

### Key Performance Indicators

#### System Performance
- **Response Time**: < 5 seconds (target)
- **Query Success Rate**: > 95%
- **Database Connection**: < 2 seconds
- **AI Service Response**: < 3 seconds

#### Business Metrics
- **Query Classification Accuracy**: > 90%
- **User Satisfaction**: Measured via feedback
- **Data Coverage**: 9,921 deviation records
- **System Availability**: > 99%

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Database Connection Failed
**Symptoms**: "Snowflake connection failed"
**Solutions**:
- Verify credentials in .env
- Check network connectivity
- Ensure warehouse is running
- Validate account identifier format

#### 2. OpenAI API Errors
**Symptoms**: "OpenAI API key invalid"
**Solutions**:
- Check API key in .env
- Verify sufficient credits
- System will fallback to OLLAMA
- Check rate limits

#### 3. Port 8001 Already in Use
**Symptoms**: "Address already in use"
**Solutions**:
```bash
# Find process using port
netstat -tulpn | grep 8001

# Kill process
kill -9 <process_id>

# Or change port in .env
API_PORT=8002
```

---

## 📚 Additional Resources

### API Documentation
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

### External Documentation
- **FastAPI**: https://fastapi.tiangolo.com/
- **Snowflake**: https://docs.snowflake.com/
- **OpenAI API**: https://platform.openai.com/docs
- **Chart.js**: https://www.chartjs.org/docs/

---

## 📝 Changelog

### Version 3.0.0 (Current)
- ✅ Refactored architecture with Orchestrator Agent
- ✅ Improved SQL Agent with 4-type classification
- ✅ Dynamic Visualization Agent
- ✅ Enhanced semantic model
- ✅ Performance optimizations (51% improvement)
- ✅ Comprehensive test suite
- ✅ Updated documentation

---

**© 2024 LUMINA - Pharmaceutical Deviation Management System**
**Documentation automatically generated - Version 3.0.0**