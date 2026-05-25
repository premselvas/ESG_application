import csv
import io
from decimal import Decimal
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Company, DataSource, EmissionRecord

class AetherESGTestCase(APITestCase):
    def setUp(self):
        # Ensure a default company exists for tenant tests
        self.company = Company.objects.create(name="Acme Corporation")

    def create_csv_file(self, headers, rows):
        csv_file = io.StringIO()
        writer = csv.writer(csv_file)
        writer.writerow(headers)
        for row in rows:
            writer.writerow(row)
        csv_file.seek(0)
        return csv_file

    def test_sap_ingestion_and_normalization(self):
        # Test SAP fuel: Liters and Gallons with category conversions
        headers = ['category', 'amount', 'unit']
        rows = [
            ['Diesel Fuel', '500', 'Liters'],
            ['Petrol Fuel', '12000', 'Liters'],  # Triggers suspicious check (>10000)
            ['Diesel Fuel', '100', 'Gallons'],   # Normalizes to Liters (100 * 3.78541 = 378.541)
        ]
        csv_file = self.create_csv_file(headers, rows)
        
        url = reverse('csv-upload')
        response = self.client.post(url, {'file': csv_file, 'source_type': 'SAP'}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['total_records'], 3)
        self.assertEqual(response.data['suspicious_records'], 1)

        # Validate database mappings
        records = EmissionRecord.objects.all().order_by('id')
        self.assertEqual(records.count(), 3)
        
        # Row 1 (Standard Liter purchase)
        self.assertEqual(records[0].normalized_category, 'Fuel (Diesel)')
        self.assertEqual(records[0].normalized_unit, 'Liters')
        self.assertEqual(records[0].normalized_amount, Decimal('500.0000'))
        self.assertFalse(records[0].is_suspicious)

        # Row 2 (Bulk Petrol refuel - Suspicious)
        self.assertEqual(records[1].normalized_category, 'Fuel (Petrol)')
        self.assertEqual(records[1].normalized_amount, Decimal('12000.0000'))
        self.assertTrue(records[1].is_suspicious)
        self.assertIn("exceeds standard 10,000 threshold", records[1].suspicious_reason)

        # Row 3 (Gallon to Liter conversion)
        self.assertEqual(records[2].normalized_category, 'Fuel (Diesel)')
        self.assertEqual(records[2].normalized_unit, 'Liters')
        self.assertEqual(records[2].normalized_amount, Decimal('378.5410'))

    def test_utility_ingestion_and_normalization(self):
        # Test electricity utility: kWh and MWh conversion
        headers = ['category', 'amount', 'unit']
        rows = [
            ['Electricity', '4500', 'kWh'],
            ['Electricity', '5', 'MWh'],      # Normalizes to kWh (5 * 1000 = 5000)
            ['Electricity', '11000', 'kWh'],  # Suspicious (>10000)
        ]
        csv_file = self.create_csv_file(headers, rows)
        
        url = reverse('csv-upload')
        response = self.client.post(url, {'file': csv_file, 'source_type': 'UTILITY'}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        records = EmissionRecord.objects.all().order_by('id')
        self.assertEqual(records.count(), 3)

        self.assertEqual(records[0].normalized_category, 'Electricity (Grid)')
        self.assertEqual(records[0].normalized_unit, 'kWh')
        
        # MWh to kWh check
        self.assertEqual(records[1].normalized_amount, Decimal('5000.0000'))
        
        # Suspicious check
        self.assertTrue(records[2].is_suspicious)

    def test_travel_ingestion_and_normalization(self):
        # Test travel: flight miles and hotel stays
        headers = ['category', 'amount', 'unit']
        rows = [
            ['Flight Travel', '2300', 'km'],
            ['Hotel Stay', '4', 'nights'],
            ['Flight Travel', '2000', 'miles'],  # Normalizes to km (2000 * 1.60934 = 3218.68)
        ]
        csv_file = self.create_csv_file(headers, rows)
        
        url = reverse('csv-upload')
        response = self.client.post(url, {'file': csv_file, 'source_type': 'TRAVEL'}, format='multipart')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        records = EmissionRecord.objects.all().order_by('id')
        self.assertEqual(records.count(), 3)

        self.assertEqual(records[0].normalized_category, 'Business Travel (Flight)')
        self.assertEqual(records[0].normalized_unit, 'km')

        self.assertEqual(records[1].normalized_category, 'Accommodation (Hotel)')
        self.assertEqual(records[1].normalized_unit, 'nights')
        self.assertEqual(records[1].normalized_amount, Decimal('4.0000'))

        # Miles to km conversion
        self.assertEqual(records[2].normalized_amount, Decimal('3218.6800'))

    def test_analyst_workflow_states(self):
        # Set up a record to transition
        ds = DataSource.objects.create(source_type='SAP', file_name='test.csv')
        record = EmissionRecord.objects.create(
            company=self.company,
            source=ds,
            category='Diesel',
            normalized_category='Fuel (Diesel)',
            amount=Decimal('500'),
            unit='Liters',
            normalized_amount=Decimal('500'),
            normalized_unit='Liters',
            status='Pending'
        )

        # 1. Approve record
        approve_url = reverse('record-approve', kwargs={'pk': record.pk})
        response = self.client.post(approve_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        record.refresh_from_db()
        self.assertEqual(record.status, 'Approved')

        # 2. Lock record
        lock_url = reverse('record-lock', kwargs={'pk': record.pk})
        response = self.client.post(lock_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        record.refresh_from_db()
        self.assertEqual(record.status, 'Locked')

        # 3. Attempt to reject locked record (must fail)
        reject_url = reverse('record-reject', kwargs={'pk': record.pk})
        response = self.client.post(reject_url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("immutable locked", response.data['error'])
