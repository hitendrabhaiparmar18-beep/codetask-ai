# CodeTask AI Frontend
React + Vite prototype. Run in PowerShell:
```powershell
npm install
npm run dev
```
Open the localhost URL Vite prints (usually http://localhost:5173).
The Generate button tries `POST http://127.0.0.1:8001/api/v1/tasks/generate`. If your backend route or request schema differs, adjust the fetch call in `src/App.jsx`. If unreachable, the UI clearly stays in demo mode with sample tasks.
