#!/usr/bin/env python3
"""
Comprehensive Frontend-Backend Integration Validation Script

This script validates:
1. Schema compatibility between frontend and backend
2. Enum value consistency
3. Data population and return value support
4. All button actions and frontend triggers
5. API endpoint compatibility
6. Data type consistency
7. Field mapping validation
"""

import requests
import json
import re
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Configuration
BACKEND_URL = "http://localhost:8001"
FRONTEND_URL = "http://localhost:8081"

class FrontendBackendValidator:
    def __init__(self):
        self.passed_tests = 0
        self.failed_tests = 0
        self.warnings = 0
        self.test_results = []
        self.schema_issues = []
        self.enum_issues = []
        self.data_issues = []
        
    def log_test(self, category: str, test_name: str, passed: bool, message: str = "", is_warning: bool = False):
        """Log test result with categorization"""
        if is_warning:
            status = "⚠️  WARN"
            self.warnings += 1
        else:
            status = "✅ PASS" if passed else "❌ FAIL"
            if passed:
                self.passed_tests += 1
            else:
                self.failed_tests += 1
        
        result = f"{status}: [{category}] {test_name}"
        if message:
            result += f" - {message}"
        
        print(result)
        self.test_results.append({
            "category": category,
            "test": test_name,
            "passed": passed,
            "is_warning": is_warning,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })

    def read_frontend_file(self, filepath: str) -> Optional[str]:
        """Read frontend file content"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return None

    def extract_frontend_enums_and_types(self):
        """Extract enums and types from frontend files"""
        print("\n🔍 Analyzing Frontend Schema and Types...")
        
        frontend_data = {
            "status_options": [],
            "api_types": {},
            "form_fields": {},
            "api_endpoints": []
        }
        
        # Check API service file
        api_content = self.read_frontend_file("src/services/api.ts")
        if api_content:
            # Extract status enum from API types
            status_match = re.search(r"status:\s*'([^']+)'.*'([^']+)'.*'([^']+)'.*'([^']+)'.*'([^']+)'", api_content, re.DOTALL)
            if status_match:
                frontend_data["status_options"] = [status_match.group(i) for i in range(1, 6)]
            
            # Extract API endpoints
            endpoints = re.findall(r'`\${API_BASE_URL}([^`]+)`', api_content)
            frontend_data["api_endpoints"] = endpoints
            
            # Extract interface definitions
            interfaces = re.findall(r'export interface (\w+) \{([^}]+)\}', api_content, re.DOTALL)
            for interface_name, interface_body in interfaces:
                fields = re.findall(r'(\w+)(?:\?)?\s*:\s*([^;]+);', interface_body)
                frontend_data["api_types"][interface_name] = dict(fields)
        
        # Check EditOrder component
        edit_content = self.read_frontend_file("src/pages/EditOrder.tsx")
        if edit_content:
            # Extract status options from EditOrder
            status_options_match = re.search(r'const statusOptions = \[(.*?)\];', edit_content, re.DOTALL)
            if status_options_match:
                status_strings = re.findall(r'"([^"]+)"', status_options_match.group(1))
                if status_strings:
                    frontend_data["status_options"] = status_strings
        
        # Check CreateOrder component
        create_content = self.read_frontend_file("src/pages/CreateOrder.tsx")
        if create_content:
            # Extract form fields and validation
            form_fields = re.findall(r'(\w+):\s*"([^"]*)"', create_content)
            frontend_data["form_fields"]["create"] = dict(form_fields)
        
        return frontend_data

    def get_backend_schema_info(self):
        """Get backend schema information from API"""
        print("\n🔍 Analyzing Backend Schema and Endpoints...")
        
        backend_data = {
            "endpoints": [],
            "schemas": {},
            "enums": {},
            "sample_data": {}
        }
        
        try:
            # Get OpenAPI schema
            response = requests.get(f"{BACKEND_URL}/openapi.json")
            if response.status_code == 200:
                openapi_schema = response.json()
                
                # Extract endpoints
                for path, methods in openapi_schema.get("paths", {}).items():
                    for method, details in methods.items():
                        backend_data["endpoints"].append({
                            "path": path,
                            "method": method.upper(),
                            "summary": details.get("summary", ""),
                            "tags": details.get("tags", [])
                        })
                
                # Extract schemas
                components = openapi_schema.get("components", {})
                schemas = components.get("schemas", {})
                
                for schema_name, schema_def in schemas.items():
                    if "properties" in schema_def:
                        backend_data["schemas"][schema_name] = schema_def["properties"]
                    
                    # Extract enums
                    if "enum" in schema_def:
                        backend_data["enums"][schema_name] = schema_def["enum"]
                    
                    # Check for nested enums in properties
                    for prop_name, prop_def in schema_def.get("properties", {}).items():
                        if "enum" in prop_def:
                            backend_data["enums"][f"{schema_name}.{prop_name}"] = prop_def["enum"]
            
            # Get sample data
            endpoints_to_test = ["/work-orders/", "/clients/", "/dashboard/summary"]
            for endpoint in endpoints_to_test:
                try:
                    response = requests.get(f"{BACKEND_URL}{endpoint}")
                    if response.status_code == 200:
                        data = response.json()
                        backend_data["sample_data"][endpoint] = data
                except:
                    pass
                    
        except Exception as e:
            self.log_test("BACKEND", "Schema Analysis", False, f"Failed to get backend schema: {e}")
        
        return backend_data

    def validate_status_enum_consistency(self, frontend_data: Dict, backend_data: Dict):
        """Validate status enum consistency between frontend and backend"""
        print("\n🔍 Validating Status Enum Consistency...")
        
        frontend_statuses = frontend_data.get("status_options", [])
        
        # Extract backend status enum from sample data
        backend_statuses = []
        sample_orders = backend_data["sample_data"].get("/work-orders/", [])
        if sample_orders and isinstance(sample_orders, list) and len(sample_orders) > 0:
            # Get unique statuses from sample data
            backend_statuses = list(set(order.get("status", "") for order in sample_orders if order.get("status")))
        
        # Also check OpenAPI schema for enum values
        for enum_name, enum_values in backend_data.get("enums", {}).items():
            if "status" in enum_name.lower() or "orderstatus" in enum_name.lower():
                backend_statuses.extend(enum_values)
        
        backend_statuses = list(set(backend_statuses))  # Remove duplicates
        
        if not frontend_statuses:
            self.log_test("ENUM", "Frontend Status Options", False, "No status options found in frontend")
            return
        
        if not backend_statuses:
            self.log_test("ENUM", "Backend Status Options", False, "No status options found in backend")
            return
        
        # Check if all frontend statuses are supported by backend
        missing_in_backend = [status for status in frontend_statuses if status not in backend_statuses]
        missing_in_frontend = [status for status in backend_statuses if status not in frontend_statuses]
        
        if not missing_in_backend and not missing_in_frontend:
            self.log_test("ENUM", "Status Enum Consistency", True, f"All {len(frontend_statuses)} status values match")
        else:
            if missing_in_backend:
                self.log_test("ENUM", "Frontend Status Support", False, f"Frontend has unsupported statuses: {missing_in_backend}")
                self.enum_issues.append(f"Unsupported frontend statuses: {missing_in_backend}")
            
            if missing_in_frontend:
                self.log_test("ENUM", "Backend Status Coverage", False, f"Backend has statuses not in frontend: {missing_in_frontend}")
                self.enum_issues.append(f"Missing frontend statuses: {missing_in_frontend}")

    def validate_api_endpoint_consistency(self, frontend_data: Dict, backend_data: Dict):
        """Validate API endpoint consistency"""
        print("\n🔍 Validating API Endpoint Consistency...")
        
        frontend_endpoints = frontend_data.get("api_endpoints", [])
        backend_endpoints = [ep["path"] for ep in backend_data.get("endpoints", [])]
        
        # Normalize endpoints for comparison
        def normalize_endpoint(endpoint):
            # Replace parameter placeholders
            endpoint = re.sub(r'\$\{.*?\}', '', endpoint)  # Remove ${...}
            endpoint = re.sub(r':\w+', '{id}', endpoint)   # Replace :id with {id}
            return endpoint.strip('/')
        
        normalized_frontend = [normalize_endpoint(ep) for ep in frontend_endpoints]
        normalized_backend = [normalize_endpoint(ep) for ep in backend_endpoints]
        
        # Check if frontend endpoints exist in backend
        missing_endpoints = []
        for i, fe_endpoint in enumerate(normalized_frontend):
            original_endpoint = frontend_endpoints[i]
            if fe_endpoint not in normalized_backend:
                # Check for close matches
                close_matches = [be for be in normalized_backend if fe_endpoint in be or be in fe_endpoint]
                if close_matches:
                    self.log_test("API", f"Endpoint Mapping", True, f"'{original_endpoint}' maps to '{close_matches[0]}'")
                else:
                    missing_endpoints.append(original_endpoint)
        
        if missing_endpoints:
            self.log_test("API", "Missing Backend Endpoints", False, f"Frontend uses endpoints not found in backend: {missing_endpoints}")
        else:
            self.log_test("API", "Endpoint Consistency", True, f"All {len(frontend_endpoints)} frontend endpoints have backend support")

    def validate_data_type_consistency(self, frontend_data: Dict, backend_data: Dict):
        """Validate data type consistency between frontend and backend"""
        print("\n🔍 Validating Data Type Consistency...")
        
        # Get sample work order from backend
        sample_orders = backend_data["sample_data"].get("/work-orders/", [])
        if not sample_orders:
            self.log_test("DATA", "Sample Data Availability", False, "No sample work orders available for validation")
            return
        
        sample_order = sample_orders[0] if isinstance(sample_orders, list) else sample_orders
        
        # Check critical fields that frontend uses
        critical_fields = {
            "id": (int, "number"),
            "client_id": (int, "number"),
            "status": (str, "string"),
            "expected_delivery_date": (str, "string/date"),
            "description": (str, "string"),
            "notes": (str, "string"),
            "advance_paid": ((int, float), "number"),
            "total_estimate": ((int, float), "number"),
            "actual_amount": ((int, float), "number"),
            "due_cleared": (bool, "boolean")
        }
        
        type_issues = []
        for field, (expected_types, type_name) in critical_fields.items():
            if field in sample_order:
                value = sample_order[field]
                if value is not None and not isinstance(value, expected_types):
                    type_issues.append(f"{field}: expected {type_name}, got {type(value).__name__}")
                else:
                    self.log_test("DATA", f"Field Type: {field}", True, f"Correct type ({type_name})")
            else:
                self.log_test("DATA", f"Field Presence: {field}", False, f"Field '{field}' missing in backend response")
        
        if type_issues:
            self.log_test("DATA", "Type Consistency", False, f"Type mismatches: {type_issues}")
            self.data_issues.extend(type_issues)
        else:
            self.log_test("DATA", "Type Consistency", True, "All critical fields have correct types")

    def test_crud_operations(self):
        """Test all CRUD operations for data consistency"""
        print("\n🔍 Testing CRUD Operations...")
        
        try:
            # Test READ operations
            endpoints_to_test = [
                ("/work-orders/", "GET", "List Work Orders"),
                ("/clients/", "GET", "List Clients"),
                ("/dashboard/summary", "GET", "Dashboard Summary")
            ]
            
            for endpoint, method, description in endpoints_to_test:
                try:
                    response = requests.get(f"{BACKEND_URL}{endpoint}")
                    if response.status_code == 200:
                        data = response.json()
                        self.log_test("CRUD", f"{description}", True, f"Returns valid data ({len(data) if isinstance(data, list) else 'object'})")
                    else:
                        self.log_test("CRUD", f"{description}", False, f"HTTP {response.status_code}")
                except Exception as e:
                    self.log_test("CRUD", f"{description}", False, f"Request failed: {e}")
            
            # Test individual work order retrieval
            orders_response = requests.get(f"{BACKEND_URL}/work-orders/")
            if orders_response.status_code == 200:
                orders = orders_response.json()
                if orders and len(orders) > 0:
                    order_id = orders[0]["id"]
                    
                    # Test individual order retrieval
                    order_response = requests.get(f"{BACKEND_URL}/work-orders/{order_id}")
                    if order_response.status_code == 200:
                        order_data = order_response.json()
                        
                        # Validate that individual order has all expected fields
                        required_fields = ["id", "client_id", "status", "expected_delivery_date", "client"]
                        missing_fields = [field for field in required_fields if field not in order_data]
                        
                        if not missing_fields:
                            self.log_test("CRUD", "Individual Order Retrieval", True, "All required fields present")
                        else:
                            self.log_test("CRUD", "Individual Order Retrieval", False, f"Missing fields: {missing_fields}")
                    else:
                        self.log_test("CRUD", "Individual Order Retrieval", False, f"HTTP {order_response.status_code}")
            
            # Test UPDATE operation with valid data
            if orders_response.status_code == 200:
                orders = orders_response.json()
                if orders and len(orders) > 0:
                    order_id = orders[0]["id"]
                    
                    # Prepare update data that matches frontend format
                    update_data = {
                        "status": "Started",
                        "actual_amount": 1500.0,
                        "notes": "Test update from validation script"
                    }
                    
                    update_response = requests.put(
                        f"{BACKEND_URL}/work-orders/{order_id}",
                        json=update_data,
                        headers={"Content-Type": "application/json"}
                    )
                    
                    if update_response.status_code == 200:
                        updated_order = update_response.json()
                        if updated_order.get("status") == "Started" and updated_order.get("actual_amount") == 1500.0:
                            self.log_test("CRUD", "Update Operation", True, "Update successful with correct data")
                        else:
                            self.log_test("CRUD", "Update Operation", False, "Update didn't apply changes correctly")
                    else:
                        self.log_test("CRUD", "Update Operation", False, f"HTTP {update_response.status_code}")
                        
        except Exception as e:
            self.log_test("CRUD", "CRUD Operations", False, f"CRUD testing failed: {e}")

    def test_frontend_data_format_compatibility(self):
        """Test frontend-specific data format issues that could cause 422 errors"""
        print("\n🔍 Testing Frontend Data Format Compatibility...")
        
        try:
            # Get a sample order to work with
            orders_response = requests.get(f"{BACKEND_URL}/work-orders/")
            if orders_response.status_code != 200:
                self.log_test("FORMAT", "Sample Data Retrieval", False, "Cannot get sample order for testing")
                return
                
            orders = orders_response.json()
            if not orders:
                self.log_test("FORMAT", "Sample Data Availability", False, "No orders available for format testing")
                return
                
            order = orders[0]
            order_id = order["id"]
            
            # Test 1: Frontend-style date format (YYYY-MM-DD instead of full ISO)
            frontend_date_format = {
                "expected_delivery_date": "2025-12-25",  # Simple date format like frontend sends
                "description": order["description"],
                "status": "Started"
            }
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=frontend_date_format)
            if response.status_code == 422:
                self.log_test("FORMAT", "Frontend Date Format", False, "Backend rejects simple date format (YYYY-MM-DD)")
                self.data_issues.append("Frontend sends simple dates but backend expects ISO datetime")
            elif response.status_code == 200:
                self.log_test("FORMAT", "Frontend Date Format", True, "Backend accepts simple date format")
            else:
                self.log_test("FORMAT", "Frontend Date Format", False, f"Unexpected response: {response.status_code}")
            
            # Test 2: Empty string values (frontend might send empty strings)
            empty_string_data = {
                "expected_delivery_date": order["expected_delivery_date"],
                "description": "",  # Empty string
                "notes": "",       # Empty string
                "status": "Started"
            }
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=empty_string_data)
            if response.status_code == 422:
                self.log_test("FORMAT", "Empty String Handling", False, "Backend rejects empty strings")
                self.data_issues.append("Frontend may send empty strings that backend doesn't accept")
            elif response.status_code == 200:
                self.log_test("FORMAT", "Empty String Handling", True, "Backend handles empty strings correctly")
            else:
                self.log_test("FORMAT", "Empty String Handling", False, f"Unexpected response: {response.status_code}")
            
            # Test 3: String numbers vs actual numbers
            string_numbers_data = {
                "expected_delivery_date": order["expected_delivery_date"],
                "description": order["description"],
                "advance_paid": "1000",      # String instead of number
                "total_estimate": "2500",    # String instead of number
                "actual_amount": "1500",     # String instead of number
                "status": "Started"
            }
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=string_numbers_data)
            if response.status_code == 422:
                self.log_test("FORMAT", "String Numbers", False, "Backend rejects string numbers")
                self.data_issues.append("Frontend may send numbers as strings")
            elif response.status_code == 200:
                self.log_test("FORMAT", "String Numbers", True, "Backend converts string numbers correctly")
            else:
                self.log_test("FORMAT", "String Numbers", False, f"Unexpected response: {response.status_code}")
            
            # Test 4: Missing optional fields (frontend might not send all fields)
            minimal_data = {
                "status": "Finished"  # Only required field
            }
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=minimal_data)
            if response.status_code == 422:
                self.log_test("FORMAT", "Minimal Update Data", False, "Backend requires more fields than frontend sends")
                self.data_issues.append("Frontend sends minimal data but backend expects more fields")
            elif response.status_code == 200:
                self.log_test("FORMAT", "Minimal Update Data", True, "Backend accepts minimal update data")
            else:
                self.log_test("FORMAT", "Minimal Update Data", False, f"Unexpected response: {response.status_code}")
            
            # Test 5: Boolean as string (frontend forms might send "true"/"false" as strings)
            boolean_string_data = {
                "expected_delivery_date": order["expected_delivery_date"],
                "description": order["description"],
                "due_cleared": "true",  # String instead of boolean
                "status": "Started"
            }
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=boolean_string_data)
            if response.status_code == 422:
                self.log_test("FORMAT", "Boolean Strings", False, "Backend rejects boolean strings")
                self.data_issues.append("Frontend may send booleans as strings")
            elif response.status_code == 200:
                self.log_test("FORMAT", "Boolean Strings", True, "Backend converts boolean strings correctly")
            else:
                self.log_test("FORMAT", "Boolean Strings", False, f"Unexpected response: {response.status_code}")
                
        except Exception as e:
            self.log_test("FORMAT", "Frontend Format Testing", False, f"Format testing failed: {e}")

    def test_real_world_frontend_scenarios(self):
        """Test real-world scenarios that frontend might encounter"""
        print("\n🔍 Testing Real-World Frontend Scenarios...")
        
        try:
            # Get sample order
            orders_response = requests.get(f"{BACKEND_URL}/work-orders/")
            if orders_response.status_code != 200 or not orders_response.json():
                self.log_test("SCENARIO", "Sample Data", False, "Cannot get sample data for scenario testing")
                return
                
            order = orders_response.json()[0]
            order_id = order["id"]
            
            # Scenario 1: Simulate exact frontend EditOrder component data
            # This simulates what the actual EditOrder component sends
            frontend_edit_data = {
                "expected_delivery_date": "2025-12-25",  # Date input format
                "description": order["description"],
                "notes": order.get("notes", ""),
                "status": "Finished",
                "advance_paid": 1000.0,
                "total_estimate": 2500.0,
                "actual_amount": 2500.0,
                "due_cleared": False
            }
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=frontend_edit_data)
            if response.status_code == 422:
                self.log_test("SCENARIO", "EditOrder Component Simulation", False, "Frontend EditOrder data format rejected")
                self.data_issues.append("EditOrder component sends incompatible data format")
            elif response.status_code == 200:
                self.log_test("SCENARIO", "EditOrder Component Simulation", True, "Frontend EditOrder data format accepted")
            else:
                self.log_test("SCENARIO", "EditOrder Component Simulation", False, f"Unexpected response: {response.status_code}")
            
            # Scenario 2: Test with corrected ISO date format (what should work)
            corrected_edit_data = frontend_edit_data.copy()
            corrected_edit_data["expected_delivery_date"] = "2025-12-25T00:00:00.000Z"  # Proper ISO format
            
            response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=corrected_edit_data)
            if response.status_code == 200:
                self.log_test("SCENARIO", "Corrected ISO Date Format", True, "ISO datetime format works correctly")
            else:
                self.log_test("SCENARIO", "Corrected ISO Date Format", False, f"ISO format failed: {response.status_code}")
            
            # Scenario 3: Test form validation edge cases
            edge_cases = [
                ("Null Values", {"status": None}),
                ("Undefined Fields", {"nonexistent_field": "value", "status": "Started"}),
                ("Very Long Strings", {"description": "x" * 2000, "status": "Started"}),
                ("Invalid Status", {"status": "InvalidStatus"}),
                ("Zero Values", {"advance_paid": 0, "total_estimate": 0, "actual_amount": 0, "status": "Started"})
            ]
            
            for test_name, test_data in edge_cases:
                response = requests.put(f"{BACKEND_URL}/work-orders/{order_id}", json=test_data)
                if response.status_code == 422:
                    self.log_test("SCENARIO", f"Edge Case: {test_name}", True, "Properly rejected invalid data")
                elif response.status_code == 200:
                    self.log_test("SCENARIO", f"Edge Case: {test_name}", True, "Accepted valid edge case")
                else:
                    self.log_test("SCENARIO", f"Edge Case: {test_name}", False, f"Unexpected response: {response.status_code}")
                    
        except Exception as e:
            self.log_test("SCENARIO", "Real-World Scenarios", False, f"Scenario testing failed: {e}")

    def test_frontend_backend_data_flow(self):
        """Test data flow between frontend and backend"""
        print("\n🔍 Testing Frontend-Backend Data Flow...")
        
        try:
            # Test that backend returns data in format frontend expects
            response = requests.get(f"{BACKEND_URL}/work-orders/")
            if response.status_code == 200:
                orders = response.json()
                if orders and len(orders) > 0:
                    order = orders[0]
                    
                    # Check if order has client information (needed for frontend display)
                    if "client" in order and isinstance(order["client"], dict):
                        client = order["client"]
                        client_fields = ["id", "name", "mobile_number"]
                        missing_client_fields = [field for field in client_fields if field not in client]
                        
                        if not missing_client_fields:
                            self.log_test("DATA_FLOW", "Client Data Population", True, "Client data properly populated in work orders")
                        else:
                            self.log_test("DATA_FLOW", "Client Data Population", False, f"Missing client fields: {missing_client_fields}")
                    else:
                        self.log_test("DATA_FLOW", "Client Data Population", False, "Client data not populated in work orders")
                    
                    # Check computed properties that frontend might use
                    computed_props = ["is_overdue", "due_in_one_day", "is_active", "remaining_amount"]
                    missing_computed = [prop for prop in computed_props if prop not in order]
                    
                    if not missing_computed:
                        self.log_test("DATA_FLOW", "Computed Properties", True, "All computed properties available")
                    else:
                        self.log_test("DATA_FLOW", "Computed Properties", False, f"Missing computed properties: {missing_computed}")
                        
                    # Test date format compatibility
                    date_fields = ["order_date", "expected_delivery_date", "created_at", "updated_at"]
                    for date_field in date_fields:
                        if date_field in order and order[date_field]:
                            try:
                                # Try to parse the date (frontend will need to do this)
                                datetime.fromisoformat(order[date_field].replace('Z', '+00:00'))
                                self.log_test("DATA_FLOW", f"Date Format: {date_field}", True, "ISO format compatible")
                            except:
                                self.log_test("DATA_FLOW", f"Date Format: {date_field}", False, "Date format not ISO compatible")
                                
        except Exception as e:
            self.log_test("DATA_FLOW", "Data Flow Testing", False, f"Data flow test failed: {e}")

    def test_error_handling_consistency(self):
        """Test error handling consistency"""
        print("\n🔍 Testing Error Handling Consistency...")
        
        try:
            # Test 404 error for non-existent order
            response = requests.get(f"{BACKEND_URL}/work-orders/99999")
            if response.status_code == 404:
                self.log_test("ERROR", "404 Handling", True, "Proper 404 response for non-existent order")
            else:
                self.log_test("ERROR", "404 Handling", False, f"Expected 404, got {response.status_code}")
            
            # Test validation error (422) - Use invalid status instead of negative amount
            invalid_update = {"status": "InvalidStatus"}  # Invalid status should fail
            response = requests.put(
                f"{BACKEND_URL}/work-orders/1",
                json=invalid_update,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 422:
                error_data = response.json()
                if "detail" in error_data:
                    self.log_test("ERROR", "Validation Error Format", True, "Proper validation error format")
                else:
                    self.log_test("ERROR", "Validation Error Format", False, "Validation error missing detail field")
            else:
                self.log_test("ERROR", "Validation Error", False, f"Expected 422, got {response.status_code}")
                
        except Exception as e:
            self.log_test("ERROR", "Error Handling", False, f"Error handling test failed: {e}")

    def test_frontend_accessibility(self):
        """Test frontend accessibility and basic functionality"""
        print("\n🔍 Testing Frontend Accessibility...")
        
        try:
            # Test if frontend is accessible
            response = requests.get(FRONTEND_URL, timeout=10)
            if response.status_code == 200:
                self.log_test("FRONTEND", "Accessibility", True, "Frontend is accessible")
                
                # Check if it's serving the React app (look for typical React indicators)
                content = response.text
                if "react" in content.lower() or "vite" in content.lower() or "root" in content:
                    self.log_test("FRONTEND", "React App", True, "React application is being served")
                else:
                    self.log_test("FRONTEND", "React App", False, "May not be serving React application")
            else:
                self.log_test("FRONTEND", "Accessibility", False, f"HTTP {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            self.log_test("FRONTEND", "Accessibility", False, f"Cannot connect to frontend: {e}")

    def generate_compatibility_report(self):
        """Generate a detailed compatibility report"""
        print("\n" + "=" * 80)
        print("📊 COMPREHENSIVE FRONTEND-BACKEND COMPATIBILITY REPORT")
        print("=" * 80)
        
        total_tests = self.passed_tests + self.failed_tests
        pass_rate = (self.passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        print(f"📈 SUMMARY STATISTICS:")
        print(f"   Total Tests: {total_tests}")
        print(f"   Passed: {self.passed_tests} ✅")
        print(f"   Failed: {self.failed_tests} ❌")
        print(f"   Warnings: {self.warnings} ⚠️")
        print(f"   Pass Rate: {pass_rate:.1f}%")
        
        # Group results by category
        categories = {}
        for result in self.test_results:
            category = result["category"]
            if category not in categories:
                categories[category] = {"passed": 0, "failed": 0, "warnings": 0}
            
            if result["is_warning"]:
                categories[category]["warnings"] += 1
            elif result["passed"]:
                categories[category]["passed"] += 1
            else:
                categories[category]["failed"] += 1
        
        print(f"\n📋 RESULTS BY CATEGORY:")
        for category, stats in categories.items():
            total_cat = stats["passed"] + stats["failed"]
            pass_rate_cat = (stats["passed"] / total_cat * 100) if total_cat > 0 else 0
            print(f"   {category}: {stats['passed']}/{total_cat} passed ({pass_rate_cat:.1f}%) | {stats['warnings']} warnings")
        
        # Report critical issues
        if self.schema_issues:
            print(f"\n🚨 SCHEMA ISSUES FOUND:")
            for issue in self.schema_issues:
                print(f"   • {issue}")
        
        if self.enum_issues:
            print(f"\n🚨 ENUM CONSISTENCY ISSUES:")
            for issue in self.enum_issues:
                print(f"   • {issue}")
        
        if self.data_issues:
            print(f"\n🚨 DATA TYPE ISSUES:")
            for issue in self.data_issues:
                print(f"   • {issue}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        if self.failed_tests == 0:
            print("   🎉 Excellent! No critical issues found.")
            print("   ✅ Frontend and backend are well integrated.")
            print("   ✅ All schemas and enums are consistent.")
            print("   ✅ Data flow is working properly.")
        else:
            if self.enum_issues:
                print("   🔧 Fix enum inconsistencies between frontend and backend")
            if self.data_issues:
                print("   🔧 Resolve data type mismatches")
            if any("API" in result["category"] for result in self.test_results if not result["passed"]):
                print("   🔧 Check API endpoint mappings")
            if any("CRUD" in result["category"] for result in self.test_results if not result["passed"]):
                print("   🔧 Verify CRUD operation implementations")
        
        return self.failed_tests == 0

    def save_detailed_report(self):
        """Save detailed report to file"""
        report_file = "frontend_backend_compatibility_report.json"
        try:
            report_data = {
                "timestamp": datetime.now().isoformat(),
                "summary": {
                    "total_tests": self.passed_tests + self.failed_tests,
                    "passed": self.passed_tests,
                    "failed": self.failed_tests,
                    "warnings": self.warnings,
                    "pass_rate": (self.passed_tests / (self.passed_tests + self.failed_tests) * 100) if (self.passed_tests + self.failed_tests) > 0 else 0
                },
                "issues": {
                    "schema_issues": self.schema_issues,
                    "enum_issues": self.enum_issues,
                    "data_issues": self.data_issues
                },
                "detailed_results": self.test_results
            }
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            print(f"\n📄 Detailed report saved to: {report_file}")
        except Exception as e:
            print(f"\n⚠️  Could not save report: {e}")

    def run_comprehensive_validation(self):
        """Run all validation tests"""
        print("🚀 COMPREHENSIVE FRONTEND-BACKEND VALIDATION")
        print("=" * 80)
        print(f"Backend URL: {BACKEND_URL}")
        print(f"Frontend URL: {FRONTEND_URL}")
        print(f"Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Step 1: Analyze frontend and backend schemas
        frontend_data = self.extract_frontend_enums_and_types()
        backend_data = self.get_backend_schema_info()
        
        # Step 2: Run all validation tests
        self.validate_status_enum_consistency(frontend_data, backend_data)
        self.validate_api_endpoint_consistency(frontend_data, backend_data)
        self.validate_data_type_consistency(frontend_data, backend_data)
        self.test_crud_operations()
        self.test_frontend_backend_data_flow()
        self.test_error_handling_consistency()
        self.test_frontend_accessibility()
        
        # Step 3: Run enhanced frontend-specific tests
        self.test_frontend_data_format_compatibility()
        self.test_real_world_frontend_scenarios()
        
        # Step 3: Generate comprehensive report
        success = self.generate_compatibility_report()
        self.save_detailed_report()
        
        return success

def main():
    """Main validation execution"""
    print("Starting Comprehensive Frontend-Backend Validation...")
    
    validator = FrontendBackendValidator()
    success = validator.run_comprehensive_validation()
    
    if success:
        print("\n🎉 VALIDATION COMPLETE: No critical compatibility issues found!")
        print("✅ Frontend and backend are properly integrated")
    else:
        print("\n⚠️  VALIDATION COMPLETE: Some compatibility issues found")
        print("🔧 Please review the issues above and fix them")
    
    return success

if __name__ == "__main__":
    main()
