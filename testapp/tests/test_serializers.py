from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import CalculatorState
from testapp.serializers import CalculatorStateSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculator_state = CalculatorState.objects.create(result=5.0)
        
    def test_serializer_valid_data(self):
        data = {'result': 10.0}
        serializer = CalculatorStateSerializer(instance=self.calculator_state, data=data)
        self.assertTrue(serializer.is_valid())
        serializer.save()
        self.calculator_state.refresh_from_db()
        self.assertEqual(self.calculator_state.result, 10.0)
            
    def test_serializer_invalid_data(self):
        data = {'result': 'abc'}
        serializer = CalculatorStateSerializer(instance=self.calculator_state, data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('result', serializer.errors)