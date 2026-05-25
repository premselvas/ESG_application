import io
import pandas as pd
from decimal import Decimal, InvalidOperation
from django.db import transaction
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.reverse import reverse
from .models import Company, DataSource, EmissionRecord
from .serializers import EmissionRecordSerializer

class ApiRootView(APIView):
    def get(self, request, *args, **kwargs):
        return Response({
            "message": "Welcome to the AetherESG ingestion API.",
            "endpoints": {
                "upload": reverse('csv-upload', request=request),
                "records": reverse('record-list', request=request),
                "approve": request.build_absolute_uri('/api/approve/<pk>/'),
                "reject": request.build_absolute_uri('/api/reject/<pk>/'),
                "lock": request.build_absolute_uri('/api/lock/<pk>/')
            }
        })

class CSVUploadView(APIView):
    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        source_type = request.data.get('source_type')

        if not file_obj:
            return Response({"error": "No file uploaded"}, status=status.HTTP_400_BAD_REQUEST)
        if not source_type or source_type not in ['SAP', 'UTILITY', 'TRAVEL']:
            return Response({"error": "Invalid or missing source_type. Must be SAP, UTILITY, or TRAVEL"}, status=status.HTTP_400_BAD_REQUEST)

        # Ensure a default company exists for tenant isolation mapping
        company, _ = Company.objects.get_or_create(name="Acme Corporation")

        try:
            # Read CSV using pandas
            csv_data = file_obj.read().decode('utf-8')
            df = pd.read_csv(io.StringIO(csv_data))
            
            # Standardize headers to lowercase and strip spaces
            df.columns = [c.lower().strip() for c in df.columns]

            # Validate expected headers: category, amount, unit
            required_cols = ['category', 'amount', 'unit']
            for col in required_cols:
                if col not in df.columns:
                    return Response({"error": f"Missing required column in CSV: '{col}'"}, status=status.HTTP_400_BAD_REQUEST)

            # Create DataSource entry
            data_source = DataSource.objects.create(
                source_type=source_type,
                file_name=file_obj.name
            )

            records_to_create = []
            flagged_suspicious_count = 0

            # Process rows inside an atomic transaction for database safety
            with transaction.atomic():
                for idx, row in df.iterrows():
                    raw_category = str(row['category']).strip()
                    raw_unit = str(row['unit']).strip()
                    
                    try:
                        raw_amount = Decimal(str(row['amount']))
                    except (ValueError, InvalidOperation):
                        raise ValueError(f"Invalid amount at row {idx + 1}: '{row['amount']}' is not a valid number.")

                    # Set standard baselines
                    normalized_amount = raw_amount
                    normalized_unit = raw_unit
                    normalized_category = raw_category

                    # 1. SAP Normalization
                    if source_type == 'SAP':
                        if raw_unit.lower() in ['gallon', 'gallons', 'gal']:
                            normalized_amount = raw_amount * Decimal('3.78541')
                            normalized_unit = 'Liters'
                        elif raw_unit.lower() in ['liter', 'liters', 'l']:
                            normalized_unit = 'Liters'
                        
                        if 'diesel' in raw_category.lower():
                            normalized_category = 'Fuel (Diesel)'
                        elif 'petrol' in raw_category.lower() or 'gasoline' in raw_category.lower():
                            normalized_category = 'Fuel (Petrol)'

                    # 2. UTILITY Normalization
                    elif source_type == 'UTILITY':
                        if raw_unit.lower() in ['mwh', 'megawatt hour', 'megawatt-hour']:
                            normalized_amount = raw_amount * Decimal('1000')
                            normalized_unit = 'kWh'
                        elif raw_unit.lower() in ['wh', 'watt hour', 'watt-hour']:
                            normalized_amount = raw_amount * Decimal('0.001')
                            normalized_unit = 'kWh'
                        elif raw_unit.lower() in ['kwh', 'kilowatt hour', 'kilowatt-hour']:
                            normalized_unit = 'kWh'
                        
                        if 'electricity' in raw_category.lower() or 'power' in raw_category.lower():
                            normalized_category = 'Electricity (Grid)'

                    # 3. TRAVEL Normalization
                    elif source_type == 'TRAVEL':
                        if raw_unit.lower() in ['mile', 'miles', 'mi']:
                            normalized_amount = raw_amount * Decimal('1.60934')
                            normalized_unit = 'km'
                        elif raw_unit.lower() in ['km', 'kilometer', 'kilometers']:
                            normalized_unit = 'km'
                        elif raw_unit.lower() in ['night', 'nights']:
                            normalized_unit = 'nights'
                        
                        if 'flight' in raw_category.lower() or 'air' in raw_category.lower():
                            normalized_category = 'Business Travel (Flight)'
                        elif 'hotel' in raw_category.lower() or 'stay' in raw_category.lower() or 'lodging' in raw_category.lower():
                            normalized_category = 'Accommodation (Hotel)'

                    # Suspicious Threshold Logic
                    is_suspicious = False
                    suspicious_reason = None
                    if raw_amount > Decimal('10000'):
                        is_suspicious = True
                        suspicious_reason = f"Raw amount ({raw_amount:,} {raw_unit}) exceeds standard 10,000 threshold."
                        flagged_suspicious_count += 1

                    # Round values to 4 decimal places for database consistency
                    normalized_amount = normalized_amount.quantize(Decimal('0.0001'))

                    record = EmissionRecord(
                        company=company,
                        source=data_source,
                        category=raw_category,
                        normalized_category=normalized_category,
                        amount=raw_amount,
                        unit=raw_unit,
                        normalized_amount=normalized_amount,
                        normalized_unit=normalized_unit,
                        status='Pending',
                        is_suspicious=is_suspicious,
                        suspicious_reason=suspicious_reason
                    )
                    records_to_create.append(record)
                
                # Bulk create records
                EmissionRecord.objects.bulk_create(records_to_create)

            return Response({
                "message": "CSV data successfully ingested and normalized.",
                "source_id": data_source.id,
                "total_records": len(records_to_create),
                "suspicious_records": flagged_suspicious_count
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": f"Failed to ingest CSV: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)

class EmissionRecordListView(APIView):
    def get(self, request, *args, **kwargs):
        queryset = EmissionRecord.objects.select_related('company', 'source').all().order_by('-created_at')
        
        # Ingestion search & filters
        status_filter = request.query_params.get('status')
        source_filter = request.query_params.get('source')
        suspicious_filter = request.query_params.get('is_suspicious')
        search_query = request.query_params.get('search')
        
        if status_filter:
            queryset = queryset.filter(status=status_filter)
        if source_filter:
            queryset = queryset.filter(source__source_type=source_filter)
        if suspicious_filter:
            is_suspicious = suspicious_filter.lower() == 'true'
            queryset = queryset.filter(is_suspicious=is_suspicious)
        if search_query:
            queryset = (
                queryset.filter(category__icontains=search_query) | 
                queryset.filter(normalized_category__icontains=search_query) |
                queryset.filter(unit__icontains=search_query) |
                queryset.filter(normalized_unit__icontains=search_query)
            )

        serializer = EmissionRecordSerializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class ApproveRecordView(APIView):
    def post(self, request, pk, *args, **kwargs):
        try:
            record = EmissionRecord.objects.get(pk=pk)
            if record.status == 'Locked':
                return Response({"error": "Cannot modify an immutable locked audit record."}, status=status.HTTP_400_BAD_REQUEST)
            record.status = 'Approved'
            record.save()
            return Response(EmissionRecordSerializer(record).data, status=status.HTTP_200_OK)
        except EmissionRecord.DoesNotExist:
            return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)

class RejectRecordView(APIView):
    def post(self, request, pk, *args, **kwargs):
        try:
            record = EmissionRecord.objects.get(pk=pk)
            if record.status == 'Locked':
                return Response({"error": "Cannot modify an immutable locked audit record."}, status=status.HTTP_400_BAD_REQUEST)
            record.status = 'Rejected'
            record.save()
            return Response(EmissionRecordSerializer(record).data, status=status.HTTP_200_OK)
        except EmissionRecord.DoesNotExist:
            return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)

class LockRecordView(APIView):
    def post(self, request, pk, *args, **kwargs):
        try:
            record = EmissionRecord.objects.get(pk=pk)
            if record.status != 'Approved':
                return Response({"error": "Only Approved records can be locked for final compliance audit."}, status=status.HTTP_400_BAD_REQUEST)
            record.status = 'Locked'
            record.save()
            return Response(EmissionRecordSerializer(record).data, status=status.HTTP_200_OK)
        except EmissionRecord.DoesNotExist:
            return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
