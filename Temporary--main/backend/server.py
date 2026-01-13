from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import aiosqlite
import os
import logging
from pathlib import Path
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from jose import JWTError, jwt

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Database path
DB_PATH = ROOT_DIR / 'tasks.db'

# JWT Configuration
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')
ALGORITHM = 'HS256'
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 24 * 60  # 30 days

# Password hashing
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
security = HTTPBearer()

# Create the main app without a prefix
app = FastAPI()
api_router = APIRouter(prefix='/api')

# Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = ''
    completed: bool = False

class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class Task(BaseModel):
    id: int
    title: str
    description: str
    completed: bool
    created_at: str
    user_id: int

# Database initialization
async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_id INTEGER NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            )
        ''')
        await db.commit()

# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({'exp': expire})
    # Convert sub to string as required by JWT
    if 'sub' in to_encode:
        to_encode['sub'] = str(to_encode['sub'])
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get('sub')
        if user_id is None:
            raise HTTPException(status_code=401, detail='Invalid token')
        return int(user_id)
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f'Invalid token: {str(e)}')

# Auth Routes
@api_router.post('/auth/register', response_model=Token)
async def register(user: UserCreate):
    async with aiosqlite.connect(DB_PATH) as db:
        # Check if user exists
        async with db.execute('SELECT id FROM users WHERE email = ?', (user.email,)) as cursor:
            existing_user = await cursor.fetchone()
            if existing_user:
                raise HTTPException(status_code=400, detail='Email already registered')
        
        # Create user
        password_hash = hash_password(user.password)
        async with db.execute(
            'INSERT INTO users (email, password_hash, name) VALUES (?, ?, ?)',
            (user.email, password_hash, user.name)
        ) as cursor:
            user_id = cursor.lastrowid
        
        await db.commit()
        
        # Create token
        access_token = create_access_token(data={'sub': user_id})
        
        return {
            'access_token': access_token,
            'token_type': 'bearer',
            'user': {
                'id': user_id,
                'email': user.email,
                'name': user.name
            }
        }

@api_router.post('/auth/login', response_model=Token)
async def login(user: UserLogin):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            'SELECT id, email, password_hash, name FROM users WHERE email = ?',
            (user.email,)
        ) as cursor:
            user_data = await cursor.fetchone()
            
            if not user_data:
                raise HTTPException(status_code=401, detail='Invalid email or password')
            
            user_id, email, password_hash, name = user_data
            
            if not verify_password(user.password, password_hash):
                raise HTTPException(status_code=401, detail='Invalid email or password')
            
            # Create token
            access_token = create_access_token(data={'sub': user_id})
            
            return {
                'access_token': access_token,
                'token_type': 'bearer',
                'user': {
                    'id': user_id,
                    'email': email,
                    'name': name
                }
            }

# Task Routes
@api_router.post('/tasks', response_model=Task, status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate, user_id: int = Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            'INSERT INTO tasks (title, description, completed, user_id) VALUES (?, ?, ?, ?)',
            (task.title, task.description, task.completed, user_id)
        ) as cursor:
            task_id = cursor.lastrowid
        
        await db.commit()
        
        async with db.execute(
            'SELECT id, title, description, completed, created_at, user_id FROM tasks WHERE id = ?',
            (task_id,)
        ) as cursor:
            task_data = await cursor.fetchone()
            return {
                'id': task_data[0],
                'title': task_data[1],
                'description': task_data[2],
                'completed': bool(task_data[3]),
                'created_at': task_data[4],
                'user_id': task_data[5]
            }

@api_router.get('/tasks', response_model=List[Task])
async def get_tasks(user_id: int = Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            'SELECT id, title, description, completed, created_at, user_id FROM tasks WHERE user_id = ? ORDER BY created_at DESC',
            (user_id,)
        ) as cursor:
            tasks = await cursor.fetchall()
            return [
                {
                    'id': task[0],
                    'title': task[1],
                    'description': task[2],
                    'completed': bool(task[3]),
                    'created_at': task[4],
                    'user_id': task[5]
                }
                for task in tasks
            ]

@api_router.put('/tasks/{task_id}', response_model=Task)
async def update_task(task_id: int, task_update: TaskUpdate, user_id: int = Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        # Check if task exists and belongs to user
        async with db.execute(
            'SELECT id FROM tasks WHERE id = ? AND user_id = ?',
            (task_id, user_id)
        ) as cursor:
            existing_task = await cursor.fetchone()
            if not existing_task:
                raise HTTPException(status_code=404, detail='Task not found')
        
        # Build update query
        updates = []
        params = []
        
        if task_update.title is not None:
            updates.append('title = ?')
            params.append(task_update.title)
        
        if task_update.description is not None:
            updates.append('description = ?')
            params.append(task_update.description)
        
        if task_update.completed is not None:
            updates.append('completed = ?')
            params.append(task_update.completed)
        
        if updates:
            params.extend([task_id, user_id])
            query = f"UPDATE tasks SET {', '.join(updates)} WHERE id = ? AND user_id = ?"
            await db.execute(query, params)
            await db.commit()
        
        # Return updated task
        async with db.execute(
            'SELECT id, title, description, completed, created_at, user_id FROM tasks WHERE id = ?',
            (task_id,)
        ) as cursor:
            task_data = await cursor.fetchone()
            return {
                'id': task_data[0],
                'title': task_data[1],
                'description': task_data[2],
                'completed': bool(task_data[3]),
                'created_at': task_data[4],
                'user_id': task_data[5]
            }

@api_router.delete('/tasks/{task_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, user_id: int = Depends(get_current_user)):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            'DELETE FROM tasks WHERE id = ? AND user_id = ?',
            (task_id, user_id)
        ) as cursor:
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail='Task not found')
        await db.commit()

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=['*'],
    allow_headers=['*'],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event('startup')
async def startup_event():
    await init_db()
    logger.info('Database initialized')
