# Task Management Application

A full-stack task management application built with FastAPI, React, and SQLite. This application demonstrates complete CRUD operations with JWT-based authentication.

## 🚀 Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **SQLite** - Lightweight SQL database with `aiosqlite` for async operations
- **JWT (python-jose)** - Secure token-based authentication
- **Passlib + Bcrypt** - Password hashing and verification
- **Pydantic** - Data validation

### Frontend
- **React 19** - UI library
- **React Router** - Client-side routing
- **Axios** - HTTP client
- **Framer Motion** - Smooth animations
- **Shadcn/UI** - Modern UI components
- **Tailwind CSS** - Utility-first styling
- **Sonner** - Toast notifications

### Database Schema
```sql
-- Users Table
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    name TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tasks Table
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    user_id INTEGER NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);
```

## 📋 Features

### Authentication
- ✅ User Registration with email validation
- ✅ User Login with JWT token generation
- ✅ Password hashing with bcrypt
- ✅ Protected routes with JWT verification
- ✅ Token stored in localStorage
- ✅ Automatic redirect based on auth state

### Task Management (CRUD)
- ✅ **Create**: Add new tasks with title and description
- ✅ **Read**: View all user tasks in a clean list
- ✅ **Update**: Edit task details and toggle completion status
- ✅ **Delete**: Remove tasks with confirmation dialog

### UI/UX
- ✅ Minimal and clean design
- ✅ Responsive layout (mobile + desktop)
- ✅ Smooth animations with Framer Motion
- ✅ Form validation with error messages
- ✅ Toast notifications for user feedback
- ✅ Split-screen authentication page
- ✅ Protected dashboard with header
- ✅ Modal dialogs for create/edit operations

## 🛠️ Setup Instructions

### Prerequisites
- Python 3.11+
- Node.js 18+
- Yarn package manager

### Backend Setup

1. Navigate to the backend directory:
```bash
cd /app/backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. The database will be automatically initialized on first run. The SQLite database file (`tasks.db`) will be created in the backend directory.

4. Start the backend server:
```bash
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

The backend will be available at `http://localhost:8001`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd /app/frontend
```

2. Install Node.js dependencies:
```bash
yarn install
```

3. Start the development server:
```bash
yarn start
```

The frontend will be available at `http://localhost:3000`

### Environment Variables

**Backend (`/app/backend/.env`):**
```env
MONGO_URL="mongodb://localhost:27017"
DB_NAME="test_database"
CORS_ORIGINS="*"
SECRET_KEY="your-secret-key-change-in-production"
```

**Frontend (`/app/frontend/.env`):**
```env
REACT_APP_BACKEND_URL=http://localhost:8001
```

> **Note:** For production deployment, update the `REACT_APP_BACKEND_URL` to your backend API URL.

## 📖 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword",
  "name": "John Doe"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

#### Login User
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:** Same as registration

### Task Endpoints (Requires Authentication)

All task endpoints require the `Authorization: Bearer <token>` header.

#### Create Task
```http
POST /api/tasks
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Complete project",
  "description": "Finish the assessment task",
  "completed": false
}
```

#### Get All Tasks
```http
GET /api/tasks
Authorization: Bearer <token>
```

#### Update Task
```http
PUT /api/tasks/{task_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated title",
  "description": "Updated description",
  "completed": true
}
```

#### Delete Task
```http
DELETE /api/tasks/{task_id}
Authorization: Bearer <token>
```

## 🧪 Test Cases

### Manual Testing with cURL

1. **Register a new user:**
```bash
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123","name":"Test User"}'
```

2. **Login and get token:**
```bash
TOKEN=$(curl -s -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test123"}' \
  | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")
```

3. **Create a task:**
```bash
curl -X POST http://localhost:8001/api/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Task","description":"This is a test"}'
```

4. **Get all tasks:**
```bash
curl -X GET http://localhost:8001/api/tasks \
  -H "Authorization: Bearer $TOKEN"
```

5. **Update a task:**
```bash
curl -X PUT http://localhost:8001/api/tasks/1 \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'
```

6. **Delete a task:**
```bash
curl -X DELETE http://localhost:8001/api/tasks/1 \
  -H "Authorization: Bearer $TOKEN"
```

### UI Testing

1. **Authentication Flow:**
   - Navigate to `http://localhost:3000`
   - You should be redirected to `/auth` (login page)
   - Try signing up with a new email and password
   - Verify you're redirected to `/dashboard`
   - Logout and login again with the same credentials

2. **Task CRUD Operations:**
   - Click "New Task" button
   - Fill in title and description
   - Click "Create Task" to add the task
   - Verify the task appears in the list
   - Click the edit icon on a task
   - Update the title or description
   - Verify the changes are saved
   - Click the checkbox to toggle completion status
   - Click the delete icon and confirm deletion
   - Verify the task is removed from the list

3. **Validation Testing:**
   - Try creating a task without a title (should show error)
   - Try registering with an invalid email (should show error)
   - Try registering with a short password (should show error)
   - Try logging in with wrong credentials (should show error)

### Expected Behavior

✅ **Authentication:**
- Email validation on registration
- Password minimum 6 characters
- Duplicate email prevention
- JWT token generation and storage
- Protected routes redirect to login

✅ **CRUD Operations:**
- Tasks are created instantly and appear at the top
- Tasks can be edited without page refresh
- Completion toggle works immediately
- Delete requires confirmation
- All operations show success/error toasts

✅ **UI/UX:**
- Smooth animations on page transitions
- Form validation with clear error messages
- Responsive design works on mobile and desktop
- Loading states during API calls
- Clean and minimal design

## 🎯 Approach Explanation

### Architecture Decision

1. **Database Choice:** SQLite was chosen for its simplicity and zero-configuration setup, perfect for an assessment project while still demonstrating SQL skills.

2. **Authentication:** JWT-based authentication provides a stateless, secure method for protecting routes. Tokens are stored in localStorage for persistence across sessions.

3. **Async Operations:** Used `aiosqlite` for async database operations to maintain non-blocking I/O, essential for modern web applications.

4. **Component Structure:** React components are organized by pages (AuthPage, Dashboard) with reusable UI components from Shadcn/UI library.

5. **State Management:** Used React hooks (useState, useEffect) for local state management - appropriate for this application size.

### Security Considerations

- ✅ Passwords are hashed using bcrypt (never stored in plain text)
- ✅ JWT tokens have expiration time (30 days)
- ✅ Protected routes verify token on every request
- ✅ CORS is properly configured
- ✅ Input validation on both frontend and backend
- ✅ SQL injection prevention through parameterized queries
- ✅ XSS prevention through React's built-in escaping

### Code Quality

- ✅ Clean, readable code structure
- ✅ Consistent naming conventions
- ✅ Type hints in Python code
- ✅ Proper error handling
- ✅ RESTful API design
- ✅ Separation of concerns
- ✅ DRY principle followed

## 📹 Demo Video Guide

To record a demo video, follow these steps:

1. **Start Recording** (Use OBS Studio, QuickTime, or Loom)

2. **Show Authentication:**
   - Open browser to `http://localhost:3000`
   - Show the login/signup page
   - Click "Sign up" and create a new account
   - Show successful redirect to dashboard

3. **Demonstrate CRUD Operations:**
   - Click "New Task" button
   - Create a task with title "Complete Assessment"
   - Show the task appearing in the list
   - Create 2-3 more tasks
   - Click edit on a task, modify it, and save
   - Toggle completion status on a task
   - Delete a task and confirm

4. **Show Code Structure:**
   - Briefly show the project folder structure
   - Open `backend/server.py` to show backend code
   - Open `frontend/src/pages/Dashboard.jsx` to show frontend code

5. **End Recording** (Total time: 3-5 minutes)

## 🚀 Deployment Considerations

For production deployment:

1. **Backend:**
   - Set a strong `SECRET_KEY` environment variable
   - Use PostgreSQL or MySQL instead of SQLite for better concurrency
   - Enable HTTPS
   - Set appropriate CORS_ORIGINS
   - Add rate limiting
   - Configure proper logging

2. **Frontend:**
   - Update `REACT_APP_BACKEND_URL` to production API URL
   - Build for production: `yarn build`
   - Serve static files through a CDN
   - Enable compression

3. **Database:**
   - Regular backups
   - Set up proper indexes
   - Implement connection pooling

## 📝 Project Structure

```
/app/
├── backend/
│   ├── server.py           # Main FastAPI application
│   ├── requirements.txt    # Python dependencies
│   ├── .env               # Environment variables
│   └── tasks.db           # SQLite database (auto-generated)
│
├── frontend/
│   ├── src/
│   │   ├── App.js         # Main React component with routing
│   │   ├── App.css        # App styles
│   │   ├── index.css      # Global styles and fonts
│   │   ├── pages/
│   │   │   ├── AuthPage.jsx     # Login/Signup page
│   │   │   └── Dashboard.jsx    # Task management page
│   │   ├── components/
│   │   │   └── ui/              # Shadcn UI components
│   │   └── utils/
│   │       └── auth.js          # Auth helper functions
│   ├── package.json       # Node dependencies
│   └── .env              # Environment variables
│
└── README.md             # This file
```

## 🎨 Design System

- **Colors:** Slate-900 (primary), Blue-600 (accent), White background
- **Typography:** Manrope (headings), Inter (body), JetBrains Mono (data)
- **Spacing:** Generous whitespace for clean look
- **Animations:** Subtle fade and scale transitions
- **Components:** Minimal design with sharp borders and clean shadows

## ✅ Checklist

- [x] Authentication (login/signup)
- [x] Email and password validation
- [x] JWT token management
- [x] Create tasks
- [x] View all tasks
- [x] Edit tasks
- [x] Delete tasks
- [x] Toggle task completion
- [x] Responsive design
- [x] Error handling
- [x] Clean code structure
- [x] Complete README
- [x] No runtime errors
- [x] SQLite database integration
- [x] API documentation

## 🤝 Contributing

This is an assessment project. For a production version, consider:
- Adding user profile management
- Implementing task categories/tags
- Adding task due dates and reminders
- Implementing search and filtering
- Adding task priority levels
- Implementing data export functionality
- Adding unit and integration tests

## 📄 License

This project is created as part of a technical assessment.

---

**Built with ❤️ using FastAPI, React, and SQLite**
