import os
import csv
import json
import re
import logging
from django.conf import settings
from django.shortcuts import render, redirect
from django.views import View
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.core.files.storage import FileSystemStorage
from .forms import UploadCSVFileForm


logger = logging.getLogger(__name__)

class UploadView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        """
        Render an empty upload form for CSV files when a GET request is made.
        
        Args:
            request(HttpRequest): The HTTP request object.

        Returns:
            HttpResponse: The rendered upload form page.
        """
        form: UploadCSVFileForm = UploadCSVFileForm()
        logger.info("Rendering upload form for CSV files.")

        return render(request, 'assetreview/upload.html', {'form': form})

    def post(self, request: HttpRequest) -> HttpResponse:
        """
        Handle the uploaded CSV file when a POST request is made.
        
        Args:
            request(HttpRequest): The HTTP request object containing the uploaded file.
        
        Returns:
            HttpResponse: Redirects to the review page if successful, or re-renders the upload form with errors.
        """
        form: UploadCSVFileForm = UploadCSVFileForm(request.POST, request.FILES)
        if form.is_valid(): # This will trigger the clean_csv_file method in the form
            logger.info("CSV file uploaded and validated successfully.")
            uploaded_file = form.cleaned_data['csv_file']
            
            # Save file to media/asset_manifests/
            fs: FileSystemStorage = FileSystemStorage(location=os.path.join(settings.MEDIA_ROOT, 'asset_manifests'))
            filename: str = fs.save(uploaded_file.name, uploaded_file)
            filepath: str = fs.path(filename)

            # Parsing the CSV file and saving the rows as a list of dictionaries
            parsed_data: list[dict] = []
            with open(filepath, 'r', encoding='utf-8-sig') as csvfile:
                reader: csv.DictReader = csv.DictReader(csvfile)
                for row in reader:
                    parsed_data.append(row)

            # Saving the list of dictionaries to a temporary JSON file                    
            json_path: str = os.path.join(settings.MEDIA_ROOT, 'temp_manifest.json')
            with open(json_path, 'w') as json_file:
                json.dump(parsed_data, json_file)
                
            logger.info("Parsed CSV data saved to temporary JSON file.")
            return redirect('assetreview:review_panel')
            
        logger.error("Failed to upload and validate CSV file.")
        return render(request, 'assetreview/upload.html', {'form': form})

class ReviewView(View):
    def get(self, request: HttpRequest) -> HttpResponse:
        """
        Render the review page with the parsed CSV data and current filter.
        
        Args:
            request(HttpRequest): The HTTP request object.
        
        Returns:
            HttpResponse: The rendered review page with the parsed CSV data and current filter.
        """
        # Getting filter from cookies, fallback to 'all' if not set
        current_filter = request.COOKIES.get('asset_filter', 'all')

        # Now reading the previously saved JSON file to get the parsed CSV data
        json_path: str = os.path.join(settings.MEDIA_ROOT, 'temp_manifest.json')
        data: list[dict] = []

        if os.path.exists(json_path):
            logger.info("Loading parsed CSV data from temporary JSON file.")
            with open(json_path, 'r') as json_file:
                data = json.load(json_file)
        
        response = render(
            request,
            'assetreview/review.html',
            {'assets': data, 'current_filter': current_filter}
        )
        
        # Adding the filter to cookies before sending the response so that it persists across requests
        logger.info(f"Setting asset_filter cookie as '{current_filter}' for 1 hour.")
        response.set_cookie('asset_filter', current_filter, max_age=3600)
        return response

class AjaxValidateView(View):
    def post(self, request):
        """
        Handle AJAX POST requests to validate a single row of asset data.
        
        Args:
            request(HttpRequest): The HTTP request object containing the row data in JSON format.
        
        Returns:
            JsonResponse: A JSON response indicating whether the row is valid, rejected, or has warnings.
        """
        # In a View subclass, post method is automatically protected against CSRF attacks
        DAY_NO_REGEX = re.compile(r"\d+")
        ASSET_CODE_REGEX = re.compile(r"A-\d{3}")
        ASSET_TYPE_REGEX = re.compile(r"(css|image|js|csv)")
        FILENAME_REGEX = re.compile(r"[\w\s-]+\.[A-Za-z]{3}")
        
        try:
            row_data = json.loads(request.body)
            logger.info("Validating single row of asset data.")

            # Simple business validation logic
            day_no = str(row_data.get('day_no', ''))
            asset_code = str(row_data.get('asset_code', ''))
            asset_type = str(row_data.get('asset_type', '')).lower()
            filename = str(row_data.get('filename', ''))
            
            if not re.fullmatch(DAY_NO_REGEX, day_no):
                status = 'rejected'
                message = f"Invalid day_no: '{day_no}'. Must be a number."
                logger.error(message)
            
            elif not re.fullmatch(ASSET_CODE_REGEX, asset_code):
                status = 'rejected'
                message = f"Invalid asset_code: '{asset_code}'. Must match pattern A-XXX."
                logger.error(message)
            
            elif not re.fullmatch(ASSET_TYPE_REGEX, asset_type):
                status = 'rejected'
                message = f"Invalid asset_type: '{asset_type}'. Must be one of css, image, js, csv."
                logger.error(message)
            
            elif not re.fullmatch(FILENAME_REGEX, filename):
                status = 'rejected'
                message = f"Invalid filename: '{filename}'. Must be a valid filename with an extension."
                logger.error(message)
            
            elif int(day_no) > 40:
                status = 'warning'
                message = f"Day number is beyond day 40."
                logger.warning(message)
            
            else:
                status = 'valid'
                message = f"'{row_data}' is valid."
                logger.info(message)
                
            return JsonResponse({'status': status, 'message': message})
            
        except json.JSONDecodeError:
            return JsonResponse({'status': 'rejected', 'message': 'Invalid JSON data received.'}, status=400)