from django.urls import path
from .views import UploadView, ReviewView, AjaxValidateView

app_name = 'assetreview'

urlpatterns = [
    path('', UploadView.as_view(), name='upload_csv'),
    path('review/', ReviewView.as_view(), name='review_panel'),
    path('ajax/validate/', AjaxValidateView.as_view(), name='ajax_validate'),
]