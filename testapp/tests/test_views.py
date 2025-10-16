import time
from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import CalculatorState
import django.test
from django.test.client import RequestFactory

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_state = CalculatorState.objects.create(result=0.0)
        self.calculator_url = reverse('calculator_api')

    def test_get_endpoint(self):
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0) #Initial result

    def test_post_endpoint_add_positive_floats(self):
        data = {'operation': 'add', 'num1': 12.34, 'num2': 56.78}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 69.12)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 69.12)

    def test_post_endpoint_add_positive_negative_floats(self):
        data = {'operation': 'add', 'num1': 10.5, 'num2': -5.2}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.3)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 5.3)

    def test_post_endpoint_reject_invalid_float1(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': 10.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 0.0)  # Result should not be persisted

    def test_post_endpoint_reject_large_float1(self):
        data = {'operation': 'add', 'num1': 9999999999999999999999999999999999999999.0, 'num2': 10.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 0.0) # Result should not be persisted

    def test_post_endpoint_subtract_valid_floats(self):
        data = {'operation': 'subtract', 'num1': '10.5', 'num2': '5.25'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.25)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 5.25)

    def test_post_endpoint_subtract_negative_floats(self):
        data = {'operation': 'subtract', 'num1': '-5.0', 'num2': '-2.5'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -2.5)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, -2.5)

    def test_post_endpoint_reject_subtract_invalid_operand(self):
        data = {'operation': 'subtract', 'num1': '10.5', 'num2': 'abc'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertNotEqual(state.result, -2.5)

    def test_post_endpoint_reject_subtract_large_numbers(self):
        data = {'operation': 'subtract', 'num1': '1.7976931348623157E309', 'num2': '1.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, -2.5)

    def test_post_endpoint_multiply_positive_floats(self):
        data = {'operation': 'multiply', 'num1': '2.5', 'num2': '4.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 10.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 10.0)

    def test_post_endpoint_multiply_positive_negative_floats(self):
        data = {'operation': 'multiply', 'num1': '-3.2', 'num2': '5.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -16.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, -16.0)

    def test_post_endpoint_reject_multiply_non_numeric(self):
        data = {'operation': 'multiply', 'num1': 'abc', 'num2': '2.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertNotEqual(state.result, 2.0)

    def test_post_endpoint_multiply_with_zero_num1(self):
        data = {'operation': 'multiply', 'num1': '0.0', 'num2': '5.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 0.0)

    def test_post_endpoint_divide_positive_floats(self):
        data = {'operation': 'divide', 'num1': '10.0', 'num2': '2.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 5.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 5.0)

    def test_post_endpoint_divide_negative_positive_floats(self):
        data = {'operation': 'divide', 'num1': '-10.0', 'num2': '2.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], -5.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, -5.0)

    def test_post_endpoint_attempt_divide_by_zero(self):
        data = {'operation': 'divide', 'num1': '10.0', 'num2': '0.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, -5.0)

    def test_post_endpoint_divide_large_float_values(self):
        data = {'operation': 'divide', 'num1': '1.0e309', 'num2': '1.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, -5.0)

    def test_post_endpoint_persist_last_calculation_result(self):
        data = {'operation': 'add', 'num1': '5', 'num2': '3'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 8.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 8.0)

    def test_post_endpoint_update_last_calculation_result(self):
        data1 = {'operation': 'add', 'num1': '5', 'num2': '3'}
        response1 = self.client.post(self.calculator_url, data1)
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data['result'], 8.0)

        data2 = {'operation': 'multiply', 'num1': '2', 'num2': '4'}
        response2 = self.client.post(self.calculator_url, data2)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data['result'], 8.0)  # 2 * 4 = 8
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 8.0)

    def test_post_endpoint_reject_invalid_operation(self):
        data = {'operation': 'INVALID_OP', 'num1': '2', 'num2': '4'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Invalid operation. Choose from 'add', 'subtract', 'multiply', 'divide'.", response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 8.0) # Previous value should be preserved

    def test_post_endpoint_reject_missing_operand(self):
        data = {'operation': 'add', 'num1': '5'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation, num1, and num2 are required.', response.data['error'])
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 8.0)  # Previous value should be preserved

    def test_delete_endpoint_reset_calculator(self):
        data = {'operation': 'add', 'num1': '5', 'num2': '3'}
        response1 = self.client.post(self.calculator_url, data)
        self.assertEqual(response1.status_code, status.HTTP_200_OK)
        self.assertEqual(response1.data['result'], 8.0)

        response2 = self.client.delete(self.calculator_url)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data['result'], 0.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 0.0)

    def test_delete_endpoint_reset_calculator_after_calculation(self):
        data = {'operation': 'add', 'num1': '5.0', 'num2': '3.0'}
        response1 = self.client.post(self.calculator_url, data)
        self.assertEqual(response1.status_code, status.HTTP_200_OK)

        response2 = self.client.delete(self.calculator_url)
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        self.assertEqual(response2.data['result'], 0.0)
        state = CalculatorState.objects.first()
        self.assertEqual(state.result, 0.0)
        
    def test_addition_api_maintains_floating_point_precision(self):
        data = {'operation': 'add', 'num1': '1.00000001', 'num2': '2.00000002'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 3.00000003)

    def test_multiplication_api_maintains_floating_point_precision(self):
        data = {'operation': 'multiply', 'num1': '1234567.89', 'num2': '9876543.21'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 12193263139126.35)

    def test_division_api_handles_division_by_zero(self):
        data = {'operation': 'divide', 'num1': '1.0', 'num2': '0.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', response.data['error'])

    def test_arithmetic_api_rejects_invalid_input(self):
        data = {'operation': 'add', 'num1': 'abc', 'num2': '2.0'}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1 and num2 must be valid numbers', response.data['error'])
        
    @django.test.override_settings(DEBUG=True)
    def test_addition_api_response_time_under_load(self):
        start_time = time.time()
        data = {'operation': 'add', 'num1': 1, 'num2': 2}
        response = self.client.post(self.calculator_url, data)
        end_time = time.time()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertLess(end_time - start_time, 1)  # Check if response time is less than 1 second

    def test_post_endpoint_missing_num1(self):
        data = {'operation': 'add', 'num2': 10.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation, num1, and num2 are required.', response.data['error'])

    def test_post_endpoint_missing_num2(self):
        data = {'operation': 'add', 'num1': 10.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation, num1, and num2 are required.', response.data['error'])

    def test_post_endpoint_missing_operation(self):
        data = {'num1': 10.0, 'num2': 5.0}
        response = self.client.post(self.calculator_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('operation, num1, and num2 are required.', response.data['error'])

    def test_initial_state(self):
        response = self.client.get(self.calculator_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 0.0)