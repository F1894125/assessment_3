# Asset Review Django Project

This project implements a course asset review panel without using a database, demonstrating Django's core form, view, and middleware capabilities.

## Features
* **Middleware (`FileSizeLimitMiddleware`)**: Blocks uploads exceeding 2MB strictly by reading the `CONTENT_LENGTH` header before reaching the view.
* **Upload Validation**: Forms validation uses Python's standard `csv` library to ensure the file isn't empty and the headers are exactly: `asset_code, day_no, asset_type, filename`.
* **Clean Context**: The `ReviewView` prepares data from a temporary JSON file and the cookie state, passing clean data to the template rather than embedding logic in the HTML.
* **AJAX & CSRF**: jQuery posts raw row data to a Django View endpoint (`AjaxValidateView`). CSRF tokens are handled correctly via HTTP headers.
* **Cookie Memory**: Changing the filter dropdown sets a cookie named `asset_filter` via `response.set_cookie()`, remembering your view across redirects.

## How to Run
1. Add `'assetreview'` to `INSTALLED_APPS` in `settings.py`.
2. Add `MEDIA_ROOT = os.path.join(BASE_DIR, 'media')` to `settings.py`.
3. Add `'assetreview.middleware.FileSizeLimitMiddleware'` to your `MIDDLEWARE` list in `settings.py`.
4. Include `path('', include('assetreview.urls'))` in your root `urls.py`.
5. Run `python manage.py runserver` and navigate to the upload page.