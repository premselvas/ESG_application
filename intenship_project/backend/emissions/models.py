from django.db import models

class Company(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name

class DataSource(models.Model):
    SOURCE_TYPES = [
        ('SAP', 'SAP Fuel and Procurement Data'),
        ('UTILITY', 'Utility Electricity Data'),
        ('TRAVEL', 'Corporate Travel Data'),
    ]
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES)
    file_name = models.CharField(max_length=255, blank=True, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.source_type} - {self.uploaded_at.strftime('%Y-%m-%d %H:%M:%S')}"

class EmissionRecord(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Locked', 'Locked'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='records', null=True, blank=True)
    source = models.ForeignKey(DataSource, on_delete=models.CASCADE, related_name='records')
    category = models.CharField(max_length=255) # original category
    normalized_category = models.CharField(max_length=255, blank=True, null=True) # standardized category
    amount = models.DecimalField(max_digits=15, decimal_places=4) # original amount
    unit = models.CharField(max_length=50) # original unit
    normalized_amount = models.DecimalField(max_digits=15, decimal_places=4, blank=True, null=True) # normalized amount
    normalized_unit = models.CharField(max_length=50, blank=True, null=True) # normalized unit
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    is_suspicious = models.BooleanField(default=False)
    suspicious_reason = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.category} - {self.normalized_amount} {self.normalized_unit} ({self.status})"
