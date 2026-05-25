from django.urls import path
from .views import ApiRootView, CSVUploadView, EmissionRecordListView, ApproveRecordView, RejectRecordView, LockRecordView

urlpatterns = [
    path('', ApiRootView.as_view(), name='api-root'),
    path('upload/', CSVUploadView.as_view(), name='csv-upload'),
    path('records/', EmissionRecordListView.as_view(), name='record-list'),
    path('approve/<int:pk>/', ApproveRecordView.as_view(), name='record-approve'),
    path('reject/<int:pk>/', RejectRecordView.as_view(), name='record-reject'),
    path('lock/<int:pk>/', LockRecordView.as_view(), name='record-lock'),
]
