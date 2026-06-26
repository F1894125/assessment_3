from django.http import HttpResponseForbidden
import logging


logger = logging.getLogger(__name__)

class FileSizeLimitMiddleware:
    def __init__(self, get_response):
        """
        Middleware to limit the size of uploaded files in POST requests.
        
        Args:
            get_response: The next middleware or view to call.
        """
        self.get_response = get_response
        # Setting the upload limit to 2MB (in bytes)
        self.max_bytes = 2 * 1024 * 1024 # MB -> KB -> Bytes

    def __call__(self, request):
        """
        Check the size of the uploaded file in POST requests and reject if it exceeds the limit.
        
        Args:
            request: The incoming HTTP request.
        """
        if request.method == 'POST':
            content_length: str = request.META.get('CONTENT_LENGTH')
            if content_length and int(content_length) > self.max_bytes:
                logger.error(f"Upload rejected: File size {content_length} exceeds the 2MB limit.")
                return HttpResponseForbidden("Upload rejected: File size exceeds the 2MB limit.")
            logger.info(f"Upload accepted: File size {content_length} is within the 2MB limit.")
                
        return self.get_response(request)