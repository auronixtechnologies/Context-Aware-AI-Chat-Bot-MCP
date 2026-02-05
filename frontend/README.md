# Context-Aware Multi-Agent Academic Assistant Frontend

React-based frontend for the MCP Academic Assistant. Built with Vite, React Router, and Tailwind CSS.

## Installation

```bash
cd frontend
npm install
```

## Development

```bash
npm run dev
```

Application will start at `http://localhost:5173`

## Build

```bash
npm run build
```

## Environment Variables

Create a `.env` file based on `.env.example`:

```
VITE_API_URL=http://localhost:8000/api/v1
VITE_APP_NAME=MCP Academic Assistant
```

## Features

- **Dashboard**: View system status and available agents
- **Chat Interface**: Interact with AI agents
- **Query History**: View and rate previous queries
- **Responsive Design**: Mobile-friendly UI
- **Real-time Updates**: Live conversation updates

## Project Structure

```
src/
├── pages/           # Page components
├── services/        # API service
├── App.jsx         # Main app component
├── App.css         # Styles
└── main.jsx        # Entry point
```
