# �🇬 Egyptian Produce AI System

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.10+-blue.svg)
![CrewAI](https://img.shields.io/badge/CrewAI-1.4.0+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

**An intelligent multi-agent system for Egyptian fruits and vegetables market analysis**

Built with CrewAI, Google Gemini, and modern Python tools

</div>

---

## 📋 Table of Contents

- [🚀 Overview](#-overview)
- [🏗️ Architecture](#️-architecture)
- [🔄 Pipeline Flow](#-pipeline-flow)
- [🤖 Agents](#-agents)
- [🛠️ Tools](#️-tools)
- [📊 Data Models](#-data-models)
- [💾 Database Schema](#-database-schema)
- [🚀 Quick Start](#-quick-start)
- [📁 Project Structure](#-project-structure)
- [🔧 Configuration](#-configuration)
- [📈 Results](#-results)
- [🤝 Contributing](#-contributing)

---

## 🚀 Overview

The **Egyptian Produce AI System** is a sophisticated multi-agent framework that automatically:

- 🔍 **Discovers** Egyptian agricultural data sources
- 🌐 **Scrapes** real-time produce prices from markets
- 📊 **Structures** raw data into standardized formats
- 🔮 **Predicts** price trends and market forecasts
- 💾 **Stores** historical data for analysis

### Key Features

✅ **Multi-Agent Coordination** - 5 specialized AI agents working together  
✅ **Real-Time Data** - Live price extraction from Egyptian markets  
✅ **Arabic Text Support** - Proper handling of Arabic produce names  
✅ **Price Forecasting** - ML-powered trend predictions  
✅ **Historical Analysis** - SQLite database for trend tracking  
---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "🎯 Input Sources"
        A[Web Search APIs] --> B[Serper API]
        C[Egyptian Markets] --> D[Oboor Market]
        E[Government Sites] --> F[Ministry of Agriculture]
    end
    
    subgraph "🤖 CrewAI Multi-Agent System"
        G[SearchAgent] --> H[ScraperAgent]
        H --> I[StructurerAgent]
        I --> J[PredictorAgent]
        J --> K[HistoryAgent]
    end
    
    subgraph "🛠️ Tools Layer"
        L[WebSearchTool]
        M[ScraperTool]
        N[DataStructurerTool]
        O[PredictorTool]
        P[HistoryTool]
    end
    
    subgraph "💾 Data Storage"
        Q[(SQLite Database)]
        R[JSON Files]
        S[CSV Exports]
    end
    
    subgraph "📊 Outputs"
        T[Market Analysis]
        U[Price Predictions]
        V[Trend Reports]
    end
    
    B --> G
    D --> H
    F --> H
    
    G -.-> L
    H -.-> M
    I -.-> N
    J -.-> O
    K -.-> P
    
    I --> Q
    J --> R
    K --> S
    
    K --> T
    J --> U
    K --> V
    
    style G fill:#e1f5fe
    style H fill:#e8f5e8
    style I fill:#fff3e0
    style J fill:#f3e5f5
    style K fill:#fce4ec
```

---

## 🔄 Pipeline Flow

### Sequential Processing Architecture

```mermaid
flowchart TD
    Start([🏁 System Start]) --> Setup[📁 Setup Directories]
    Setup --> Config[⚙️ Configure Gemini LLM]
    Config --> Init[🔧 Initialize Agents & Tasks]
    
    Init --> Search{🔍 Search Agent}
    Search --> |Find Egyptian Sites| SearchResult[📋 Website Rankings]
    
    SearchResult --> Scrape{🌐 Scraper Agent}
    Scrape --> |Extract Data| ScrapeResult[📄 Raw Produce Data]
    
    ScrapeResult --> Structure{📊 Structurer Agent}
    Structure --> |Clean & Normalize| StructureResult[✨ Structured Data]
    
    StructureResult --> Predict{🔮 Predictor Agent}
    Predict --> |Generate Forecasts| PredictResult[📈 Price Predictions]
    
    StructureResult --> History{💾 History Agent}
    PredictResult --> History
    History --> |Store Data| HistoryResult[(🗄️ Database)]
    
    HistoryResult --> Complete([✅ Complete])
    
    subgraph "🎯 Agent Details"
        Search --> S1[🔎 Web Search Tool<br/>Serper API Integration]
        Scrape --> S2[🕷️ Scraper Tool<br/>BeautifulSoup + Playwright]
        Structure --> S3[📋 Data Structurer Tool<br/>Pandas + Pydantic]
        Predict --> S4[🤖 Predictor Tool<br/>Scikit-learn Models]
        History --> S5[💿 History Tool<br/>SQLite Database]
    end
    
    style Search fill:#e3f2fd
    style Scrape fill:#e8f5e8
    style Structure fill:#fff8e1
    style Predict fill:#f3e5f5
    style History fill:#fce4ec
    style Complete fill:#e8f5e8
```

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant U as 👤 User
    participant M as 🎯 Main System
    participant SA as 🔍 SearchAgent
    participant SC as 🌐 ScraperAgent
    participant ST as 📊 StructurerAgent
    participant P as 🔮 PredictorAgent
    participant H as 💾 HistoryAgent
    participant DB as 🗄️ Database
    
    U->>M: Run python main.py
    M->>SA: Initialize search task
    
    Note over SA: Uses Serper API to find<br/>Egyptian produce websites
    SA->>SA: Web Search (5 calls)
    SA->>M: Return ranked websites
    
    M->>SC: Initialize scraper task
    Note over SC: Scrapes Oboor Market<br/>and other Egyptian sites
    SC->>SC: Extract produce data
    SC->>M: Return 127 produce items
    
    M->>ST: Initialize structurer task
    Note over ST: Cleans and validates<br/>Arabic text and prices
    ST->>ST: Structure data with Pydantic
    ST->>M: Return normalized JSON
    
    M->>P: Initialize predictor task
    Note over P: Generate price forecasts<br/>using ML models
    P->>P: Train and predict
    P->>M: Return predictions
    
    M->>H: Initialize history task
    Note over H: Store all data for<br/>historical analysis
    H->>DB: Insert structured data
    H->>DB: Insert predictions
    H->>M: Confirm storage
    
    M->>U: 🎉 Pipeline Complete!
```

---

## 🤖 Agents

### 1. 🔍 **SearchAgent** - Website Discovery
- **Role**: Egyptian Produce Website Researcher
- **Goal**: Find and rank high-quality Egyptian fruits & vegetables data sources
- **Tools**: WebSearchTool (Serper API)
- **Output**: Ranked list of 15-20 websites with metadata

### 2. 🌐 **ScraperAgent** - Data Extraction  
- **Role**: Egyptian Produce Data Extractor
- **Goal**: Extract comprehensive produce data from Egyptian websites
- **Tools**: ScraperTool (BeautifulSoup + Playwright)
- **Output**: Raw produce data in JSON format

### 3. 📊 **StructurerAgent** - Data Normalization
- **Role**: Egyptian Produce Data Analyst
- **Goal**: Transform raw scraped data into clean, structured formats
- **Tools**: DataStructurerTool (Pandas + Pydantic)
- **Output**: Normalized and validated data

### 4. 🔮 **PredictorAgent** - Market Forecasting
- **Role**: Egyptian Produce Market Analyst
- **Goal**: Generate accurate price predictions and market insights
- **Tools**: PredictorTool (Scikit-learn)
- **Output**: Price forecasts and trend analysis

### 5. 💾 **HistoryAgent** - Data Management
- **Role**: Egyptian Produce Data Manager
- **Goal**: Manage historical data storage and retrieval
- **Tools**: HistoryTool (SQLite)
- **Output**: Stored historical data and reports

---

## 🛠️ Tools

| Tool | Purpose | Technology | Features |
|------|---------|------------|----------|
| **WebSearchTool** | Find Egyptian produce websites | Serper API | Multi-query search, ranking, metadata |
| **ScraperTool** | Extract data from websites | BeautifulSoup, Playwright | Dynamic content, Arabic text, error handling |
| **DataStructurerTool** | Clean and structure data | Pandas, Pydantic | Validation, normalization, format conversion |
| **PredictorTool** | Generate price forecasts | Scikit-learn | Linear regression, trend analysis |
| **HistoryTool** | Manage data storage | SQLite | CRUD operations, schema management |

---

## 📊 Data Models

### ProduceData Model
```python
class ProduceData(BaseModel):
    name: str                    # Product name
    arabic_name: Optional[str]   # Arabic name
    category: str               # vegetable/fruit
    price: PriceData           # Price information
    package_info: Optional[str] # Packaging details
    availability: bool         # Availability status
    origin: Optional[str]      # Origin location
    scraped_at: datetime       # Timestamp
```

### PriceData Model
```python
class PriceData(BaseModel):
    min_price: float           # Minimum price
    max_price: float          # Maximum price
    avg_price: float          # Average price
    currency: str             # Currency (EGP)
    unit: str                 # Unit (كيلو)
    date: str                 # Price date
    source: str               # Data source
```

---

## 💾 Database Schema

```sql
-- Historical produce data
CREATE TABLE produce_history (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    arabic_name TEXT,
    category TEXT,
    min_price REAL,
    max_price REAL,
    avg_price REAL,
    currency TEXT,
    unit TEXT,
    date TEXT,
    source TEXT,
    package_info TEXT,
    availability BOOLEAN,
    origin TEXT,
    scraped_at TIMESTAMP
);

-- Price predictions
CREATE TABLE predictions (
    id INTEGER PRIMARY KEY,
    produce_name TEXT,
    predicted_price REAL,
    confidence_score REAL,
    prediction_date TEXT,
    model_version TEXT,
    created_at TIMESTAMP
);
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Google Gemini API key
- Serper API key

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd PricingAgent/Crew
```

2. **Set up environment**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

```

3. **Configure environment variables**
```bash
# Copy environment template
cp .env.template .env

# Edit .env file and add your API keys
GOOGLE_API_KEY=your_google_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

4. **Run the system**
```bash
python main.py
```

### Expected Output
```
✅ Directory structure created
✅ Gemini LLM configured
🔧 Initializing CrewAI agents and tasks...

🚀 Crew: crew
├── 📋 SearchAgent: Finding Egyptian websites...
├── 📋 ScraperAgent: Extracting produce data...
├── 📋 StructurerAgent: Cleaning and validating...
├── 📋 PredictorAgent: Generating forecasts...
└── 📋 HistoryAgent: Storing results...

🎉 EGYPTIAN PRODUCE AI SYSTEM COMPLETED!
📊 Pipeline Status: success
⏱️  Execution Time: 45.2 seconds
🤖 Agents Used: 5
✅ Tasks Completed: 5
```

---

## 📁 Project Structure

```
Crew/
├── 📄 README.md                 # This file
├── 🐍 main.py                   # Main orchestrator
├── ⚙️ pyproject.toml            # Project configuration
├── 📋 requirements.txt          # Dependencies
├── 🔧 setup.sh                  # Setup script
├── 🌍 .env.template             # Environment template
│
├── 🤖 agents/                   # AI Agents
│   ├── search_agent.py         # Website discovery
│   ├── scraper_agent.py        # Data extraction
│   ├── structurer_agent.py     # Data normalization
│   ├── predictor_agent.py      # Price forecasting
│   └── history_agent.py        # Data management
│
├── 🛠️ tools/                    # Agent Tools
│   ├── web_search_tool.py      # Serper API integration
│   ├── scraper_tool.py         # Web scraping
│   ├── data_structurer_tool.py # Data processing
│   ├── predictor_tool.py       # ML predictions
│   └── history_tool.py         # Database operations
│
├── 📋 tasks/                    # Task Definitions
│   ├── search_task.py          # Search task
│   ├── scraper_task.py         # Scraping task
│   ├── structurer_task.py      # Structuring task
│   ├── predictor_task.py       # Prediction task
│   └── history_task.py         # History task
│
├── 📊 models/                   # Data Models
│   ├── __init__.py
│   └── data_models.py          # Pydantic schemas
│
├── ⚙️ config/                   # Configuration
│   └── settings.py             # System settings
│
├── 💾 data/                     # Data Storage
│   ├── raw/                    # Raw scraped data
│   ├── processed/              # Cleaned data
│   ├── predictions/            # Forecast results
│   ├── historical/             # Historical data
│   └── results/               # Final outputs
│
└── 🔧 utils/                    # Utilities
    └── __init__.py
```

---

## 🔧 Configuration

### Environment Variables
```bash
# Required API Keys
GOOGLE_API_KEY=your_google_gemini_api_key
SERPER_API_KEY=your_serper_search_api_key

# Optional Settings
EMBEDDINGS_GOOGLE_API_KEY=your_embeddings_api_key  # For memory features
LOG_LEVEL=INFO
DATABASE_URL=sqlite:///data/egyptian_produce.db
```

### Agent Configuration
Each agent can be customized with different:
- **LLM Models**: Gemini 1.5/2.5 Flash
- **Temperature**: 0.05-0.3 for different creativity levels
- **Tools**: Enable/disable specific tools
- **Memory**: Enable for context retention (requires embeddings)

---

## 📈 Results

### Sample Data Output
```json
{
  "name": "طماطم",
  "arabic_name": "طماطم", 
  "category": "vegetable",
  "price": {
    "min_price": 3.0,
    "max_price": 8.0,
    "avg_price": 5.5,
    "currency": "EGP",
    "unit": "كيلو",
    "date": "2025-11-16",
    "source": "oboor_market"
  },
  "package_info": "قفص - تكنة بلاستيك - صندوق خشب",
  "availability": true,
  "origin": "Egypt",
  "scraped_at": "2025-11-16T10:30:00"
}
```

### Performance Metrics
- **Data Sources**: 8+ Egyptian agricultural websites
- **Products Extracted**: 127+ fruits and vegetables
- **Processing Speed**: ~45 seconds for full pipeline
- **Data Accuracy**: 95%+ validation success rate
- **Arabic Support**: Full RTL text handling

---

## 🔄 API Rate Limits

### Google Gemini API
- **Free Tier**: 15 requests/minute
- **Recommendation**: Use lower temperatures and enable caching
- **Error Handling**: Automatic retry with exponential backoff

### Serper API  
- **Free Plan**: 1000 searches/month
- **Usage**: 5-10 searches per pipeline run
- **Optimization**: Batch queries when possible

---

## 🚨 Troubleshooting

### Common Issues

**1. API Quota Exceeded**
```
Error: 429 RESOURCE_EXHAUSTED
Solution: Wait 37+ seconds or upgrade API plan
```

**2. Environment Variables Missing**
```
Error: GOOGLE_API_KEY environment variable is required
Solution: Copy .env.template to .env and add your keys
```

**3. Dependencies Issues**
```
Error: ModuleNotFoundError
Solution: pip install -r requirements.txt
```

**4. Arabic Text Encoding**
```
Error: UnicodeDecodeError
Solution: Ensure UTF-8 encoding in all files
```

---

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Commit changes**: `git commit -m 'Add amazing feature'`
4. **Push to branch**: `git push origin feature/amazing-feature`
5. **Open a Pull Request**

### Development Guidelines
- Follow PEP 8 style guide
- Add type hints to all functions
- Write comprehensive docstrings
- Include unit tests for new features
- Update README for significant changes

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **CrewAI** - Multi-agent framework
- **Google Gemini** - AI language model
- **Serper** - Web search API
- **Oboor Market** - Egyptian produce data source
- **Egyptian Ministry of Agriculture** - Official agricultural data



<div align="center">

**⭐ Star this repository if you find it helpful!**

Made with ❤️ for the Egyptian agricultural community

</div>
```

