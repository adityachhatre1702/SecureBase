from django.urls import path

from . import views

urlpatterns = [
    path('v1/security/scan-upload/', views.scan_upload, name='scan_upload'),
    path('v1/workspace/', views.workspace, name='workspace'),
    path('v1/contracts/<int:contract_id>/type/', views.update_type, name='update_type'),
    path('v1/contracts/<int:contract_id>/download/', views.download_contract, name='download_contract'),
]
