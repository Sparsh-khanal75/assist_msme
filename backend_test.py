#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime
import tempfile
import os

class MSMEBackendTester:
    def __init__(self, base_url="https://msme-supply-chain.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []
        self.passed_tests = []

    def log_test(self, name, success, details=""):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            self.passed_tests.append(name)
            print(f"✅ {name} - PASSED")
        else:
            self.failed_tests.append({"test": name, "details": details})
            print(f"❌ {name} - FAILED: {details}")

    def make_request(self, method, endpoint, data=None, files=None, expected_status=200):
        """Make HTTP request with proper headers"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        if files:
            headers.pop('Content-Type', None)  # Let requests set it for multipart

        print(f"🌐 {method} {url}")
        if self.token:
            print(f"🔑 Using token: {self.token[:20]}...")

        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, headers=headers)
                else:
                    response = requests.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            print(f"📊 Response: {response.status_code}")
            success = response.status_code == expected_status
            return success, response.json() if response.content else {}, response.status_code

        except Exception as e:
            print(f"💥 Exception: {str(e)}")
            return False, {"error": str(e)}, 0

    def test_seed_sample_data(self):
        """Test seeding sample data"""
        success, response, status = self.make_request('GET', 'seed/sample-data')
        if success:
            self.log_test("Seed Sample Data", True)
            return True
        else:
            self.log_test("Seed Sample Data", False, f"Status: {status}, Response: {response}")
            return False

    def test_auth_login(self):
        """Test user authentication with demo credentials"""
        login_data = {
            "email": "demo@msme.com",
            "password": "demo123"
        }
        
        success, response, status = self.make_request('POST', 'auth/login', login_data)
        
        if success and 'access_token' in response:
            self.token = response['access_token']
            self.user_id = response.get('user', {}).get('id')
            print(f"🔑 Token received: {self.token[:20]}...")
            self.log_test("User Login", True)
            return True
        else:
            self.log_test("User Login", False, f"Status: {status}, Response: {response}")
            return False

    def test_auth_signup(self):
        """Test user signup"""
        signup_data = {
            "business_name": f"Test Business {datetime.now().strftime('%H%M%S')}",
            "email": f"test_{datetime.now().strftime('%H%M%S')}@test.com",
            "phone": "+91-9876543210",
            "password": "testpass123"
        }
        
        # Save current token
        original_token = self.token
        
        success, response, status = self.make_request('POST', 'auth/signup', signup_data)
        
        if success and 'access_token' in response:
            self.log_test("User Signup", True)
            # Restore original token for subsequent tests
            self.token = original_token
            return True
        else:
            self.log_test("User Signup", False, f"Status: {status}, Response: {response}")
            # Restore original token even on failure
            self.token = original_token
            return False

    def test_inventory_stats(self):
        """Test inventory statistics endpoint"""
        success, response, status = self.make_request('GET', 'inventory/stats')
        
        if success and all(key in response for key in ['total_skus', 'low_stock_count', 'critical_stock_count', 'inventory_value']):
            self.log_test("Inventory Stats", True)
            return True
        else:
            self.log_test("Inventory Stats", False, f"Status: {status}, Response: {response}")
            return False

    def test_inventory_products(self):
        """Test getting products list"""
        success, response, status = self.make_request('GET', 'inventory/products')
        
        if success and isinstance(response, list):
            self.log_test("Get Products", True)
            return True, response
        else:
            self.log_test("Get Products", False, f"Status: {status}, Response: {response}")
            return False, []

    def test_create_product(self):
        """Test creating a new product"""
        product_data = {
            "sku": f"TEST{datetime.now().strftime('%H%M%S')}",
            "name": "Test Product",
            "category": "Test Category",
            "quantity": 50,
            "reorder_point": 10,
            "unit_price": 100.0
        }
        
        success, response, status = self.make_request('POST', 'inventory/products', product_data, expected_status=200)
        
        if success and 'id' in response:
            self.log_test("Create Product", True)
            return True, response['id']
        else:
            self.log_test("Create Product", False, f"Status: {status}, Response: {response}")
            return False, None

    def test_update_product(self, product_id):
        """Test updating a product"""
        update_data = {
            "quantity": 75,
            "unit_price": 120.0
        }
        
        success, response, status = self.make_request('PUT', f'inventory/products/{product_id}', update_data)
        
        if success:
            self.log_test("Update Product", True)
            return True
        else:
            self.log_test("Update Product", False, f"Status: {status}, Response: {response}")
            return False

    def test_delete_product(self, product_id):
        """Test deleting a product"""
        success, response, status = self.make_request('DELETE', f'inventory/products/{product_id}')
        
        if success:
            self.log_test("Delete Product", True)
            return True
        else:
            self.log_test("Delete Product", False, f"Status: {status}, Response: {response}")
            return False

    def test_inventory_alerts(self):
        """Test getting inventory alerts"""
        success, response, status = self.make_request('GET', 'inventory/alerts')
        
        if success and isinstance(response, list):
            self.log_test("Get Alerts", True)
            return True
        else:
            self.log_test("Get Alerts", False, f"Status: {status}, Response: {response}")
            return False

    def test_suppliers(self):
        """Test getting suppliers"""
        success, response, status = self.make_request('GET', 'suppliers')
        
        if success and isinstance(response, list):
            self.log_test("Get Suppliers", True)
            return True
        else:
            self.log_test("Get Suppliers", False, f"Status: {status}, Response: {response}")
            return False

    def test_supplier_recommendations(self):
        """Test supplier recommendations"""
        params = "vendor_lat=19.0760&vendor_lon=72.8777&w_rating=0.7&w_distance=0.3&limit=10"
        success, response, status = self.make_request('GET', f'recommendations?{params}')
        
        if success and isinstance(response, list):
            self.log_test("Supplier Recommendations", True)
            return True
        else:
            self.log_test("Supplier Recommendations", False, f"Status: {status}, Response: {response}")
            return False

    def test_purchase_orders(self):
        """Test getting purchase orders"""
        success, response, status = self.make_request('GET', 'purchase_orders')
        
        if success and isinstance(response, list):
            self.log_test("Get Purchase Orders", True)
            return True, response
        else:
            self.log_test("Get Purchase Orders", False, f"Status: {status}, Response: {response}")
            return False, []

    def test_create_purchase_order(self, product_id):
        """Test creating a purchase order"""
        if not product_id:
            self.log_test("Create Purchase Order", False, "No product ID available")
            return False, None
            
        po_data = {
            "product_id": product_id,
            "quantity": 20,
            "unit_price": 100.0
        }
        
        success, response, status = self.make_request('POST', 'purchase_orders', po_data)
        
        if success and 'id' in response:
            self.log_test("Create Purchase Order", True)
            return True, response['id']
        else:
            self.log_test("Create Purchase Order", False, f"Status: {status}, Response: {response}")
            return False, None

    def test_approve_purchase_order(self, order_id):
        """Test approving a purchase order"""
        if not order_id:
            self.log_test("Approve Purchase Order", False, "No order ID available")
            return False
            
        success, response, status = self.make_request('PUT', f'purchase_orders/{order_id}/approve')
        
        if success:
            self.log_test("Approve Purchase Order", True)
            return True
        else:
            self.log_test("Approve Purchase Order", False, f"Status: {status}, Response: {response}")
            return False

    def test_receive_purchase_order(self, order_id):
        """Test receiving a purchase order"""
        if not order_id:
            self.log_test("Receive Purchase Order", False, "No order ID available")
            return False
            
        success, response, status = self.make_request('PUT', f'purchase_orders/{order_id}/receive')
        
        if success:
            self.log_test("Receive Purchase Order", True)
            return True
        else:
            self.log_test("Receive Purchase Order", False, f"Status: {status}, Response: {response}")
            return False

    def test_analytics_upload(self):
        """Test analytics file upload"""
        # Create a simple CSV file for testing
        csv_content = "Product,Sales,Revenue\nProduct A,100,5000\nProduct B,150,7500\nProduct C,80,4000"
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write(csv_content)
            temp_file_path = f.name

        try:
            with open(temp_file_path, 'rb') as f:
                files = {'file': ('test_data.csv', f, 'text/csv')}
                success, response, status = self.make_request('POST', 'analytics/upload', files=files)
            
            if success and 'upload_id' in response:
                self.log_test("Analytics Upload", True)
                return True, response['upload_id']
            else:
                self.log_test("Analytics Upload", False, f"Status: {status}, Response: {response}")
                return False, None
        finally:
            os.unlink(temp_file_path)

    def test_analytics_insights(self, upload_id):
        """Test generating analytics insights"""
        if not upload_id:
            self.log_test("Analytics Insights", False, "No upload ID available")
            return False
            
        insights_data = {
            "upload_id": upload_id
        }
        
        success, response, status = self.make_request('POST', 'analytics/insights', insights_data)
        
        if success and 'insights' in response:
            self.log_test("Analytics Insights", True)
            return True
        else:
            self.log_test("Analytics Insights", False, f"Status: {status}, Response: {response}")
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting MSME Backend API Tests...")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)

        # First seed sample data
        self.test_seed_sample_data()
        
        # Test authentication
        if not self.test_auth_login():
            print("❌ Cannot proceed without authentication")
            return self.get_results()
        
        # Test signup (separate from login)
        self.test_auth_signup()
        
        # Test inventory endpoints
        self.test_inventory_stats()
        success, products = self.test_inventory_products()
        self.test_inventory_alerts()
        
        # Test product CRUD operations
        product_created, product_id = self.test_create_product()
        if product_created and product_id:
            self.test_update_product(product_id)
            # Don't delete immediately, use for PO tests
        
        # Test supplier endpoints
        self.test_suppliers()
        self.test_supplier_recommendations()
        
        # Test purchase order operations
        success, orders = self.test_purchase_orders()
        
        # Create and manage purchase order
        if product_id:
            po_created, order_id = self.test_create_purchase_order(product_id)
            if po_created and order_id:
                self.test_approve_purchase_order(order_id)
                self.test_receive_purchase_order(order_id)
            
            # Clean up test product
            self.test_delete_product(product_id)
        
        # Test analytics
        upload_success, upload_id = self.test_analytics_upload()
        if upload_success and upload_id:
            self.test_analytics_insights(upload_id)
        
        return self.get_results()

    def get_results(self):
        """Get test results summary"""
        print("\n" + "=" * 60)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} passed")
        
        if self.failed_tests:
            print("\n❌ Failed Tests:")
            for test in self.failed_tests:
                print(f"  - {test['test']}: {test['details']}")
        
        if self.passed_tests:
            print(f"\n✅ Passed Tests ({len(self.passed_tests)}):")
            for test in self.passed_tests:
                print(f"  - {test}")
        
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"\n📈 Success Rate: {success_rate:.1f}%")
        
        return {
            "total_tests": self.tests_run,
            "passed_tests": self.tests_passed,
            "failed_tests": len(self.failed_tests),
            "success_rate": success_rate,
            "passed_test_names": self.passed_tests,
            "failed_test_details": self.failed_tests
        }

def main():
    """Main test execution"""
    tester = MSMEBackendTester()
    results = tester.run_all_tests()
    
    # Return appropriate exit code
    return 0 if results["failed_tests"] == 0 else 1

if __name__ == "__main__":
    sys.exit(main())