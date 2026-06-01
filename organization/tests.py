from django.test import TestCase
from rest_framework.test import APIClient
from django.urls import reverse
from .models import Department

class DepartmentAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_department(self):
        url = '/api/departments/'
        data = {'name': 'IT Department'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Department.objects.count(), 1)
        self.assertEqual(Department.objects.first().name, 'IT Department')

    def test_delete_department_cascade_success(self):
        parent_dept = Department.objects.create(name="Parent Dept")
        child_dept = Department.objects.create(name="Child Dept", parent_id=parent_dept)
        url = f'/api/departments/{parent_dept.id}/?mode=cascade'
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(Department.objects.count(), 0)

    def test_create_department_empty_name_error(self):
        url = '/api/departments/'
        data = {'name': ''}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('name', response.data)

    def test_department_cycle_creation_error(self):
        dept1 = Department.objects.create(name="Parent Dept")
        dept2 = Department.objects.create(name="Child Dept", parent_id=dept1)
        url = f'/api/departments/{dept1.id}/'
        data = {'parent_id': dept2.id}
        response = self.client.patch(url, data, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertIn('subordinate', str(response.data).lower())

    def test_delete_reassign_invalid_department_error(self):
        dept = Department.objects.create(name="IT")
        url = f'/api/departments/{dept.id}/?mode=reassign&reassign_to_department_id=999'
        response = self.client.delete(url)
        self.assertEqual(response.status_code, 400)
        self.assertIn('does not exist', str(response.data).lower())