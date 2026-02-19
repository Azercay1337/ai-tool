# OpenAI Tools Project

This project consists of a FastAPI backend and Nuxt.js frontend for testing and implementing OpenAI model tools.

## Project Structure

```
.
├── backend/           # FastAPI backend
│   ├── main.py       # Main FastAPI application
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/         # Nuxt.js frontend
│   └── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
└── README.md
```

## Setup Instructions

### Development Environment (with Hot Reload)

1. Create a `.env` file in the root directory with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4.1-mini
   OPENAI_API_KEY=
   DATABASE_STRING=
   ENVIRONMENT=ENVIRONMENT
   SYSTEM_MESSAGE=SYSTEM_MESSAGE
   PIPECONE_KEY=
   PINECONE_ENVIRONMENT=gcp-starter
   PINECONE_INDEX_NAME=questions1
   ```

2. Start the development environment:
   ```bash
   docker-compose up --build
   ```

3. Access the services:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

4. Development features:
   - Backend hot reload: Changes to Python files will automatically restart the server
   - Frontend hot reload: Changes to Vue files will automatically update the browser
   - Persistent volumes for node_modules and Python virtual environment

### Production Environment

1. Create a `.env` file in the root directory with your OpenAI API key:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

2. Build and start the production environment:
   ```bash
   docker-compose -f docker-compose.prod.yml up --build
   ```

3. Access the services:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Manual Setup (without Docker)

#### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the backend server:
   ```bash
   uvicorn main:app --reload
   ```

The backend will be available at `http://localhost:8000`

#### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:3000`

## API Documentation

Once the backend is running, you can access the API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc` # ai_agent
