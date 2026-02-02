# LUMINA - AI-Powered Pharmaceutical Chatbot

**Intelligent AI chatbot for pharmaceutical deviation management that can be integrated into any dashboard or application. Features natural language processing, automatic visualizations, and GMP/FDA compliance expertise.**

## 🤖 What is LUMINA?

LUMINA is an embeddable AI chatbot that transforms how pharmaceutical teams interact with quality data:

- **Natural Language Queries**: Ask questions in plain English or Polish
- **Instant Visualizations**: Automatic charts and graphs generation
- **Pharmaceutical Expertise**: Specialized in GMP/FDA compliance and quality data
- **Easy Integration**: RESTful API for embedding in existing dashboards
- **Real-time Analysis**: Immediate insights from deviation and CAPA data

## 🚀 Quick Start (Demo Mode)

**Step 1: Build React Frontend (First time only)**

Windows:
```cmd
build-frontend.bat
```

Linux/macOS:
```bash
chmod +x build-frontend.sh
./build-frontend.sh
```

**Step 2: Start the Application**

Windows:
```cmd
start.bat
```

Linux/macOS:
```bash
chmod +x start.sh
./start.sh
```

This starts the chatbot with a modern React interface at http://localhost:8001

## 🔌 Integration into Your Dashboard

The chatbot can be easily integrated into existing applications:

### Option 1: iframe Integration
```html
<iframe src="http://your-lumina-server:8001/chat-widget" 
        width="100%" height="600px" frameborder="0">
</iframe>
```

### Option 2: API Integration
```javascript
fetch('/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: "Show high-risk deviations"})
})
.then(response => response.json())
.then(data => {
    // Handle response with data tables and charts
});
```

## 📖 Complete Documentation

For integration guides, API specifications, and system architecture:

**👉 [LUMINA_TECHNICAL_DOCUMENTATION.md](LUMINA_TECHNICAL_DOCUMENTATION.md)**
**👉 [LUMINA_API_DOCUMENTATION.md](LUMINA_API_DOCUMENTATION.md)**

## 🔧 Quick Configuration

Edit `.env` file to add your OpenAI API key for best performance:
```env
USE_OPENAI=true
OPENAI_API_KEY=sk-your-actual-openai-key-here
```

## 🆘 Need Help?

- **Installation issues**: Check troubleshooting section in main documentation
- **System health**: http://localhost:8001/health (after startup)
- **API docs**: http://localhost:8001/docs (after startup)

---

**Production-ready pharmaceutical deviation management with AI-powered natural language queries and professional dashboard.**