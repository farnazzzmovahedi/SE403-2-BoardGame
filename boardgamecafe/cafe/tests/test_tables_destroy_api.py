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
        # Create a Table instance associated with the Cafe
        self.table = Table.objects.create(
            table_number=1,
            capacity=4,
            status=TableStatus.objects.create(name="در دسترس"),  # Assuming this is a valid status
            cafe=self.cafe
        )

    def test_remove_table_from_cafe(self):
        # Remove the table
        self.table.delete()

        # Check if the table no longer exists
        with self.assertRaises(Table.DoesNotExist):
            Table.objects.get(table_id=self.table.table_id)

        # Check if the table is no longer in the cafe's tables
        self.assertNotIn(self.table, self.cafe.table_set.all())
