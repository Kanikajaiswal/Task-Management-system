#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class TaskManagementAPITester:
    def __init__(self, base_url="https://userfriendly-crud.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.created_tasks = []

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def make_request(self, method, endpoint, data=None, auth_required=True):
        """Make HTTP request with proper headers"""
        url = f"{self.api_url}{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if auth_required and self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=10)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            return response
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {str(e)}")
            return None

    def test_user_registration(self):
        """Test user registration endpoint"""
        timestamp = datetime.now().strftime('%H%M%S')
        test_user = {
            "email": f"test_user_{timestamp}@example.com",
            "password": "TestPass123!",
            "name": f"Test User {timestamp}"
        }
        
        response = self.make_request('POST', '/auth/register', test_user, auth_required=False)
        
        if not response:
            return self.log_test("User Registration", False, "- Request failed")
        
        if response.status_code == 200:
            data = response.json()
            if 'access_token' in data and 'user' in data:
                self.token = data['access_token']
                self.user_id = data['user']['id']
                return self.log_test("User Registration", True, f"- Token received, User ID: {self.user_id}")
            else:
                return self.log_test("User Registration", False, "- Missing token or user in response")
        else:
            return self.log_test("User Registration", False, f"- Status: {response.status_code}, Response: {response.text}")

    def test_duplicate_registration(self):
        """Test duplicate email registration should fail"""
        if not self.token:
            return self.log_test("Duplicate Registration", False, "- No token available")
        
        # Try to register with same email
        duplicate_user = {
            "email": f"test_user_{datetime.now().strftime('%H%M%S')}@example.com",
            "password": "TestPass123!",
            "name": "Duplicate User"
        }
        
        # First registration
        response1 = self.make_request('POST', '/auth/register', duplicate_user, auth_required=False)
        if response1 and response1.status_code == 200:
            # Second registration with same email should fail
            response2 = self.make_request('POST', '/auth/register', duplicate_user, auth_required=False)
            if response2 and response2.status_code == 400:
                return self.log_test("Duplicate Registration", True, "- Correctly rejected duplicate email")
            else:
                return self.log_test("Duplicate Registration", False, f"- Expected 400, got {response2.status_code if response2 else 'None'}")
        else:
            return self.log_test("Duplicate Registration", False, "- Initial registration failed")

    def test_user_login(self):
        """Test user login with existing credentials"""
        if not self.token:
            return self.log_test("User Login", False, "- No existing user to test login")
        
        # Create a new user for login test
        timestamp = datetime.now().strftime('%H%M%S')
        login_user = {
            "email": f"login_test_{timestamp}@example.com",
            "password": "LoginTest123!",
            "name": f"Login Test {timestamp}"
        }
        
        # Register user first
        reg_response = self.make_request('POST', '/auth/register', login_user, auth_required=False)
        if not reg_response or reg_response.status_code != 200:
            return self.log_test("User Login", False, "- Failed to create test user for login")
        
        # Now test login
        login_data = {
            "email": login_user["email"],
            "password": login_user["password"]
        }
        
        response = self.make_request('POST', '/auth/login', login_data, auth_required=False)
        
        if response and response.status_code == 200:
            data = response.json()
            if 'access_token' in data and 'user' in data:
                return self.log_test("User Login", True, "- Login successful, token received")
            else:
                return self.log_test("User Login", False, "- Missing token or user in response")
        else:
            return self.log_test("User Login", False, f"- Status: {response.status_code if response else 'None'}")

    def test_invalid_login(self):
        """Test login with invalid credentials"""
        invalid_login = {
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        }
        
        response = self.make_request('POST', '/auth/login', invalid_login, auth_required=False)
        
        if response and response.status_code == 401:
            return self.log_test("Invalid Login", True, "- Correctly rejected invalid credentials")
        else:
            return self.log_test("Invalid Login", False, f"- Expected 401, got {response.status_code if response else 'None'}")

    def test_create_task(self):
        """Test creating a new task"""
        if not self.token:
            return self.log_test("Create Task", False, "- No authentication token")
        
        task_data = {
            "title": "Test Task 1",
            "description": "This is a test task description",
            "completed": False
        }
        
        response = self.make_request('POST', '/tasks', task_data)
        
        if response and response.status_code == 201:
            data = response.json()
            if 'id' in data and data['title'] == task_data['title']:
                self.created_tasks.append(data['id'])
                return self.log_test("Create Task", True, f"- Task created with ID: {data['id']}")
            else:
                return self.log_test("Create Task", False, "- Invalid response format")
        else:
            return self.log_test("Create Task", False, f"- Status: {response.status_code if response else 'None'}")

    def test_get_tasks(self):
        """Test getting all tasks for authenticated user"""
        if not self.token:
            return self.log_test("Get Tasks", False, "- No authentication token")
        
        response = self.make_request('GET', '/tasks')
        
        if response and response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                return self.log_test("Get Tasks", True, f"- Retrieved {len(data)} tasks")
            else:
                return self.log_test("Get Tasks", False, "- Response is not a list")
        else:
            return self.log_test("Get Tasks", False, f"- Status: {response.status_code if response else 'None'}")

    def test_update_task(self):
        """Test updating a task"""
        if not self.token or not self.created_tasks:
            return self.log_test("Update Task", False, "- No token or tasks available")
        
        task_id = self.created_tasks[0]
        update_data = {
            "title": "Updated Test Task",
            "description": "Updated description",
            "completed": True
        }
        
        response = self.make_request('PUT', f'/tasks/{task_id}', update_data)
        
        if response and response.status_code == 200:
            data = response.json()
            if data['title'] == update_data['title'] and data['completed'] == True:
                return self.log_test("Update Task", True, f"- Task {task_id} updated successfully")
            else:
                return self.log_test("Update Task", False, "- Task not updated correctly")
        else:
            return self.log_test("Update Task", False, f"- Status: {response.status_code if response else 'None'}")

    def test_delete_task(self):
        """Test deleting a task"""
        if not self.token:
            return self.log_test("Delete Task", False, "- No authentication token")
        
        # Create a task specifically for deletion
        task_data = {
            "title": "Task to Delete",
            "description": "This task will be deleted",
            "completed": False
        }
        
        create_response = self.make_request('POST', '/tasks', task_data)
        if not create_response or create_response.status_code != 201:
            return self.log_test("Delete Task", False, "- Failed to create task for deletion")
        
        task_id = create_response.json()['id']
        
        # Now delete the task
        response = self.make_request('DELETE', f'/tasks/{task_id}')
        
        if response and response.status_code == 204:
            return self.log_test("Delete Task", True, f"- Task {task_id} deleted successfully")
        else:
            return self.log_test("Delete Task", False, f"- Status: {response.status_code if response else 'None'}")

    def test_unauthorized_access(self):
        """Test accessing protected endpoints without token"""
        # Save current token
        original_token = self.token
        self.token = None
        
        response = self.make_request('GET', '/tasks', auth_required=False)
        
        # Restore token
        self.token = original_token
        
        if response and response.status_code == 403:
            return self.log_test("Unauthorized Access", True, "- Correctly rejected request without token")
        else:
            return self.log_test("Unauthorized Access", False, f"- Expected 403, got {response.status_code if response else 'None'}")

    def test_invalid_token(self):
        """Test accessing protected endpoints with invalid token"""
        # Save current token
        original_token = self.token
        self.token = "invalid_token_12345"
        
        response = self.make_request('GET', '/tasks')
        
        # Restore token
        self.token = original_token
        
        if response and response.status_code == 401:
            return self.log_test("Invalid Token", True, "- Correctly rejected invalid token")
        else:
            return self.log_test("Invalid Token", False, f"- Expected 401, got {response.status_code if response else 'None'}")

    def test_task_isolation(self):
        """Test that users can only access their own tasks"""
        if not self.token:
            return self.log_test("Task Isolation", False, "- No authentication token")
        
        # Create a second user
        timestamp = datetime.now().strftime('%H%M%S')
        user2_data = {
            "email": f"user2_{timestamp}@example.com",
            "password": "User2Pass123!",
            "name": f"User 2 {timestamp}"
        }
        
        reg_response = self.make_request('POST', '/auth/register', user2_data, auth_required=False)
        if not reg_response or reg_response.status_code != 200:
            return self.log_test("Task Isolation", False, "- Failed to create second user")
        
        user2_token = reg_response.json()['access_token']
        
        # Create task with user 1
        task_data = {
            "title": "User 1 Task",
            "description": "This belongs to user 1",
            "completed": False
        }
        
        create_response = self.make_request('POST', '/tasks', task_data)
        if not create_response or create_response.status_code != 201:
            return self.log_test("Task Isolation", False, "- Failed to create task with user 1")
        
        # Switch to user 2 and try to access tasks
        original_token = self.token
        self.token = user2_token
        
        response = self.make_request('GET', '/tasks')
        
        # Restore original token
        self.token = original_token
        
        if response and response.status_code == 200:
            tasks = response.json()
            if len(tasks) == 0:  # User 2 should see no tasks
                return self.log_test("Task Isolation", True, "- Users can only see their own tasks")
            else:
                return self.log_test("Task Isolation", False, f"- User 2 can see {len(tasks)} tasks from other users")
        else:
            return self.log_test("Task Isolation", False, f"- Failed to get tasks for user 2: {response.status_code if response else 'None'}")

    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Task Management API Tests")
        print(f"🔗 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Authentication Tests
        print("\n📝 Authentication Tests:")
        self.test_user_registration()
        self.test_duplicate_registration()
        self.test_user_login()
        self.test_invalid_login()
        
        # Task CRUD Tests
        print("\n📋 Task CRUD Tests:")
        self.test_create_task()
        self.test_get_tasks()
        self.test_update_task()
        self.test_delete_task()
        
        # Security Tests
        print("\n🔒 Security Tests:")
        self.test_unauthorized_access()
        self.test_invalid_token()
        self.test_task_isolation()
        
        # Summary
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All tests passed!")
            return 0
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} tests failed")
            return 1

def main():
    """Main function to run tests"""
    tester = TaskManagementAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())