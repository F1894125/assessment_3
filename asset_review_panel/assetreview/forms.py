import csv
from django import forms
import logging

logger = logging.getLogger(__name__)

class UploadCSVFileForm(forms.Form):
    csv_file = forms.FileField(
        label="Upload Course Asset CSV",
        help_text="Upload a CSV file containing course asset data."
    )

    def clean_csv_file(self):
        """
        Validate the uploaded CSV file to ensure it has the correct headers and is not empty.
        
        Returns:
            The cleaned file object if valid.
        
        Raises:
            forms.ValidationError: If the file is empty, malformed, or has incorrect headers.
        """
        csv_file = self.cleaned_data.get('csv_file')
        
        # Checking if no file has been uploaded
        if not csv_file:
            raise forms.ValidationError("No file was uploaded.")
        
        # Checking if the file is empty
        if csv_file.size == 0:
            logger.error("Attempted to upload an empty CSV file.")
            raise forms.ValidationError("The uploaded file is empty.")

        # Checking if the file is not a CSV file based on its extension
        if not csv_file.name.endswith('.csv'):
            logger.error("Attempted to upload a non-CSV file.")
            raise forms.ValidationError("The uploaded file is not a CSV file.")
            
        # Read the first line to validate headers without loading the whole file
        try:
            file_data: list[str] = csv_file.read().decode('utf-8-sig').splitlines()
            reader: csv.DictReader = csv.DictReader(file_data)
            
            # Convert reader to a list of dicts to store in cleaned_data
            parsed_data: list[dict] = list(reader)
        except Exception as e:
            logger.error(f"Error parsing CSV file: {e}")
            raise forms.ValidationError(f"Error parsing CSV file: {e}")
        
        required_headers = ['asset_code', 'day_no', 'asset_type', 'filename']
        # The first dict in parsed_data represents the headers
        # Checking if all required headers are present
        if parsed_data and not all(header in parsed_data[0] for header in required_headers):
            logger.error("CSV missing required columns.")
            raise forms.ValidationError("CSV missing required columns.")
            
        # Bringing the file pointer back to the start so that it can be saved or processed later
        csv_file.seek(0)
        logger.info("CSV file validated successfully, file pointer returned to start.")

        return csv_file