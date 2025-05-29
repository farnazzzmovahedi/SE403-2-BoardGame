from django.test import TestCase
from cafe.models import Cafe, Table, TableStatus


class TableModelTest(TestCase):
    def setUp(self):
        # Create a Cafe instance
        self.cafe = Cafe.objects.create(
            name='Test Cafe',
            address='123 Test St',
            hourly_rate=10.0
        )

    def test_add_table_to_cafe(self):
        # Create a Table instance associated with the Cafe
        table = Table.objects.create(
            table_number=1,
            capacity=4,
            status=TableStatus.objects.create(name="در دسترس"),  # Assuming this is a valid status
            cafe=self.cafe
        )

        # Check if the table was created successfully
        self.assertEqual(table.table_number, 1)
        self.assertEqual(table.capacity, 4)
        self.assertEqual(table.status.name, 'در دسترس')  # Assuming status is a related field
        self.assertEqual(table.cafe, self.cafe)

        # Check if the table is in the cafe's tables
        self.assertIn(table, self.cafe.table_set.all())
