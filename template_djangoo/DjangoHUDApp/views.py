from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views import generic
from django.http import HttpResponse
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from django.core.exceptions import ValidationError
from django.utils import timezone
from io import BytesIO
from django.contrib import messages
import os
from django.core.mail import send_mail
from google.auth.transport.requests import Request
import PyPDF2
import docx
from bs4 import BeautifulSoup
from PyPDF2 import PdfReader
from xhtml2pdf import pisa
from django.utils.safestring import mark_safe
from num2words import num2words
import json
import re
import time
from datetime import datetime, timedelta, date
from django.utils.timezone import now
from django.templatetags.static import static
import calendar
from django.conf import settings
from django.http import HttpResponse
from django.template.loader import render_to_string
from datetime import datetime
from django.core.cache import cache
from django.utils.html import escape
import jwt
from jwt import decode, ExpiredSignatureError, InvalidTokenError
from django.views.decorators.http import require_POST
from functools import wraps
from googleapiclient.discovery import build
from django.http import HttpResponseForbidden
from googleapiclient.errors import HttpError
from collections import Counter
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import logging
from datetime import datetime,date,time
from django.http import JsonResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import check_password
import datetime
from decimal import Decimal
from django.contrib.auth.hashers import check_password
from django.shortcuts import redirect, render
from django.contrib import messages
from google.oauth2 import service_account
from django.shortcuts import render
from google.oauth2.service_account import Credentials
from django.contrib.auth import logout
from django.http import JsonResponse
from django.shortcuts import redirect
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from django.middleware.csrf import get_token
import random
import string
from googleapiclient.http import MediaIoBaseUpload
import io
from google.oauth2 import service_account
import openpyxl
from django.conf import settings
from django.core.cache import cache
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
from datetime import datetime as dt
import warnings
warnings.filterwarnings("ignore", category=UserWarning, module="openpyxl")

GOOGLE_CREDENTIALS_PATH =  r"E:\template_djangoo\template_djangoo\DjangoHUDApp\credentials\google_credentials.json"


#================================ Login and Logout =====================================================
# Function to generate JWT tokens
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

def get_sheet_data():
    SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH
    SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
    RANGE_NAME = 'profile!A:AP'
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

    # Build the Google Sheets API service
    service = build('sheets', 'v4', credentials=credentials)

    # Read data from the sheet
    result = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
    values = result.get('values', [])
    return values  # Returns all rows of data from the sheet

def pageLogin(request):
    context = {
        "appSidebarHide": 1,
        "appHeaderHide": 1,
        "appContentClass": 'p-0'
    }

    if request.method == 'GET':
        if request.session.get('email'):
            return redirect('DjangoHUDApp:landing')  # Redirect to the landing page after login
        return render(request, 'pages/page-login.html', context)

    elif request.method == 'POST':
        try:
            email = request.POST.get('email')
            password = request.POST.get('password')
            if not email or not password:
                return JsonResponse({'error': 'Email and password are required.'}, status=400)

            # Get sheet data (your method to retrieve the data from Google Sheets)
            sheet_data = get_sheet_data()

            for row in sheet_data[1:]:  # Skip header row
                if email.strip() == row[1].strip() and password.strip() == row[2].strip() and row[29].strip() == "0":
                    role = row[14].strip()
                    username = row[0].strip()  # Assuming the username is in column 0

                    # Store the email, username, and role in session
                    request.session['email'] = email
                    request.session['username'] = username  # Store the username in session
                    request.session['role'] = role  # Store the role in session (directly from the sheet)

                    # Generate JWT token for the session
                    token_payload = {
                        'email': email,
                        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1),
                        'iat': datetime.datetime.utcnow(),
                    }
                    SECRET_KEY = 'django-insecure-6#97(6ryq6m!i3(&h&@ah(0o*$9*$&386^^b%b#zow1+y=0i1z'
                    token = jwt.encode(token_payload, SECRET_KEY, algorithm='HS256')
                    request.session['jwt_token'] = token

                    # Log the login event
                    append_or_update_sheet(
                        email=email,
                        event_type='Login',
                        spreadsheet_id='1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE',
                        range_name='login!A:AP',
                        service_account_file=GOOGLE_CREDENTIALS_PATH
                    )

                    # Role-based redirection
                    current_user_role = request.session.get('role')

                    if current_user_role == 'User':
                        return redirect('DjangoHUDApp:index')  # Redirecting to 'index/' for User
                    elif current_user_role == 'Co-ordinator':
                        return redirect('DjangoHUDApp:index_coordinator')  # Redirecting to 'index/coordinator/' for Coordinator
                    elif current_user_role == 'Manager':
                        return redirect('DjangoHUDApp:index_manager')  # Redirecting to 'index/manager/' for Manager
                    elif current_user_role == 'Superadmin':
                        return redirect('DjangoHUDApp:index_superadmin')  # Redirecting to 'index/superadmin/' for Superadmin
                    else:
                        return JsonResponse({'error': 'Invalid role.'}, status=403)

            return JsonResponse({'error': 'Invalid credentials.'}, status=401)

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

@csrf_exempt
def log_inactivity(request):
    if request.method == 'POST':
        try:
            # Parse the incoming JSON data
            data = json.loads(request.body)
            logout_time = data.get('logout_time')  # Inactivity logout time
            auto_logout = data.get('auto_logout', False)

            # Ensure the user is authenticated before logging the inactivity event
            if request.session.get('email'):  # Check if the user is logged in
                email = request.session.get('email')
                current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # Log the inactivity event in the Google Sheet
                append_or_update_sheet(
                    email=email,
                    event_type='Auto Logout' if auto_logout else 'Logout',
                    spreadsheet_id='1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE',
                    range_name='login!A:AP',
                    service_account_file=GOOGLE_CREDENTIALS_PATH
                )
                return JsonResponse({'status': 'success', 'message': 'Inactivity logged.'})
            else:
                return JsonResponse({'status': 'error', 'message': 'User not logged in.'}, status=401)

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method.'}, status=400)






  # request.session.flush()

@csrf_exempt
def logout(request):
    if not request.session.get('email'):  # Check if the user is logged in
        # Redirect to the login page if no session exists
        return redirect('DjangoHUDApp:pageLogin')

    if request.method in ['POST', 'GET']:
        try:
            email = request.session.get('email', 'Unknown')  # Get email from the session

            # Log the logout event in Google Sheets
            append_or_update_sheet(
                email=email,
                event_type='Logout',
                spreadsheet_id='1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE',
                range_name='login!A:AP',
                service_account_file=GOOGLE_CREDENTIALS_PATH
            )
            # Call the update_monthly_work_time function after logging the logout event
            update_monthly_work_time(SPREADSHEET_ID, SERVICE_ACCOUNT_FILE)
            update_work_income()
            # Call create_payroll_sheet function
            create_payroll_sheet()


            # Clear the session (logout the user)
            request.session.flush()
            return redirect('DjangoHUDApp:pageLogin')
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Invalid request method.'}, status=405)

def append_or_update_sheet(email, event_type, spreadsheet_id, range_name, service_account_file):
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    credentials = Credentials.from_service_account_file(service_account_file, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)

    current_time = datetime.datetime.now()
    current_date = current_time.strftime('%Y-%m-%d')
    current_time_str = current_time.strftime('%H:%M:%S')

    # Retrieve existing spreadsheet data
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
    values = result.get('values', [])

    # Find the relevant row for the email and date
    row_num, row_data = find_email_date_row(email, current_date, values)

    if event_type == 'Login':
        if row_num:
            # Append a new login/logout pair to the row
            row_index = row_num - 1
            new_pair = f"({current_time_str}, )"
            values[row_index].append(new_pair)

            # Update total break time after login
            total_break_time = calculate_total_break_time(values[row_index])
            previous_break_time = parse_time(values[row_index][2] if len(values[row_index]) > 2 else '0:00:00')
            total_break_time += previous_break_time
            values[row_index][2] = str(total_break_time)
        else:
            # Create a new row for the email and date
            data = [email, current_date, '0:00:00','0:00:00', f"({current_time_str}, )"]
            values.append(data)

    elif event_type == 'Logout':
        if row_num:
            row_index = row_num - 1
            login_logout_pairs = get_login_logout_pairs(values[row_index])

            if login_logout_pairs:
                # Find the last pair with an empty logout time
                updated = False
                for i in range(len(login_logout_pairs) - 1, -1, -1):
                    if login_logout_pairs[i].endswith(", )"):
                        # Update the logout time in the pair
                        updated_pair = login_logout_pairs[i][:-2] + f", {current_time_str})"
                        values[row_index][4 + i] = updated_pair
                        updated = True
                        break

                # Calculate latest break time after logout
                latest_break_time = calculate_total_break_time(values[row_index])
               
                # Get the current break time from column 3
                previous_break_time = parse_time(values[row_index][2] if len(values[row_index]) > 2 else '0:00:00')

                # Add latest break time to previous break time
                total_break_time = latest_break_time + previous_break_time

                # Update total break time in column 3
                values[row_index][2] = str(total_break_time)

                pair_index = len(login_logout_pairs) - 1

                # Calculate latest work time (current logout time - current login time)
                # Calculate the total work time
                total_work_time = calculate_total_work_time(values[row_index], current_time_str)

                # Update total work time in column 4
                values[row_index][3] = str(total_work_time)
                
    # Update the sheet with the modified values
    body = {'values': values}
    sheet.values().update(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption='RAW',
        body=body
    ).execute()

def calculate_total_work_time(row_data, current_logout_time_str):
    """
    Calculate the total work time for a row by adding the latest work time 
    (current logout time - last login time) to the previous work time.
    """
    login_logout_pairs = get_login_logout_pairs(row_data)

    if not login_logout_pairs:
        return datetime.timedelta()

    # Find the last pair (latest login/logout pair)
    last_pair = login_logout_pairs[-1]

    # Extract login time from the last pair
    login_time_str = last_pair.split(",")[0][1:].strip()  # Remove leading "("
    try:
        login_time = parse_time(login_time_str)
        logout_time = parse_time(current_logout_time_str)  # Current logout time

        # Calculate the latest work time
        latest_work_time = logout_time - login_time

        # Get the previous work time from column 4
        previous_work_time = parse_time(row_data[3] if len(row_data) > 3 else '0:00:00')

        # Add latest work time to previous work time
        total_work_time = latest_work_time + previous_work_time

        return total_work_time
    except ValueError as e:
        return datetime.timedelta()

def update_monthly_work_time(spreadsheet_id, service_account_file):
    """
    Calculate total working time for each month and update the 'work_time' sheet.
    Format each month's column as HH:MM:SS Hr (X days), where X is rounded to the nearest 0.5.
    """
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    credentials = Credentials.from_service_account_file(service_account_file, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)

    # Retrieve data from the 'login' sheet
    sheet = service.spreadsheets()
    login_range = 'login!A:AP'
    result = sheet.values().get(spreadsheetId=spreadsheet_id, range=login_range).execute()
    values = result.get('values', [])

    # Skip the header row
    if values:
        values = values[1:]

    # Create a dictionary to store total work time per email and per month
    work_time_dict = {}

    # Process each row to calculate the total work time for each month
    for row in values:
        if len(row) < 4:  # Skip rows with insufficient data
            continue

        email = row[0]
        work_time_str = row[3]  # Column 4 is the total work time (assumed format HH:MM:SS)

        # Validate and parse the work time
        if not is_valid_time_format(work_time_str):
            continue

        work_time = parse_time(work_time_str)

        # Get the month from the date (column 2, assumed format YYYY-MM-DD)
        if len(row) > 1:
            date_str = row[1]
            try:
                date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d')
                month = date_obj.strftime('%b')  # Get month abbreviation (Jan, Feb, etc.)
            except ValueError:
                continue
        else:
            continue

        # Update the work time for the corresponding email and month
        if email not in work_time_dict:
            work_time_dict[email] = {month: work_time}
        else:
            if month in work_time_dict[email]:
                work_time_dict[email][month] += work_time
            else:
                work_time_dict[email][month] = work_time

    # Retrieve data from the 'profile' sheet to map emails to emp_ids
    profile_range = 'profile!A:AP'
    result = sheet.values().get(spreadsheetId=spreadsheet_id, range=profile_range).execute()
    profile_values = result.get('values', [])

    # Create a dictionary to map emails to emp_ids (email is in column 2, emp_id is in column 8)
    email_to_emp_id = {}
    for row in profile_values[1:]:  # Skip the header row
        if len(row) >= 8:
            email = row[1]  # Email is in column 2 (index 1)
            emp_id = row[7]  # emp_id is in column 8 (index 7)
            email_to_emp_id[email] = emp_id

    # Prepare the data to update the 'work_time' sheet
    work_time_data = []

    # First row will be the header
    header = ['Email', 'Emp_ID', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    work_time_data.append(header)

    for email, months in work_time_dict.items():
        row = [email, email_to_emp_id.get(email, '')]  # Add emp_id (or empty if not found)
        for month in ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']:
            # Get the total work time for the month or '0:00:00' if no data
            total_work_time = months.get(month, datetime.timedelta())
            hours = total_work_time.total_seconds() // 3600
            minutes = (total_work_time.total_seconds() % 3600) // 60
            seconds = total_work_time.total_seconds() % 60

            # Calculate the number of days (assuming 9 hours per day) and round to the nearest 0.5
            raw_days = hours / 9
            rounded_days = round(raw_days * 2) / 2  # Round to the nearest 0.5

            # Format the time as HH:MM:SS Hr (X days)
            formatted_time = f"{int(hours):02}:{int(minutes):02}:{int(seconds):02} Hr ({rounded_days} days)"
            row.append(formatted_time)

        work_time_data.append(row)

    # Update the 'work_time' sheet with the calculated data
    work_time_range = 'work_time!A:O'
    body = {'values': work_time_data}
    sheet.values().update(
        spreadsheetId=spreadsheet_id,
        range=work_time_range,
        valueInputOption='RAW',
        body=body
    ).execute()

def parse_time(time_str):
    """Parse time string HH:MM:SS into a timedelta object."""
    time_parts = time_str.split(":")
    return datetime.timedelta(hours=int(time_parts[0]), minutes=int(time_parts[1]), seconds=int(time_parts[2]))

def is_valid_time_format(time_str):
    """Check if a string is in the valid HH:MM:SS format."""
    try:
        datetime.datetime.strptime(time_str, '%H:%M:%S')
        return True
    except ValueError:
        return False

def get_login_logout_pairs(row_data):
    """Extract all login/logout pairs (starting from column 4) in the row."""
    return [cell for cell in row_data[4:] if cell.startswith("(") and cell.endswith(")")]

def calculate_total_break_time(row_data):
    """Calculate the latest break time between logout and next login times."""
    login_logout_pairs = get_login_logout_pairs(row_data)
    total_break_time = datetime.timedelta()

    if len(login_logout_pairs) < 2:
        return total_break_time

    for i in range(len(login_logout_pairs) - 1):
        # Extract logout time from the current pair (pair i)
        current_pair = login_logout_pairs[i]
        current_logout_time_str = current_pair.split(", ")[-1][:-1].strip()  # Remove trailing ")"

        # Extract login time from the next pair (pair i + 1)
        next_pair = login_logout_pairs[i + 1]
        next_login_time_str = next_pair.split(", ")[0][1:].strip()  # Remove leading "("

        if current_logout_time_str and next_login_time_str:
            try:
                # Convert strings to datetime objects
                current_logout_time = datetime.datetime.strptime(current_logout_time_str, '%H:%M:%S')
                next_login_time = datetime.datetime.strptime(next_login_time_str, '%H:%M:%S')

                # Calculate the break time (difference between logout and next login)
                break_duration = next_login_time - current_logout_time
                if break_duration > datetime.timedelta():  # Only add positive durations
                    total_break_time += break_duration
            except ValueError as e:
                print(f"Error parsing times: {e}")

    return total_break_time

def parse_time(time_str):
    """Parse time string HH:MM:SS into a timedelta object."""
    time_parts = time_str.split(":")
    return datetime.timedelta(hours=int(time_parts[0]), minutes=int(time_parts[1]), seconds=int(time_parts[2]))

def find_email_date_row(email, current_date, values):
    """Find the row for the given email and date."""
    for row_num, row in enumerate(values, start=1):
        if row and row[0] == email and row[1] == current_date:
            return row_num, row
    return None, None

def validate_token(request):
    token = request.session.get('jwt_token')
    if token:
        try:
            SECRET_KEY = 'django-insecure-6#97(6ryq6m!i3(&h&@ah(0o*$9*$&386^^b%b#zow1+y=0i1z'
            decoded_token = decode(token,SECRET_KEY, algorithms=['HS256'])
            return decoded_token  # Token is valid
        except ExpiredSignatureError:
            request.session.flush()  # Clear expired session
            return None
        except InvalidTokenError:
            return None
    return None

#=============================================================================================================
# Configure logger
logger = logging.getLogger(__name__)
#----==================== Role Based Access ===================------------------
'''
def manager_or_superadmin_access_required(view_name):
    """
    Decorator to restrict access based on roles:
    - Superadmins have full access.
    - Managers have access to specific forms as granted by superadmin (GET and POST).
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            email = request.session.get('email')
            role, accessible_views = None, {}

            if email:
                # Fetch user data from Google Sheet
                try:
                    sheet_data = get_sheet_data()  # Replace with actual data-fetching function

                    # Parse user data
                    for row in sheet_data[1:]:  # Skip header row
                        row = row + [''] * (37 - len(row))  # Normalize row length
                        if email.strip() == row[1].strip():
                            role = row[14].strip()
                            column_data = row[36].strip()

                            if column_data:
                                try:
                                    column_data = column_data.replace('True', 'true').replace('False', 'false')
                                    accessible_views = json.loads(column_data)
                                except json.JSONDecodeError:
                                    accessible_views = {}
                            break
                except Exception as fetch_error:
                    print(f"Error fetching Google Sheet data: {fetch_error}")
                    return HttpResponseForbidden("Unable to verify access permissions.")

            # Grant full access to superadmin
            if role and role.lower() == 'superadmin':
                return view_func(request, *args, **kwargs)

            # Check manager access
            elif role and role.lower() in ['manager','user']:
                if accessible_views.get(view_name, False):  # If the manager has permission for this view
                    return view_func(request, *args, **kwargs)
                else:
                    return HttpResponseForbidden("You do not have access to this form. Contact the superadmin.")

            # Default response for unauthorized users
            return HttpResponseForbidden("You cannot access this page.")

        return wrapper
    return decorator
    '''

'''
def manager_or_superadmin_required(view_func):
    """Decorator to restrict access to admins or superadmins only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check if the user is logged in and has the required role
        email = request.session.get('email')
        role = None
        if email:
            # Fetch data from Google Sheet to validate the user's role
            sheet_data = get_sheet_data()
            for row in sheet_data[1:]:  # Skip header row
                if email.strip() == row[1].strip():  # Match email
                    role = row[14].strip()  # Assuming role is at column 14
                    break
        
        if role and role.lower() in ['manager', 'superadmin']:
            return view_func(request, *args, **kwargs)
        else:
            # Deny access for non-admins or non-superadmins
            return HttpResponseForbidden("You do not have permission to access this page.")
    
    return wrapper

def user_or_superadmin_required(view_func):
    """Decorator to restrict access to admins or superadmins only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check if the user is logged in and has the required role
        email = request.session.get('email')
        role = None
        if email:
            # Fetch data from Google Sheet to validate the user's role
            sheet_data = get_sheet_data()
            for row in sheet_data[1:]:  # Skip header row
                if email.strip() == row[1].strip():  # Match email
                    role = row[14].strip()  # Assuming role is at column 14
                    break
        
        if role and role.lower() in ['user', 'superadmin']:
            return view_func(request, *args, **kwargs)
        else:
            # Deny access for non-admins or non-superadmins
            return HttpResponseForbidden("You do not have permission to access this page.")
    
    return wrapper

def trainer_or_superadmin_required(view_func):
    """Decorator to restrict access to admins or superadmins only."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        # Check if the user is logged in and has the required role
        email = request.session.get('email')
        role = None
        if email:
            # Fetch data from Google Sheet to validate the user's role
            sheet_data = get_sheet_data()
            for row in sheet_data[1:]:  # Skip header row
                if email.strip() == row[1].strip():  # Match email
                    role = row[14].strip()  # Assuming role is at column 14
                    break
        
        if role and role.lower() in ['trainer', 'superadmin']:
            return view_func(request, *args, **kwargs)
        else:
            # Deny access for non-admins or non-superadmins
            return HttpResponseForbidden("You do not have permission to access this page.")
    
    return wrapper
'''
#--------========================================================-------------------

#========================= Forms View ======================================================

#=================== organization-data-list =================================

SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

#---=================== Global Functions ========================-------------

def get_google_sheets_client():
    """Returns the Google Sheets client."""
    try:
        creds = ServiceAccountCredentials.from_json_keyfile_name(
            'DjangoHUDApp/credentials/google_credentials.json',
            [
                "https://www.googleapis.com/auth/spreadsheets",
                "https://www.googleapis.com/auth/drive",
            ],
        )
        client = gspread.authorize(creds)
        sheet = client.open_by_url(
            "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=2024647455#gid=2024647455"
        )
        worksheet_name = "campus_training"  # Replace with your sheet's name
        worksheet = sheet.worksheet(worksheet_name)  # Access by name instead of index
        return worksheet
    except Exception as e:
        logger.error("Error obtaining Google Sheets client: %s", e)
        raise

def make_request_with_retries(request_func, retries=10, delay=1):
        """Retry API requests with exponential backoff."""
        for i in range(retries):
            try:
                return request_func()
            except HttpError as err:
                if err.resp.status == 429:  # Rate limit exceeded
                    wait_time = delay * (2 ** i)  # Exponential backoff
                    logger.warning(f"Rate limit exceeded. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Max retries reached, request failed.")
    
#=======================================================================================

@csrf_protect
# @manager_or_superadmin_access_required(view_name="campus_training")
def organization_data_list(request):
    
    """
    Handles Google Sheets integration, including form submissions, auto-save requests,
    and rendering data for placement training.
    """

    def popup_filter(request):
        """Checks if the popup should be displayed based on session email, role, and Google Sheets data."""
        try:
            # Retrieve Google Sheets data
            worksheet = make_request_with_retries(lambda: get_google_sheets_client())
            rows = worksheet.get_all_values()  # First sheet
            rows2 = get_sheet_data()  # Second sheet for roles

            if rows:
                current_email = request.session.get('email', '')  # Session email
                user_role = None
                matching_row_id = None

                # Determine the role of the current email from the second sheet
                for row in rows2[1:]:  # Skip header in rows2
                    if len(row) > 14 and row[1] == current_email:  # Check enough columns and match email
                        user_role = row[14]  # Role is in the 15th column
                        break

                # Check if the role is either 'manager' or 'superadmin'
                if user_role not in ["manager", "user"]:
                    return False

                # Find the row where the session email matches the 25th column
                for index, row in enumerate(rows[1:], start=1):  # Skip header row and start row count from 1
                    if len(row) >= 27 and row[26] == current_email and row[11].lower().strip() == 'fixed appointment':  # 25th column index is 26 (0-indexed)
                        matching_row_id = row[19]  # row_id is in the 19th column (index 18)

                        # Check the condition for the 27th column
                        if len(row) >= 28 and row[27] != 'yes':  # 27th column index is 26 (0-indexed)
                            return matching_row_id  # Return the row_id if the condition is met
                        else:
                            return False  # Do not display the popup if the 27th column is 'yes'

                # If no matching row is found
                return False

        except Exception as e:
            logger.error("Error retrieving Google Sheets data for popup: %s", e)
            return False

    def validate_phone_email_uniqueness(phone_no, email):
        """
        Validates that the phone number starts with 6, 7, 8, or 9 and that 
        both the phone number and email are unique in the Google Sheet.
        """
        # Regular expression to check if the phone number starts with 6, 7, 8, or 9
        phone_pattern = r'^[6-9]\d{9}$'

        if not re.match(phone_pattern, phone_no):
            raise ValidationError(f"The phone number '{phone_no}' is invalid. It must start with 6, 7, 8, or 9 and be 10 digits long.")

        try:
            worksheet = make_request_with_retries(get_google_sheets_client)
            all_rows = worksheet.get_all_values()

            for row in all_rows[1:]:  # Skip the header row
                # Assuming phone number is in the 4th column and email is in the 5th column
                if row[3].strip() == phone_no:
                    raise ValidationError(f"The phone number '{phone_no}' is already in use.")
                if row[4].strip().lower() == email.lower():
                    raise ValidationError(f"The email '{email}' is already in use.")
        except Exception as e:
            logger.error("Error during validation: %s", e)
            raise ValidationError("An error occurred during validation.'Your phone_no and email must be unique', Please try again.")

    def get_spreadsheet_data_from_sheets():
        try:
            # Get the worksheet and rows
            worksheet = make_request_with_retries(lambda: get_google_sheets_client())
            rows = worksheet.get_all_values()
            rows2 = get_sheet_data()  # Fetch the second sheet for roles

            if rows:
                header = rows[0]  # Extract header
                current_email = request.session.get('email', '')  # Get current email for filtering
                user_role = None

                # Check the role of current_email in the second sheet (rows2)
                for row in rows2[1:]:  # Skip the header row in rows2
                    if len(row) > 14 and row[1] == current_email:  # Ensure the row has enough columns
                        user_role = row[14]  # Assuming role is in column 15 (index 14)
                        break

                # Prepare data based on user role
                data = []
                for row in rows[1:]:  # Skip the header row
                    if len(row) >= 19 and row[18].strip() != '1':  # Exclude deleted records
                        row_data = dict(zip(header, parse_dropdown_values(row)))
                        row_data['assigned_to'] = row[26] if len(row) > 26 else ''  # Explicitly handle assigned_to

                        # Role-based filtering
                        if user_role in ["User", "Co-ordinator"]:
                            if row[20] == current_email and row[26] == current_email:  # Match assigned_to and email
                                data.append(row_data)
                        else:  # Admin or other roles
                            data.append(row_data)

                # Cache the filtered data
                cache.set('spreadsheet_data', data, timeout=600)  # Cache for 10 minutes
                return data

            return []

        except Exception as e:
            logger.error("Error retrieving Google Sheets data: %s", e)
            return []

    def parse_dropdown_values(row):
        """Parse dropdown values and return the cleaned row."""
        parsed_row = []
        for cell in row:
            # If the cell contains a dropdown value, handle it
            if isinstance(cell, list):  # Dropdown values in Google Sheets API are often returned as lists
                parsed_row.append(cell[0] if cell else '')  # Use the first value or empty if no value
            else:
                parsed_row.append(cell)  # Otherwise, keep the cell as is
        return parsed_row

    def get_spreadsheet_data(bypass_cache=True):
        """Retrieve data, optionally bypassing cache."""
        if not bypass_cache:
            cached_data = cache.get('spreadsheet_data')
            if cached_data:
                return cached_data

        data = get_spreadsheet_data_from_sheets()
        cache.set('spreadsheet_data', data, timeout=60 * 10)  # Cache for 10 minutes
        return data

    def get_assigned_to_values():
        """Fetch 'assigned_to' values from the 6th worksheet (index 5) and remove duplicates."""
        assigned_to_values = cache.get('assigned_to_values')

        if not assigned_to_values:
            try:
                creds = ServiceAccountCredentials.from_json_keyfile_name(
                    'DjangoHUDApp/credentials/google_credentials.json',
                    [
                        "https://www.googleapis.com/auth/spreadsheets",
                        "https://www.googleapis.com/auth/drive",
                    ],
                )
                client = gspread.authorize(creds)
                sheet = client.open_by_url(
                    "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=1594158225#gid=1594158225"
                )
                # Fetch the worksheet for sheet(5) (6th worksheet)
                worksheet_name = "profile"
                worksheet = sheet.worksheet(worksheet_name)

                # Fetch all the rows from the worksheet
                all_rows = worksheet.get_all_values()

                # Extract 'assigned_to' values (2nd column), skipping the header row
                assigned_to_values = [row[1] for row in all_rows[1:] if row[1]]  # Skip header and avoid empty values

                # Remove duplicates while preserving the order
                seen = set()
                assigned_to_values = [value for value in assigned_to_values if not (value in seen or seen.add(value))]

                # Cache the values for 10 minutes
                cache.set('assigned_to_values', assigned_to_values, timeout=60 * 10)
            except Exception as e:
                logger.error("Error fetching assigned_to values: %s", e)
                assigned_to_values = []

        return assigned_to_values
    
    def handle_ajax_requests(request):
        """Handles AJAX requests for auto-save, delete, and confirm actions."""
        try:
            # Parse the JSON body of the request
            row_data = json.loads(request.body)
            action = row_data.get('action')

            if action == 'delete':
                record_id = row_data.get('id')
                logger.info(f"Delete request received for record_id: {record_id}")  # Debug log

                worksheet = make_request_with_retries(get_google_sheets_client)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                logger.info(f"Fetched records: {records}")  # Log all records
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                # Try to find the row by matching the ID
                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[19] == record_id), None
                )

                if row_index is not None:
                    # Mark the record as deleted
                    worksheet.update_cell(row_index, 19, "1")  # Mark as deleted in the 'deleted' column

                    # Update email and timestamp in columns 25 and 26
                    current_user_email = request.session.get('email', 'Unknown')
                    current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 25, current_user_email)  # Update email in column 25
                    worksheet.update_cell(row_index, 26, current_time)        # Update timestamp in column 26

                    logger.info(f"Marked record {record_id} as deleted and updated user/email details.")
                    return JsonResponse({'success': True, 'message': 'Row marked as deleted.'})

                logger.warning(f"Record with ID {record_id} not found.")
                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

            elif action == 'autosave':
                record_id = row_data.get('id')  # Get the record ID
                col_index = int(row_data.get('col_index')) + 1  # Google Sheets is 1-indexed
                value = row_data.get('value')  # Get the value to be saved

                worksheet = make_request_with_retries(get_google_sheets_client)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                logger.info(f"Fetched records: {records}")  # Log all records
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                # Find the row index where the record ID matches
                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[19] == record_id), None  # Assuming record_id is in column 20 (index 19)
                )
                if row_index:
                    # Update the specified column
                    worksheet.update_cell(row_index, col_index, value)

                    
                    # Log the submission time and user email
                    submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 23, request.session.get('email', 'Unknown'))  # Update email in column 23
                    worksheet.update_cell(row_index, 24, submission_time)  # Update submission time in column 24

                    return JsonResponse({'success': True, 'message': 'Auto-saved successfully.'})

                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

        except Exception as e:
            logger.error("Error processing AJAX request: %s", e)
            return JsonResponse({'success': False, 'message': str(e)}, status=500)

    def handle_form_submission(request):
        if request.method == 'POST':
            # Create a mutable copy of request.POST
            cleaned_data = request.POST.dict()

            data_to_display = get_spreadsheet_data(bypass_cache=True)

            # Validate phone number and email uniqueness
            phone_no = cleaned_data.get('phone_no')
            email = cleaned_data.get('email')

            try:
                validate_phone_email_uniqueness(phone_no, email)
            except ValidationError as e:
                return JsonResponse({'success': False, 'message': str(e)}, status=400)

            # Update confirmation status based on the form submission or the popup action
            cleaned_data['confirmation'] = 'no'
            cleaned_data['deleted'] = '0'
            submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Set default values for callback, initiated, and follow-up dates to None if not provided by the user
            cleaned_data['callback_date'] = cleaned_data.get('callback_date') or None
            cleaned_data['initiated_date'] = cleaned_data.get('initiated_date') or None
            cleaned_data['followup_date'] = cleaned_data.get('followup_date') or None

            # Capture current date and time for callback, initiated, or followup statuses
            current_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Format as YYYY-MM-DD HH:MM:SS

            if cleaned_data['status'] == 'callback':
                cleaned_data['callback_date'] = current_datetime
            elif cleaned_data['status'] == 'initiated':
                cleaned_data['initiated_date'] = current_datetime
            elif cleaned_data['status'] == 'follow_up':
                cleaned_data['followup_date'] = current_datetime

            try:
                worksheet = make_request_with_retries(get_google_sheets_client)
                current_row_count = len(worksheet.get_all_values()) - 1
                next_id = current_row_count + 1

                worksheet.append_row([ 
                    cleaned_data['org_name'], cleaned_data['spoc_name'], cleaned_data['designation'],
                    cleaned_data['phone_no'], cleaned_data['email'], cleaned_data['address'],
                    cleaned_data['location'], str(cleaned_data['date_of_travel']), cleaned_data['institutions'], cleaned_data['website'], cleaned_data['source_data'],
                    cleaned_data['status'], cleaned_data['feedback'], cleaned_data['remark'],
                    cleaned_data['reference'], 
                    str(cleaned_data['callback_date']), 
                    str(cleaned_data['initiated_date']),
                    str(cleaned_data['followup_date']), cleaned_data['deleted'], next_id,
                    request.session.get('email', 'Unknown'), submission_time,"","","","",cleaned_data['assigned_to'],cleaned_data['confirmation']
                ])

                # Call `update_target_status` function to check closure count and update 29th column
                update_target_status1(cleaned_data['spoc_name'], worksheet)

                update_all_payroll_incentives()

                assigned_to_values = get_assigned_to_values()
                

                data_to_display = get_spreadsheet_data(bypass_cache=True)
                return render(request, 'pages/organization-data-list.html', {'data': data_to_display, 'assigned_to_values': assigned_to_values})

            except Exception as e:
                logger.error("Error storing data: %s", str(e))
                return JsonResponse({'success': False, 'message': 'Error saving data'}, status=500)

        logger.error("Invalid request method or form errors.")
        return JsonResponse({'success': False, 'message': 'Invalid form submission'}, status=400)

    if request.method == 'POST':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return handle_ajax_requests(request)  # Handle AJAX request
        return handle_form_submission(request) 
    
    try:
        data = get_spreadsheet_data() 
    except Exception as e:
        logger.error("Error fetching spreadsheet data: %s", e)
        data = []

    # Check for popup display logic
    popup_display = popup_filter(request)
    row_id = popup_filter(request)
    
    # Fetch the "assigned_to" values from the 2nd column of the Google Sheets
    worksheet = make_request_with_retries(get_google_sheets_client)
    all_rows = worksheet.get_all_values()
    assigned_to_values = get_assigned_to_values()

    data_to_display = [entry for entry in data if entry.get('deleted', '0') == '0']
    
    # Dropdown values for the form
    source_data_values = ["Referral", "Advertisement", "Social Media"]
    status_values = ["no_response", "wrong_response", "callback", "initiated", "follow_up", "demo", "closure", "rejected", "MOU", "Fixed Appointment", "Presentation", "Presentation Completed"]
    feedback_values = ["Not Interested", "Positive", "Negative", "Later", "Not Reachable"]

    return render(request, 'pages/organization-data-list.html', {
        'data': data_to_display,
        'source_data_values': source_data_values,
        'status_values': status_values,
        'feedback_values': feedback_values,
        'assigned_to_values': assigned_to_values,
        "popup_display": popup_display,
        "row_id": row_id,
        "all_rows": all_rows
    })

@csrf_exempt
def update_column1(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            row_id = int(data.get('row_id'))  # The row to update
            column = 28                    # The column to update
            value = 'yes'                   # Value to set

            row_id += 1
            # Access Google Sheets
            worksheet = make_request_with_retries(lambda: get_google_sheets_client())

            # Update the specific cell in the sheet
            worksheet.update_cell(row_id, column, value)

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def update_target_status1(spoc_name, worksheet):
    """
    Checks if the closure count for the given name exceeds 5 and updates the
    29th column to 'target_archieved' and 30th column to '1000' for closures beyond the first 5.
    Also updates the 29th and 30th columns if the 18th column value is 0.
    """
    try:
        records = worksheet.get_all_values()
        closure_count = 0

        # Iterate through all rows to count closures and find rows to update
        for index, row in enumerate(records):
            if row[1] == spoc_name and row[11] == 'closure':  # Check name and closure status
                closure_count += 1
                
                # If closure_count exceeds 5 or row[18] == 0, update the 29th and 30th columns
                if closure_count > 5 and row[18] == '0':  # Note: row[18] is a string in get_all_values()
                    worksheet.update_cell(index + 1, 29, 'target_archieved')  # Update the 29th column
                    worksheet.update_cell(index + 1, 30, '1000')  # Update the 30th column

        logger.info(f"Updated 'target_archieved' for {spoc_name} for closures beyond 5 or where column 18 is 0.")
    except Exception as e:
        logger.error(f"Error in update_target_status1: {str(e)}")

 # Set up Google Sheets API authentication

#==========================================================

#===================== placement_training_view =================================
SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

#---=================== Global Functions ========================-------------

def make_request_with_retries(request_func, retries=10, delay=1):
        """Retry API requests with exponential backoff."""
        for i in range(retries):
            try:
                return request_func()
            except HttpError as err:
                if err.resp.status == 429:  # Rate limit exceeded
                    wait_time = delay * (2 ** i)  # Exponential backoff
                    logger.warning(f"Rate limit exceeded. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Max retries reached, request failed.")

def get_google_sheets_client2():
        """Returns the Google Sheets client."""
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                'DjangoHUDApp/credentials/google_credentials.json',
                [
                    "https://www.googleapis.com/auth/spreadsheets",
                    "https://www.googleapis.com/auth/drive",
                ],
            )
            client = gspread.authorize(creds)
            sheet = client.open_by_url(
                "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=1150146711#gid=1150146711"
            )
            worksheet_name = "placement_training"
            worksheet = sheet.worksheet(worksheet_name)
            return worksheet
        except Exception as e:
            logger.error("Error obtaining Google Sheets client: %s", e)
            raise

#=======================================================================================

@csrf_protect
# @manager_or_superadmin_access_required(view_name="placement_training")
def placement_training_view(request):
    """
    Handles Google Sheets integration, including form submissions, auto-save requests,
    and rendering data for placement training.
    """

    def popup_filter(request):
        """Checks if the popup should be displayed based on session email, role, and Google Sheets data."""
        try:
            # Retrieve Google Sheets data
            worksheet = make_request_with_retries(lambda: get_google_sheets_client2())
            rows = worksheet.get_all_values()  # First sheet
            rows2 = get_sheet_data()  # Second sheet for roles

            if rows:
                current_email = request.session.get('email', '')  # Session email
                user_role = None
                matching_row_id = None

                # Determine the role of the current email from the second sheet
                for row in rows2[1:]:  # Skip header in rows2
                    if len(row) > 14 and row[1] == current_email:  # Check enough columns and match email
                        user_role = row[14]  # Role is in the 15th column
                        break

                # Check if the role is either 'manager' or 'superadmin'
                if user_role not in ["manager", "user"]:
                    return False

                # Find the row where the session email matches the 25th column
                for index, row in enumerate(rows[1:], start=1):  # Skip header row and start row count from 1
                    if len(row) >= 28 and row[26] == current_email and row[11].lower().strip() == 'fixed appointment':  # 25th column index is 26 (0-indexed)
                        matching_row_id = row[19]  # row_id is in the 19th column (index 18)

                        # Check the condition for the 27th column
                        if len(row) >= 28 and row[27] != 'yes':  # 27th column index is 26 (0-indexed)
                            return matching_row_id  # Return the row_id if the condition is met
                        else:
                            return False  # Do not display the popup if the 27th column is 'yes'

                # If no matching row is found
                return False

        except Exception as e:
            logger.error("Error retrieving Google Sheets data for popup: %s", e)
            return False

    
    def validate_phone_email_uniqueness(phone_no, email):
        """
        Validates that the phone number starts with 6, 7, 8, or 9 and that 
        both the phone number and email are unique in the Google Sheet.
        """
        # Regular expression to check if the phone number starts with 6, 7, 8, or 9
        phone_pattern = r'^[6-9]\d{9}$'

        if not re.match(phone_pattern, phone_no):
            raise ValidationError(f"The phone number '{phone_no}' is invalid. It must start with 6, 7, 8, or 9 and be 10 digits long.")

        try:
            worksheet = make_request_with_retries(get_google_sheets_client2)
            all_rows = worksheet.get_all_values()

            for row in all_rows[1:]:  # Skip the header row
                # Assuming phone number is in the 4th column and email is in the 5th column
                if row[3].strip() == phone_no:
                    raise ValidationError(f"The phone number '{phone_no}' is already in use.")
                if row[4].strip().lower() == email.lower():
                    raise ValidationError(f"The email '{email}' is already in use.")
        except Exception as e:
            logger.error("Error during validation: %s", e)
            raise ValidationError("An error occurred during validation.'Your phone_no and email must be unique', Please try again.")

    def get_spreadsheet_data_from_sheets():
        """Fetch data from Google Sheets and filter out deleted records."""
        try:
            worksheet = make_request_with_retries(lambda: get_google_sheets_client2())
            rows = worksheet.get_all_values()
            # Fetch the second sheet using get_sheet_data() for checking the role of current_email
            rows2 = get_sheet_data()
            
            if rows:
                header = rows[0]
                current_email = request.session.get('email', '')  # For filtering
                user_role = None
                
                # Check the role of current_email in the second sheet (rows2)
                for row in rows2[1:]:  # Skipping the header row in rows2
                    if len(row) > 14 and row[1] == current_email:  # Ensure the row has enough columns
                        user_role = row[14]  # Assuming role is in column 15 (index 14)
                        break
            
                # If role is "User" or "Co-ordinator", apply specific filtering
                data = []
                for row in rows[1:]:  # Skip the header row
                    if len(row) >= 19 and row[18].strip() != '1':  # Exclude deleted records
                        row_data = dict(zip(header, parse_dropdown_values(row)))
                        row_data['assigned_to'] = row[26] if len(row) > 26 else ''  # Explicitly handle assigned_to

                        # Role-based filtering
                        if user_role in ["User", "Co-ordinator"]:
                            if row[20] == current_email and row[26] == current_email:  # Match assigned_to and email
                                data.append(row_data)
                        else:  # Admin or other roles
                            data.append(row_data)

                # Cache the filtered data
                cache.set('spreadsheet_data', data, timeout=600)  # Cache for 10 minutes
                return data
            return []
    
        except Exception as e:
            logger.error("Error retrieving Google Sheets data: %s", e)
            return []
        
    def parse_dropdown_values(row):
        """Parse dropdown values and return the cleaned row."""
        parsed_row = []
        for cell in row:
            # If the cell contains a dropdown value, handle it
            if isinstance(cell, list):  # Dropdown values in Google Sheets API are often returned as lists
                parsed_row.append(cell[0] if cell else '')  # Use the first value or empty if no value
            else:
                parsed_row.append(cell)  # Otherwise, keep the cell as is
        return parsed_row    

    def get_spreadsheet_data(bypass_cache=True):
        """Retrieve data, optionally bypassing cache."""
        if not bypass_cache:
            cached_data = cache.get('spreadsheet_data')
            if cached_data:
                return cached_data

        data = get_spreadsheet_data_from_sheets()
        cache.set('spreadsheet_data', data, timeout=60 * 10)  # Cache for 10 minutes
        return data

    def get_assigned_to_values():
        """Fetch 'assigned_to' values from the 6th worksheet (index 5) and remove duplicates."""
        assigned_to_values = cache.get('assigned_to_values')

        if not assigned_to_values:
            try:
                creds = ServiceAccountCredentials.from_json_keyfile_name(
                    'DjangoHUDApp/credentials/google_credentials.json',
                    [
                        "https://www.googleapis.com/auth/spreadsheets",
                        "https://www.googleapis.com/auth/drive",
                    ],
                )
                client = gspread.authorize(creds)
                sheet = client.open_by_url(
                    "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=1594158225#gid=1594158225"
                )
                # Fetch the worksheet for sheet(5) (6th worksheet)
                worksheet_name = "profile"
                worksheet = sheet.worksheet(worksheet_name)

                # Fetch all the rows from the worksheet
                all_rows = worksheet.get_all_values()

                # Extract 'assigned_to' values (2nd column), skipping the header row
                assigned_to_values = [row[1] for row in all_rows[1:] if row[1]]  # Skip header and avoid empty values

                # Remove duplicates while preserving the order
                seen = set()
                assigned_to_values = [value for value in assigned_to_values if not (value in seen or seen.add(value))]

                # Cache the values for 10 minutes
                cache.set('assigned_to_values', assigned_to_values, timeout=60 * 10)
            except Exception as e:
                logger.error("Error fetching assigned_to values: %s", e)
                assigned_to_values = []

        return assigned_to_values

    
    def handle_ajax_requests(request):
        """Handles AJAX requests for auto-save, delete, and confirm actions."""
        try:
            # Parse the JSON body of the request
            row_data = json.loads(request.body)
            action = row_data.get('action')

            if action == 'delete':
                record_id = row_data.get('id')
                logger.info(f"Delete request received for record_id: {record_id}")  # Debug log

                worksheet = make_request_with_retries(get_google_sheets_client2)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                logger.info(f"Fetched records: {records}")  # Log all records
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                # Try to find the row by matching the ID
                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[19] == record_id), None
                )

                if row_index is not None:
                    # Mark the record as deleted
                    worksheet.update_cell(row_index, 19, "1")  # Mark as deleted in the 'deleted' column

                    # Update email and timestamp in columns 25 and 26
                    current_user_email = request.session.get('email', 'Unknown')
                    current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 25, current_user_email)  # Update email in column 25
                    worksheet.update_cell(row_index, 26, current_time)        # Update timestamp in column 26

                    logger.info(f"Marked record {record_id} as deleted and updated user/email details.")
                    return JsonResponse({'success': True, 'message': 'Row marked as deleted.'})

                logger.warning(f"Record with ID {record_id} not found.")
                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

            elif action == 'autosave':
                record_id = row_data.get('id')
                col_index = int(row_data.get('col_index')) + 1  # Google Sheets is 1-indexed
                value = row_data.get('value')

                worksheet = make_request_with_retries(get_google_sheets_client2)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                logger.info(f"Fetched records: {records}")  # Log all records
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[19] == record_id), None
                )
                if row_index:
                    worksheet.update_cell(row_index, col_index, value)
                    submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 23, request.session.get('email', 'Unknown'))
                    worksheet.update_cell(row_index, 24, submission_time)
                    return JsonResponse({'success': True, 'message': 'Auto-saved successfully.'})

                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)
            
        except Exception as e:
            logger.error("Error processing AJAX request: %s", e)
            return JsonResponse({'success': False, 'message': str(e)}, status=500)

    def handle_form_submission(request):
        if request.method == 'POST':
            # Create a mutable copy of request.POST
            cleaned_data = request.POST.dict()

            # Validate phone number and email uniqueness
            phone_no = cleaned_data.get('phone_no')
            email = cleaned_data.get('email')

            try:
                validate_phone_email_uniqueness(phone_no, email)
            except ValidationError as e:
                return JsonResponse({'success': False, 'message': str(e)}, status=400)

            # Set default values for confirmation and deleted status
            cleaned_data['confirmation'] = 'no'
            cleaned_data['deleted'] = '0'
            submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Set default values for callback, initiated, and follow-up dates to None if not provided by the user
            cleaned_data['callback_date'] = cleaned_data.get('callback_date') or None
            cleaned_data['initiated_date'] = cleaned_data.get('initiated_date') or None
            cleaned_data['followup_date'] = cleaned_data.get('followup_date') or None

            # Capture current date and time for callback, initiated, or followup statuses
            current_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Format as YYYY-MM-DD HH:MM:SS
    
            if cleaned_data['status'] == 'callback':
                cleaned_data['callback_date'] = current_datetime
            elif cleaned_data['status'] == 'initiated':
                cleaned_data['initiated_date'] = current_datetime
            elif cleaned_data['status'] == 'follow_up':
                cleaned_data['followup_date'] = current_datetime

            try:
                worksheet = make_request_with_retries(get_google_sheets_client2)
                current_row_count = len(worksheet.get_all_values()) - 1
                next_id = current_row_count + 1

                # Append row to Google Sheets
                worksheet.append_row([
                    cleaned_data['org_name'], cleaned_data['spoc_name'], cleaned_data['designation'],
                    cleaned_data['phone_no'], cleaned_data['email'], cleaned_data['address'],
                    cleaned_data['location'], str(cleaned_data.get('date_of_travel')), 
                    cleaned_data['institutions'], cleaned_data['website'], cleaned_data['source_data'],
                    cleaned_data['status'], cleaned_data['feedback'], cleaned_data['remark'],
                    cleaned_data['reference'], 
                    str(cleaned_data['callback_date']), 
                    str(cleaned_data['initiated_date']),
                    str(cleaned_data['followup_date']), 
                    cleaned_data['deleted'], next_id,
                    request.session.get('email', 'Unknown'), submission_time, "", "", "", "", 
                    cleaned_data['assigned_to'], cleaned_data['confirmation']
                ])

                # Call `update_target_status` function to check closure count and update the column
                update_target_status2(cleaned_data['spoc_name'], worksheet)

                update_all_payroll_incentives()

                assigned_to_values = get_assigned_to_values()

                data_to_display = get_spreadsheet_data(bypass_cache=True)
                return render(request, 'pages/placement_training.html', {'data': data_to_display,'assigned_to_values':assigned_to_values})

            except Exception as e:
                logger.error("Error storing data: %s", str(e))
                return JsonResponse({'success': False, 'message': 'Error saving data'}, status=500)

        logger.error("Invalid request method or form errors.")
        return JsonResponse({'success': False, 'message': 'Invalid form submission'}, status=400)

    if request.method == 'POST':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return handle_ajax_requests(request)
        return handle_form_submission(request)
    
    try:
        # Fetch the spreadsheet data
        data = get_spreadsheet_data()
    except Exception as e:
        logger.error("Error fetching spreadsheet data: %s", e)
        data = []

    # Check for popup display logic
    popup_display = popup_filter(request)
    row_id = popup_filter(request)

    # Fetch the "assigned_to" values from the 2nd column of the Google Sheets
    worksheet = make_request_with_retries(get_google_sheets_client2)
    all_rows = worksheet.get_all_values()
    assigned_to_values = get_assigned_to_values()

    data_to_display = [entry for entry in data if entry.get('deleted', '0') == '0']
    
    return render(request, 'pages/placement_training.html', {
        'data': data_to_display,
        'assigned_to_values': assigned_to_values,  # Pass this to the template
        "popup_display": popup_display,
        "row_id": row_id,
    })

@csrf_exempt
def update_column2(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            row_id = int(data.get('row_id'))  # The row to update
            column = 28                     # The column to update
            value = 'yes'                   # Value to set

            row_id += 1
            # Access Google Sheets
            worksheet = make_request_with_retries(lambda: get_google_sheets_client2())

            # Update the specific cell in the sheet
            worksheet.update_cell(row_id, column, value)

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def update_target_status2(spoc_name, worksheet):
    """
    Checks if the closure count for the given name exceeds 5 and updates the
    29th column to 'target_archieved' and 30th column to '1000' for closures beyond the first 5.
    """
    try:
        records = worksheet.get_all_values()
        closure_count = 0

        # Iterate through all rows to count closures and find rows to update
        for index, row in enumerate(records):
            if row[1] == spoc_name and row[11] == 'closure':  # Check name and closure status
                closure_count += 1
                
                # If closure_count exceeds 5, update the 29th and 30th columns
                if closure_count > 5 and row[18] == '0':
                    worksheet.update_cell(index + 1, 29, 'target_archieved')  # Update the 29th column
                    worksheet.update_cell(index + 1, 30, '1000')  # Update the 30th column

        logger.info(f"Updated 'target_archieved' for {spoc_name} for closures beyond 5.")
    except Exception as e:
        logger.error(f"Error in update_target_status1: {str(e)}")

#===============================================================================

#================= training_data_view ==========================================
# Google Sheets authorization scope

SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

#================= Global Functions ======================================

def get_google_sheets_client3():
        """Returns the Google Sheets client."""
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                'DjangoHUDApp/credentials/google_credentials.json',
                [
                    "https://www.googleapis.com/auth/spreadsheets",
                    "https://www.googleapis.com/auth/drive",
                ],
            )
            client = gspread.authorize(creds)
            sheet = client.open_by_url(
                "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=1607700667#gid=1607700667"
            )
            worksheet_name = "lateral_training"
            worksheet = sheet.worksheet(worksheet_name)
            return worksheet
        except Exception as e:
            logger.error("Error obtaining Google Sheets client: %s", e)
            raise

def make_request_with_retries(request_func, retries=10, delay=1):
        """Retry API requests with exponential backoff."""
        for i in range(retries):
            try:
                return request_func()
            except HttpError as err:
                if err.resp.status == 429:  # Rate limit exceeded
                    wait_time = delay * (2 ** i)  # Exponential backoff
                    logger.warning(f"Rate limit exceeded. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Max retries reached, request failed.")

#=============================================================================

@csrf_protect
#@manager_or_superadmin_access_required(view_name="lateral_training")
def training_data_view(request):
    """
    Handles Google Sheets integration, including form submissions, auto-save requests,
    and rendering data for placement training.
    """
    def popup_filter(request):
        """Checks if the popup should be displayed based on session email, role, and Google Sheets data."""
        try:
            # Retrieve Google Sheets data
            worksheet = make_request_with_retries(lambda: get_google_sheets_client3())
            rows = worksheet.get_all_values()  # First sheet
            rows2 = get_sheet_data()  # Second sheet for roles

            if rows:
                current_email = request.session.get('email', '')  # Session email
                user_role = None
                matching_row_id = None

                # Determine the role of the current email from the second sheet
                for row in rows2[1:]:  # Skip header in rows2
                    if len(row) > 14 and row[1] == current_email:  # Check enough columns and match email
                        user_role = row[14]  # Role is in the 15th column
                        break

                # Check if the role is either 'manager' or 'superadmin'
                if user_role not in ["manager", ""]:
                    return False
                
                # Find the row where the session email matches the 25th column
                for index, row in enumerate(rows[1:], start=1):  # Skip header row and start row count from 1
                    if len(row) >= 20 and row[19] == current_email and row[7].lower().strip() == 'fixed appointment':  # 25th column index is 26 (0-indexed)
                        matching_row_id = row[12]  # row_id is in the 19th column (index 18)

                        # Check the condition for the 27th column
                        if len(row) >= 21 and row[20] != 'yes':  # 27th column index is 26 (0-indexed)
                            return matching_row_id  # Return the row_id if the condition is met
                        else:
                            return False  # Do not display the popup if the 27th column is 'yes'

                # If no matching row is found
                return False

        except Exception as e:
            logger.error("Error retrieving Google Sheets data for popup: %s", e)
            return False

    
    def convert_datetime_to_str(date_obj):
        """Converts datetime or date object to string."""
        if isinstance(date_obj, (datetime.datetime, datetime.date)):
            return date_obj.strftime('%Y-%m-%d %H:%M:%S')
        elif date_obj is None:
            return 'No Date'
        else:
            raise ValueError(f"Unsupported type for date_obj: {type(date_obj)}")

    def get_spreadsheet_data_from_sheets():
        """Fetch data from Google Sheets and filter out deleted records."""
        try:
            worksheet = make_request_with_retries(lambda: get_google_sheets_client3())
            rows = worksheet.get_all_values()
            # Fetch the second sheet using get_sheet_data() for checking the role of current_email
            rows2 = get_sheet_data()
            
            if rows:
                header = rows[0]
                current_email = request.session.get('email', '')  # For filtering
                user_role = None
                
                # Check the role of current_email in the second sheet (rows2)
                for row in rows2[1:]:  # Skipping the header row in rows2
                    if len(row) > 14 and row[1] == current_email:  # Ensure the row has enough columns
                        user_role = row[14]  # Assuming role is in column 15 (index 14)
                        break


                data = []
                for row in rows[1:]:  # Skip the header row
                    if len(row) >= 12 and row[11].strip() != '1':  # Exclude deleted records
                        row_data = dict(zip(header, parse_dropdown_values(row)))
                        row_data['assigned_to'] = row[19] if len(row) > 19 else ''  # Explicitly handle assigned_to

                        # Role-based filtering
                        if user_role in ["User", "Co-ordinator"]:
                            if row[13] == current_email and row[19] == current_email:  # Match assigned_to and email
                                data.append(row_data)
                        else:  # Admin or other roles
                            data.append(row_data)

                # Cache the filtered data
                cache.set('spreadsheet_data', data, timeout=600)  # Cache for 10 minutes
                return data  
            return []
    
        except Exception as e:
            logger.error("Error retrieving Google Sheets data: %s", e)
            return []

    def parse_dropdown_values(row):
        """Parse dropdown values and return the cleaned row."""
        parsed_row = []
        for cell in row:
            # If the cell contains a dropdown value, handle it
            if isinstance(cell, list):  # Dropdown values in Google Sheets API are often returned as lists
                parsed_row.append(cell[0] if cell else '')  # Use the first value or empty if no value
            else:
                parsed_row.append(cell)  # Otherwise, keep the cell as is
        return parsed_row    

    def get_spreadsheet_data(bypass_cache=True):
        """Retrieve data, optionally bypassing cache."""
        if not bypass_cache:
            cached_data = cache.get('spreadsheet_data')
            logger.info(f"Cached data: {cached_data}")  # Debug log
            if cached_data:
                return cached_data

        data = get_spreadsheet_data_from_sheets()
        cache.set('spreadsheet_data', data, timeout=60 * 10)  # Cache for 10 minutes
        return data
    
    def get_assigned_to_values():
        """Fetch 'assigned_to' values from the 6th worksheet (index 5) and remove duplicates."""
        assigned_to_values = cache.get('assigned_to_values')

        if not assigned_to_values:
            try:
                creds = ServiceAccountCredentials.from_json_keyfile_name(
                    'DjangoHUDApp/credentials/google_credentials.json',
                    [
                        "https://www.googleapis.com/auth/spreadsheets",
                        "https://www.googleapis.com/auth/drive",
                    ],
                )
                client = gspread.authorize(creds)
                sheet = client.open_by_url(
                    "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=1594158225#gid=1594158225"
                )
                # Fetch the worksheet for sheet(5) (6th worksheet)
                worksheet_name = "profile"
                worksheet = sheet.worksheet(worksheet_name)

                # Fetch all the rows from the worksheet
                all_rows = worksheet.get_all_values()

                # Extract 'assigned_to' values (2nd column), skipping the header row
                assigned_to_values = [row[1] for row in all_rows[1:] if row[1]]  # Skip header and avoid empty values

                # Remove duplicates while preserving the order
                seen = set()
                assigned_to_values = [value for value in assigned_to_values if not (value in seen or seen.add(value))]

                # Cache the values for 10 minutes
                cache.set('assigned_to_values', assigned_to_values, timeout=60 * 10)
            except Exception as e:
                logger.error("Error fetching assigned_to values: %s", e)
                assigned_to_values = []

        return assigned_to_values

    
    def handle_ajax_requests(request):
        """Handles AJAX requests for auto-save and delete actions."""
        try:
            # Parse the JSON body of the request
            row_data = json.loads(request.body)
            action = row_data.get('action')

            if action == 'delete':
                record_id = row_data.get('id')
                logger.info(f"Delete request received for record_id: {record_id}")  # Debug log

                worksheet = make_request_with_retries(get_google_sheets_client3)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                logger.info(f"Fetched records: {records}")  # Log all records
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                # Try to find the row by matching the ID
                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[12] == record_id), None
                )

                if row_index is not None:
                    # Mark the record as deleted
                    worksheet.update_cell(row_index, 12, "1")  # Mark as deleted in the 'deleted' column

                    # Update email and timestamp in columns 23 and 24
                    current_user_email = request.session.get('email', 'Unknown')
                    current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 18, current_user_email)  # Update email in column 23
                    worksheet.update_cell(row_index, 19, current_time)        # Update timestamp in column 24

                    logger.info(f"Marked record {record_id} as deleted and updated user/email details.")
                    return JsonResponse({'success': True, 'message': 'Row marked as deleted.'})

                logger.warning(f"Record with ID {record_id} not found.")
                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

            elif action == 'autosave':
                record_id = row_data.get('id')
                col_index = int(row_data.get('col_index')) + 1  # Google Sheets is 1-indexed
                value = row_data.get('value')

                worksheet = make_request_with_retries(get_google_sheets_client3)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[12] == record_id), None
                )
                if row_index:
                    worksheet.update_cell(row_index, col_index, value)
                    submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 16, request.session.get('email', 'Unknown'))
                    worksheet.update_cell(row_index, 17, submission_time)
                    return JsonResponse({'success': True, 'message': 'Auto-saved successfully.'})

                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

        except Exception as e:
            logger.error("Error processing AJAX request: %s", e)
            return JsonResponse({'success': False, 'message': str(e)}, status=500)

    def handle_form_submission(request):
        try:
            # Manually extract POST data from the request
            cleaned_data = {
                'training_name': request.POST.get('training_name'),
                'trainer_name': request.POST.get('trainer_name'),
                'date': request.POST.get('date'),
                'duration': request.POST.get('duration'),
                'location': request.POST.get('location'),
                'date_of_travel': request.POST.get('date_of_travel'),
                'institutions': request.POST.get('institutions'),
                'status': request.POST.get('status'),
                'feedback': request.POST.get('feedback'),
                'remarks': request.POST.get('remarks'),
                'reference': request.POST.get('reference'),
                'assigned_to': request.POST.get('assigned_to'),
                'deleted': '0',
                'confirmation': 'no',  # Default confirmation status
                'callback_date': request.POST.get('callback_date'),  # New field
                'initiated_date': request.POST.get('initiated_date'),  # New field
                'followup_date': request.POST.get('followup_date'),  # New field
            }

            # Get current timestamp for submission
            submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Google Sheets integration
            worksheet = make_request_with_retries(get_google_sheets_client3)
            current_row_count = len(worksheet.get_all_values()) - 1
            next_id = current_row_count + 1

            # Set default values for callback, initiated, and follow-up dates to None if not provided by the user
            cleaned_data['callback_date'] = cleaned_data.get('callback_date') or None
            cleaned_data['initiated_date'] = cleaned_data.get('initiated_date') or None
            cleaned_data['followup_date'] = cleaned_data.get('followup_date') or None

            # Capture current date and time for callback, initiated, or followup statuses
            current_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Format as YYYY-MM-DD HH:MM:SS
    
            if cleaned_data['status'] == 'callback':
                cleaned_data['callback_date'] = current_datetime
            elif cleaned_data['status'] == 'initiated':
                cleaned_data['initiated_date'] = current_datetime
            elif cleaned_data['status'] == 'follow_up':
                cleaned_data['followup_date'] = current_datetime
            # Append data to the Google Sheets, including the new fields at the specified columns (23, 24, 25)
            worksheet.append_row([ 
                cleaned_data['training_name'],
                cleaned_data['trainer_name'],
                str(cleaned_data['date']),
                str(cleaned_data['duration']),
                cleaned_data['location'],
                str(cleaned_data['date_of_travel']),
                cleaned_data['institutions'],
                cleaned_data['status'],
                cleaned_data['feedback'],
                cleaned_data['remarks'],
                cleaned_data['reference'],
                cleaned_data['deleted'],
                next_id,
                request.session.get('email', 'Unknown'),
                submission_time,
                "", "", "", "", cleaned_data['assigned_to'],
                cleaned_data['confirmation'],"","",
                str(cleaned_data['callback_date']),  # Column 23: callback_date
                str(cleaned_data['initiated_date']),  # Column 24: initiated_date
                str(cleaned_data['followup_date'])   # Column 25: followup_date
            ])

            # Update target status
            update_target_status3(cleaned_data['trainer_name'], worksheet)

            # Update payroll incentives
            update_all_payroll_incentives()

            # Fetch updated data to display
            data_to_display = get_spreadsheet_data(bypass_cache=True)

            # Redirect to prevent resubmission on refresh
            return redirect('DjangoHUDApp:training_data')  # Use the appropriate URL name or view function

        except Exception as e:
            logger.error("Error storing data: %s", str(e))
            return JsonResponse({'success': False, 'message': 'Error saving data'}, status=500)

    if request.method == 'POST':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return handle_ajax_requests(request)
        return handle_form_submission(request)

    try:
        # Fetch all the data from the Google Sheets
        data = get_spreadsheet_data()
    except Exception as e:
        logger.error("Error fetching spreadsheet data: %s", e)
        data = []

    # Filter data to exclude 'deleted' entries
    data_to_display = [entry for entry in data if entry.get('deleted', '0') == '0']

    # Check for popup display logic
    popup_display = popup_filter(request)
    row_id = popup_filter(request)

    # Fetch the "assigned_to" values from the 2nd column of the Google Sheets
    worksheet = make_request_with_retries(get_google_sheets_client3)
    assigned_to_values = get_assigned_to_values()

    return render(request, 'pages/training_data.html', {
        'data': data_to_display,
        'assigned_to_values': assigned_to_values,  # Pass this to the template
        "popup_display": popup_display,
        "row_id": row_id,
    })

@csrf_exempt
def update_column3(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            row_id = int(data.get('row_id'))  # The row to update
            column = 21                     # The column to update
            value = 'yes'                   # Value to set

            row_id += 1
            # Access Google Sheets
            worksheet = make_request_with_retries(lambda: get_google_sheets_client3())

            # Update the specific cell in the sheet
            worksheet.update_cell(row_id, column, value)

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def update_target_status3(trainer_name, worksheet):
    """
    Checks if the closure count for the given name exceeds 5 and updates the
    29th column to 'target_archieved' and 30th column to '1000' for closures beyond the first 5.
    """
    try:
        records = worksheet.get_all_values()
        closure_count = 0

        # Iterate through all rows to count closures and find rows to update
        for index, row in enumerate(records):
            if row[1] == trainer_name and row[7] == 'closure':  # Check name and closure status
                closure_count += 1
                
                # If closure_count exceeds 5, update the 29th and 30th columns
                if closure_count > 5 and row[11] == '0':
                    worksheet.update_cell(index + 1, 22, 'target_archieved')  # Update the 29th column
                    worksheet.update_cell(index + 1, 23, '1000')  # Update the 30th column

        logger.info(f"Updated 'target_archieved' for {trainer_name} for closures beyond 5.")
    except Exception as e:
        logger.error(f"Error in update_target_status1: {str(e)}")

#===============================================================================

#==================== corporate_training_view ==================================
# Google Sheets authorization scope

SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive"
]

#================= Global Functions ======================================
def get_google_sheets_client4():
        """Returns the Google Sheets client."""
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                'DjangoHUDApp/credentials/google_credentials.json',
                [
                    "https://www.googleapis.com/auth/spreadsheets",
                    "https://www.googleapis.com/auth/drive",
                ],
            )
            client = gspread.authorize(creds)
            sheet = client.open_by_url(
                "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=599886608#gid=599886608"
            )
            worksheet_name = "corporate_training"
            worksheet = sheet.worksheet(worksheet_name)
            return worksheet
        except Exception as e:
            logger.error("Error obtaining Google Sheets client: %s", e)
            raise

def make_request_with_retries(request_func, retries=10, delay=1):
        """Retry API requests with exponential backoff."""
        for i in range(retries):
            try:
                return request_func()
            except HttpError as err:
                if err.resp.status == 429:  # Rate limit exceeded
                    wait_time = delay * (2 ** i)  # Exponential backoff
                    logger.warning(f"Rate limit exceeded. Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    raise
        raise Exception("Max retries reached, request failed.")
#=============================================================================

@csrf_protect
#@manager_or_superadmin_access_required(view_name="lateral_training")
def corporate_training_view(request):
    """
    Handles Google Sheets integration, including form submissions, auto-save requests,
    and rendering data for placement training.
    """
    def popup_filter(request):
        """Checks if the popup should be displayed based on session email, role, and Google Sheets data."""
        try:
            # Retrieve Google Sheets data
            worksheet = make_request_with_retries(lambda: get_google_sheets_client4())
            rows = worksheet.get_all_values()  # First sheet
            rows2 = get_sheet_data()  # Second sheet for roles

            if rows:
                current_email = request.session.get('email', '')  # Session email
                user_role = None
                matching_row_id = None

                # Determine the role of the current email from the second sheet
                for row in rows2[1:]:  # Skip header in rows2
                    if len(row) > 14 and row[1] == current_email:  # Check enough columns and match email
                        user_role = row[14]  # Role is in the 15th column
                        break

                # Check if the role is either 'manager' or 'superadmin'
                if user_role not in ["manager", "superadmin"]:
                    return False
                
                # Find the row where the session email matches the 25th column
                for index, row in enumerate(rows[1:], start=1):  # Skip header row and start row count from 1
                    if len(row) >= 20 and row[19] == current_email and row[9].lower().strip() == 'fixed appointment':  # 25th column index is 26 (0-indexed)
                        matching_row_id = row[12]  # row_id is in the 19th column (index 18)

                        # Check the condition for the 27th column
                        if len(row) >= 21 and row[20] != 'yes':  # 27th column index is 26 (0-indexed)
                            return matching_row_id  # Return the row_id if the condition is met
                        else:
                            return False  # Do not display the popup if the 27th column is 'yes'

                # If no matching row is found
                return False

        except Exception as e:
            logger.error("Error retrieving Google Sheets data for popup: %s", e)
            return False

    def convert_datetime_to_str(date_obj):
        """Converts datetime or date object to string."""
        if isinstance(date_obj, (datetime.datetime, datetime.date)):
            return date_obj.strftime('%Y-%m-%d %H:%M:%S')
        elif date_obj is None:
            return 'No Date'
        else:
            raise ValueError(f"Unsupported type for date_obj: {type(date_obj)}")

    def get_spreadsheet_data_from_sheets():
        """Fetch data from Google Sheets and filter out deleted records."""
        try:
            worksheet = make_request_with_retries(lambda: get_google_sheets_client4())
            rows = worksheet.get_all_values()
            # Fetch the second sheet using get_sheet_data() for checking the role of current_email
            rows2 = get_sheet_data()
            
            if rows:
                header = rows[0]
                current_email = request.session.get('email', '')  # For filtering
                user_role = None
                
                # Check the role of current_email in the second sheet (rows2)
                for row in rows2[1:]:  # Skipping the header row in rows2
                    if len(row) > 14 and row[1] == current_email:  # Ensure the row has enough columns
                        user_role = row[14]  # Assuming role is in column 15 (index 14)
                        break
                    
                data = []
                for row in rows[1:]:  # Skip the header row
                    if len(row) >= 12 and row[11].strip() != '1':  # Exclude deleted records
                        row_data = dict(zip(header, parse_dropdown_values(row)))
                        row_data['assigned_to'] = row[19] if len(row) > 19 else ''  # Explicitly handle assigned_to

                        # Role-based filtering
                        if user_role in ["User", "Co-ordinator"]:
                            if row[13] == current_email and row[19] == current_email:  # Match assigned_to and email
                                data.append(row_data)
                        else:  # Admin or other roles
                            data.append(row_data)

                # Cache the filtered data
                cache.set('spreadsheet_data', data, timeout=600)  # Cache for 10 minutes
                return data
            return []
    
        except Exception as e:
            logger.error("Error retrieving Google Sheets data: %s", e)
            return []

    def parse_dropdown_values(row):
        """Parse dropdown values and return the cleaned row."""
        parsed_row = []
        for cell in row:
            # If the cell contains a dropdown value, handle it
            if isinstance(cell, list):  # Dropdown values in Google Sheets API are often returned as lists
                parsed_row.append(cell[0] if cell else '')  # Use the first value or empty if no value
            else:
                parsed_row.append(cell)  # Otherwise, keep the cell as is
        return parsed_row    

    def get_spreadsheet_data(bypass_cache=True):
        """Retrieve data, optionally bypassing cache."""
        if not bypass_cache:
            cached_data = cache.get('spreadsheet_data')
            logger.info(f"Cached data: {cached_data}")  # Debug log
            if cached_data:
                return cached_data

        data = get_spreadsheet_data_from_sheets()
        cache.set('spreadsheet_data', data, timeout=60 * 10)  # Cache for 10 minutes
        return data
    
    def get_assigned_to_values():
        """Fetch 'assigned_to' values from the 6th worksheet (index 5) and remove duplicates."""
        assigned_to_values = cache.get('assigned_to_values')

        if not assigned_to_values:
            try:
                creds = ServiceAccountCredentials.from_json_keyfile_name(
                    'DjangoHUDApp/credentials/google_credentials.json',
                    [
                        "https://www.googleapis.com/auth/spreadsheets",
                        "https://www.googleapis.com/auth/drive",
                    ],
                )
                client = gspread.authorize(creds)
                sheet = client.open_by_url(
                    "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=1594158225#gid=1594158225"
                )
                # Fetch the worksheet for sheet(5) (6th worksheet)
                worksheet_name = "profile"
                worksheet = sheet.worksheet(worksheet_name)

                # Fetch all the rows from the worksheet
                all_rows = worksheet.get_all_values()

                # Extract 'assigned_to' values (2nd column), skipping the header row
                assigned_to_values = [row[1] for row in all_rows[1:] if row[1]]  # Skip header and avoid empty values

                # Remove duplicates while preserving the order
                seen = set()
                assigned_to_values = [value for value in assigned_to_values if not (value in seen or seen.add(value))]

                # Cache the values for 10 minutes
                cache.set('assigned_to_values', assigned_to_values, timeout=60 * 10)
            except Exception as e:
                logger.error("Error fetching assigned_to values: %s", e)
                assigned_to_values = []

        return assigned_to_values

    
    def handle_ajax_requests(request):
        """Handles AJAX requests for auto-save and delete actions."""
        try:
            # Parse the JSON body of the request
            row_data = json.loads(request.body)
            action = row_data.get('action')

            if action == 'delete':
                record_id = row_data.get('id')
                logger.info(f"Delete request received for record_id: {record_id}")  # Debug log

                worksheet = make_request_with_retries(get_google_sheets_client4)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                logger.info(f"Fetched records: {records}")  # Log all records
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                # Try to find the row by matching the ID
                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[12] == record_id), None
                )

                if row_index is not None:
                    # Mark the record as deleted
                    worksheet.update_cell(row_index, 12, "1")  # Mark as deleted in the 'deleted' column

                    # Update email and timestamp in columns 23 and 24
                    current_user_email = request.session.get('email', 'Unknown')
                    current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 18, current_user_email)  # Update email in column 23
                    worksheet.update_cell(row_index, 19, current_time)        # Update timestamp in column 24

                    logger.info(f"Marked record {record_id} as deleted and updated user/email details.")
                    return JsonResponse({'success': True, 'message': 'Row marked as deleted.'})

                logger.warning(f"Record with ID {record_id} not found.")
                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

            elif action == 'autosave':
                record_id = row_data.get('id')
                col_index = int(row_data.get('col_index')) + 1  # Google Sheets is 1-indexed
                value = row_data.get('value')

                worksheet = make_request_with_retries(get_google_sheets_client4)
                records = worksheet.get_all_values()

                # Log the structure of records to check the column data
                if records:
                    logger.info(f"First row (headers): {records[0]}")  # Log the first row (headers) to inspect columns

                row_index = next(
                    (index for index, row in enumerate(records, start=1) if row[12] == record_id), None
                )
                if row_index:
                    worksheet.update_cell(row_index, col_index, value)
                    submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    worksheet.update_cell(row_index, 16, request.session.get('email', 'Unknown'))
                    worksheet.update_cell(row_index, 17, submission_time)
                    return JsonResponse({'success': True, 'message': 'Auto-saved successfully.'})

                return JsonResponse({'success': False, 'message': 'Record ID not found.'}, status=404)

        except Exception as e:
            logger.error("Error processing AJAX request: %s", e)
            return JsonResponse({'success': False, 'message': str(e)}, status=500)

    def handle_form_submission(request):
        if request.method == 'POST':
            try:
                # Get raw data from POST request
                cleaned_data = {
                    'course_name': request.POST.get('course_name'),
                    'trainer_name': request.POST.get('trainer_name'),
                    'date': request.POST.get('date'),
                    'duration': request.POST.get('duration'),
                    'location': request.POST.get('location'),
                    'date_of_travel': request.POST.get('date_of_travel'),
                    'institutions': request.POST.get('institutions'),
                    'participants_count': request.POST.get('participants_count'),
                    'cost': request.POST.get('cost'),
                    'status': request.POST.get('status'),
                    'feedback': request.POST.get('feedback'),
                    'assigned_to': request.POST.get('assigned_to'),
                    'callback_date': request.POST.get('callback_date'),  # New field
                    'initiated_date': request.POST.get('initiated_date'),  # New field
                    'followup_date': request.POST.get('followup_date'),  # New field
                }

                # Set default values for fields not included in POST (like 'deleted' and 'confirmation')
                cleaned_data['deleted'] = '0'
                cleaned_data['confirmation'] = 'no'
                submission_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # Use Google Sheets client to append data
                worksheet = make_request_with_retries(get_google_sheets_client4)
                current_row_count = len(worksheet.get_all_values()) - 1
                next_id = current_row_count + 1

                # Set default values for callback, initiated, and follow-up dates to None if not provided by the user
                cleaned_data['callback_date'] = cleaned_data.get('callback_date') or None
                cleaned_data['initiated_date'] = cleaned_data.get('initiated_date') or None
                cleaned_data['followup_date'] = cleaned_data.get('followup_date') or None

                # Capture current date and time for callback, initiated, or followup statuses
                current_datetime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Format as YYYY-MM-DD HH:MM:SS

                if cleaned_data['status'] == 'callback':
                    cleaned_data['callback_date'] = current_datetime
                elif cleaned_data['status'] == 'initiated':
                    cleaned_data['initiated_date'] = current_datetime
                elif cleaned_data['status'] == 'follow_up':
                    cleaned_data['followup_date'] = current_datetime

                # Append the data to the Google Sheets
                worksheet.append_row([ 
                    cleaned_data['course_name'],
                    cleaned_data['trainer_name'],
                    str(cleaned_data['date']),
                    str(cleaned_data['duration']),
                    cleaned_data['location'],
                    str(cleaned_data['date_of_travel']),
                    cleaned_data['institutions'],
                    str(cleaned_data['participants_count']),
                    str(cleaned_data['cost']),
                    cleaned_data['status'],
                    cleaned_data['feedback'],
                    cleaned_data['deleted'],
                    next_id,
                    request.session.get('email', 'Unknown'),
                    submission_time,
                    "", "", "", "", cleaned_data['assigned_to'],
                    cleaned_data['confirmation'],
                    "", "", cleaned_data['callback_date'],  # Column 23: callback_date
                    cleaned_data['initiated_date'],  # Column 24: initiated_date
                    cleaned_data['followup_date']   # Column 25: followup_date
                ])

                # Call `update_target_status` function to check closure count and update the 29th column
                update_target_status4(cleaned_data['trainer_name'], worksheet)

                update_all_payroll_incentives()

                # Fetch updated data bypassing cache
                data_to_display = get_spreadsheet_data(bypass_cache=True)  

                # Redirect to prevent resubmission on refresh
                return redirect('DjangoHUDApp:corporate_training')

            except Exception as e:
                logger.error("Error storing data: %s", str(e))
                return JsonResponse({'success': False, 'message': 'Error saving data'}, status=500)

        return JsonResponse({'success': False, 'message': 'Invalid form submission'}, status=400)


    if request.method == 'POST':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return handle_ajax_requests(request)
        return handle_form_submission(request)

    try:
        data = get_spreadsheet_data()
    except Exception as e:
        logger.error("Error fetching spreadsheet data: %s", e)
        data = []

    # Check for popup display logic
    popup_display = popup_filter(request)
    row_id = popup_filter(request)
    
    # Fetch the "assigned_to" values from the 2nd column of the Google Sheets
    worksheet = make_request_with_retries(get_google_sheets_client4)
    all_rows = worksheet.get_all_values()
    assigned_to_values = get_assigned_to_values()

    data_to_display = [entry for entry in data if entry.get('deleted', '0') == '0']
    
    return render(request, 'pages/corporate-training.html', {
        'data': data_to_display,
        'assigned_to_values': assigned_to_values,  # Pass this to the template
        "popup_display": popup_display,
        "row_id": row_id,
    })

@csrf_exempt
def update_column4(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            row_id = int(data.get('row_id'))  # The row to update
            column = 21                     # The column to update
            value = 'yes'                   # Value to set

            row_id += 1
            # Access Google Sheets
            worksheet = make_request_with_retries(lambda: get_google_sheets_client4())

            # Update the specific cell in the sheet
            worksheet.update_cell(row_id, column, value)

            return JsonResponse({'success': True})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def update_target_status4(trainer_name, worksheet):
    """
    Checks if the closure count for the given name exceeds 5 and updates the
    29th column to 'target_archieved' and 30th column to '1000' for closures beyond the first 5.
    """
    try:
        records = worksheet.get_all_values()
        closure_count = 0

        # Iterate through all rows to count closures and find rows to update
        for index, row in enumerate(records):
            if row[1] == trainer_name and row[9] == 'closure':  # Check name and closure status
                closure_count += 1
                
                # If closure_count exceeds 5, update the 29th and 30th columns
                if closure_count > 5 and row[11] == '0':
                    worksheet.update_cell(index + 1, 22, 'target_archieved')  # Update the 29th column
                    worksheet.update_cell(index + 1, 23, '1000')  # Update the 30th column

        logger.info(f"Updated 'target_archieved' for {trainer_name} for closures beyond 5.")
    except Exception as e:
        logger.error(f"Error in update_target_status1: {str(e)}")

#==============================================================================
#=================================================== End Forms =====================================================

#========================== Profile Add,Delete,Update ======================================================

RANGE_NAME_PROFILE = 'profile!A:AP'
RANGE_NAME_PROFILE_MASTER = 'Profile_Master!A2:Z'


def get_next_emp_id():
    # Authenticate and build the service
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)

    # Read data from the spreadsheet
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE).execute()
    values = result.get('values', [])

    # Default starting emp_id
    default_emp_id = "YA123410"

    # If the sheet is empty, return the default emp_id
    if not values:
        return default_emp_id

    # Find the last emp_id in column 8 (index 7, 0-based index)
    last_emp_id = None
    for row in reversed(values):  # Iterate from the last row
        if len(row) >= 8 and row[7]:  # Ensure the emp_id exists in column 8 (index 7)
            last_emp_id = row[7]
            break

    # If no emp_id found, return the default emp_id
    if not last_emp_id:
        return default_emp_id

    # Extract the numeric part and increment it
    try:
        numeric_part = int(last_emp_id[2:])  # Get the numeric part after "YA"
        next_numeric_part = numeric_part + 1
        next_emp_id = f"YA{next_numeric_part}"
        return next_emp_id
    except ValueError:
        # In case the emp_id format is incorrect or can't be parsed
        return default_emp_id

def get_random_password():
    # Generate 3 random letters
    letters = random.choices(string.ascii_letters, k=3)
    # Generate 3 random digits
    digits = random.choices(string.digits, k=3)
    # Combine and shuffle them
    password_list = letters + digits
    random.shuffle(password_list)
    # Join them to form the password
    return ''.join(password_list)

@csrf_exempt
def profileadd(request): 
    print(f"Request method: {request.method}")
    if request.method == 'GET':
        try:
            # Load the credentials
            SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
            SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'

            credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
            service = build('sheets', 'v4', credentials=credentials)
            
            
            # Fetch data from the Google Sheets
            sheet = service.spreadsheets()
            result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE_MASTER).execute()
            values = result.get('values', [])
            # print(values)
            
            # Extract values for Designation, Role, Skills, and Language
            designations = [row[0] for row in values]  # Column 1 - Designation
            roles = [row[1] for row in values]         # Column 2 - Role
            languages = [row[2] for row in values if row[2]]     # Column 3 - langusge
            skills = [row[3] for row in values]        # Column 4 - skills
            states = [row[4] for row in values]        # Column 4 - skills

            
            # Render the form with the options from the spreadsheet
            return render(request, 'pages/profile-add.html', {
                'designations': designations,
                'roles': roles,
                'languages': languages,
                'skills': skills,
                'states':states
            })
            
        
        except Exception as e:
            print(f"Error fetching data from Google Sheets: {e}")
            error_message = "An error occurred while loading the form. Please try again."
            return render(request, 'pages/profile-add.html', {'error': error_message})
    

    elif request.method == 'POST':
        try:
            # Extract form data from request
            name = request.POST.get('name')
            email = request.POST.get('email')

            mobile_number = request.POST.get('mobile_number')
            gender = request.POST.get('gender')
            birth_date = request.POST.get('birth_date')
            aadhar_card = request.POST.get('aadhar_card')

            pan_number = request.POST.get('pan_number')
            licence = request.POST.get('licence')
            rc = request.POST.get('rc')
            address = request.POST.get('address')

            state = request.POST.get('state')

            qualification = request.POST.get('qualification')

            skills = request.POST.getlist('skills')
            language = request.POST.getlist('language')

            experience = request.POST.get('experience')
            bank_name = request.POST.get('bank_name')
            branch_name = request.POST.get('branch_name')
            ifsc_code = request.POST.get('ifsc_code')
            account_number = request.POST.get('account_number')
            role = request.POST.get('role')
            designation = request.POST.get('designation')
            salary = request.POST.get('salary')


            skills = ', '.join(skills)  # Convert list to comma-separated string
            language = ', '.join(language)  # Convert list to comma-separated string

            skills = ', '.join(request.POST.getlist('skills'))  # Aggregate selected skills
            language = ', '.join(request.POST.getlist('language'))





            # Handle file uploads
            files = {
                'medical': request.FILES.get('medical'),
                'photo': request.FILES.get('photo'),
                'tenth': request.FILES.get('tenth'),
                'twelve': request.FILES.get('twelve'),
                'resume': request.FILES.get('resume')
            }

            folder_ids = {
                'medical': '19V4HCoBOFFE58MrYvd9smrC0erdMYoZi',
                'photo': '1dnHVMwK_aSv3PIg1wLXIHDrip1OWDOTK',
                'tenth': '17qef05tfhtAnECRo3x6CamRWOrlD7eCl',
                'twelve': '1EAfPTdI0AwPrPKOTINiPLUxT69DhjQHa',
                'resume': '1KSkMzP-X7IgqeRg5xGWzDL6dKloU1mAi'
            }

            uploaded_files_urls = {}

            try:
                # Authenticate with Google Drive API
                credentials = Credentials.from_service_account_file(
                    GOOGLE_CREDENTIALS_PATH,
                    scopes=['https://www.googleapis.com/auth/drive.file']
                )
                drive_service = build('drive', 'v3', credentials=credentials)

                for file_key, file in files.items():
                    if file:
                        # Prepare the file for upload
                        file_data = io.BytesIO(file.read())
                        file_metadata = {
                            'name': file.name,
                            'parents': [folder_ids[file_key]]  # Folder ID from the dictionary
                        }
                        media = MediaIoBaseUpload(file_data, mimetype=file.content_type, resumable=True)

                        # Upload the file to Google Drive
                        uploaded_file = drive_service.files().create(
                            body=file_metadata,
                            media_body=media,
                            fields='id, webViewLink'
                        ).execute()

                        # Save the URL of the uploaded file
                        uploaded_files_urls[file_key] = uploaded_file.get('webViewLink')

            except Exception as e:
                print(f"Error while uploading files to Google Drive: {e}")
                return render(request, 'pages/interview-schedule.html', {
                    'error': 'There was an issue uploading the files. Please try again.'
                })

           
            # The ID of the Google Spreadsheet and range
            SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
            RANGE_NAME_PROFILE = 'profile!A:AP'

            # Define the scope
            SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

            # Load the credentials
            credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)

            # Build the Google Sheets API service
            service = build('sheets', 'v4', credentials=credentials)
            # Retrieve current user and current datetime
            created_by = request.session.get('email', 'Anonymous')
            created_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            emp_id = get_next_emp_id()
            password=get_random_password()
            # password="1234"
            


            # Data to append
            data = [[
                name, email,
                password,
                mobile_number, gender, birth_date,aadhar_card,emp_id ,pan_number,licence ,rc,address, state,
                uploaded_files_urls.get('medical'),
                role,uploaded_files_urls.get('photo'),qualification,
                uploaded_files_urls.get('tenth'),uploaded_files_urls.get('twelve'),skills,language,
                uploaded_files_urls.get('resume'),experience,bank_name,branch_name,ifsc_code,account_number,designation,salary,
                "0",created_by, created_date,"","","","",'{"placement_training": false, "campus_training": false, "lateral_training": false, "corporate_training": false}'
                
            ]]

            SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
            RANGE_NAME_PROFILE = 'profile!A:AP'
            RANGE_NAME_PAYROLL = 'E-Payroll!A2:B'
            RANGE_NAME_INCENTIVE = 'I-Payroll!A2:B'
           
           
            body = {'values': data}

            # Append data to the 'profile' sheet
            sheet = service.spreadsheets()
            result = sheet.values().append(
                spreadsheetId=SPREADSHEET_ID,
                range=RANGE_NAME_PROFILE,
                valueInputOption='RAW',
                body=body
            ).execute()

            ranges = [
                'profile!A2:A',  # Column A from row 2 onward
                'profile!H2:H'   # Column H from row 2 onward
            ]
            
            profile_data = sheet.values().batchGet(
                spreadsheetId=SPREADSHEET_ID,
                ranges=ranges
            ).execute()

            # Extract values from the API response
            profile_values_a = profile_data['valueRanges'][0].get('values', [])
            profile_values_h = profile_data['valueRanges'][1].get('values', [])

            # Combine the two columns into one list of rows for payroll update
            # Each row should have two values, one from column A and one from column H
            profile_values_combined = [
                [a[0], h[0]] for a, h in zip(profile_values_a, profile_values_h)
            ]

            # Update E-Payroll sheet with the extracted A and H columns (from profile)
            payroll_body = {'values': profile_values_combined}
            sheet.values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=RANGE_NAME_PAYROLL,
                valueInputOption='RAW',
                body=payroll_body
            ).execute()

            # Update I-Payroll sheet with the extracted A and H columns (from profile)
            incentive_body = {'values': profile_values_combined}
            sheet.values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=RANGE_NAME_INCENTIVE,
                valueInputOption='RAW',
                body=incentive_body
            ).execute()

            # Send email to candidate
            subject = "Profile added"
            message = (
                f"Dear {name},\n\n"
                f"Congratulations! Your profile has been successfully created in our system. Below are the details:\n\n"
                f"Employee ID: {emp_id}\n"
                f"Login ID (Email): {email}\n"
                f"Password: {password}\n\n"
                f"Please keep these details safe for future reference. If you have any questions or need further assistance, feel free to reach out to us.\n\n"
                f"Thank you,\n"
                f"[Your Name]\n"
                f"[Your Job Title]\n"
                f"[Your Company]\n"
                f"[Your Contact Information]"
            )
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )

            

            success_message = "Your data has been successfully submitted."
            return render(request, 'pages/profile-add.html', {'success': success_message})

        except Exception as e:
            # Handle errors and send a 500 error if needed
            print(f"Error: {e}")
            error_message = "An error occurred while submitting your data. Please try again."
            return render(request, 'pages/profile-add.html', {'error': error_message})
    else:
        # Handle invalid request method
        print("Invalid request method")
        return JsonResponse({'error': 'Invalid request method. Only GET and POST are allowed.'}, status=405)

def update_profile(request):
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()

    # Fetch options for designation, role, skills, and languages from Profile_Master
    result_master = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range='Profile_Master!A2:Z').execute()
    master_rows = result_master.get('values', [])
    # print(master_rows)

    designations = []
    roles = []
    languages = []
    skills = []
    states = []

    for row in master_rows:
        if len(row) > 0:
            designations.append(row[0].strip())
        if len(row) > 1:
            roles.append(row[1].strip())
        if len(row) > 2:
            languages.append(row[2].strip())
        if len(row) > 3:
            skills.append(row[3].strip())
        if len(row) > 4:
            states.append(row[4].strip())    
    # Ensure only non-empty options are included
    designations = [option for option in designations if option]
    roles = [option for option in roles if option]
    languages = [option for option in languages if option]
    skills = [option for option in skills if option] 
    states = [option for option in states if option] 


    if request.method == "POST":
        email = request.POST.get('email', '').strip()
        print(email)
        current_user = request.session.get('email')  # Retrieve the logged-in user's email
        current_time = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE).execute()
        rows = result.get('values', [])
        email_index = 1  # Email is in the 2nd column (0-based index)

         
        if 'search' in request.POST:
            # Search for profile details by email
            for i, row in enumerate(rows):
                     if len(row) > email_index and row[email_index].strip() == email:
                            profile_data = {
                                'email': row[1],   # Email in Column 2
                                'password': row[2], # Password in Column 3
                                'mobile_number':row[3],
                                'address':row[11],
                                'state':row[12],
                                'skills':row[19],
                                'languages':row[20],
                                'experience':row[22],
                                'bank_name':row[23],
                                'branch_name':row[24],
                                'ifsc_code':row[25],
                                'account_number':row[26],
                                'designation':row[27],

                            }
                            return render(request, 'pages/profile-update.html', {'profile': profile_data,'designations': designations,'roles': roles,'languages': languages,'skills': skills,'states':states })
            
            # If email is not found
            return render(request, 'pages/profile-update.html', {'error': "Email not found.",'designations': designations,'roles': roles,'languages': languages,'skills': skills,'states':states})

        elif 'update_profile' in request.POST:
            # Update the spreadsheet
            result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE).execute()
            rows = result.get('values', [])
            email_index = 1  # Email is in the 2nd column (0-based index)

            # Find the row with the matching email
            for i, row in enumerate(rows):
                if len(row) > email_index and row[email_index].strip() == email:
                    # Handle file uploads
                    fs = FileSystemStorage()

                    photo = request.FILES.get('photo')
                    certificate = request.FILES.get('certificate')
                    resume = request.FILES.get('resume')

                    # Save files to the respective folders
                    photo_url = fs.save(f"photos/{photo.name}", photo) if photo else row[24]
                    certificate_url = fs.save(f"certificates/{certificate.name}", certificate) if certificate else row[25]
                    resume_url = fs.save(f"resumes/{resume.name}", resume) if resume else row[26]

                    skills = ', '.join(request.POST.getlist('skills',row[19]))  # Aggregate selected skills
                    languages = ', '.join(request.POST.getlist('languages', row[20]))



                    updated_data = [
                        row[0],
                        email, 
                        request.POST.get('password', row[2]),  
                        request.POST.get('mobile_number', row[3]), 
                        row[4], 
                        row[5],
                        row[6],
                        row[7],
                        row[8],
                        row[9],
                        row[10],
                        request.POST.get('address', row[11]),
                        request.POST.get('state', row[12]),
                        row[13],
                        row[14],
                        row[15],
                        row[16],
                        row[17],
                        row[18],
                        skills,  
                        languages,
                        row[21],
                        request.POST.get('experience', row[22]),  
                        request.POST.get('bank_name', row[23]),  
                        request.POST.get('branch_name', row[24]), 
                        request.POST.get('ifsc_code', row[25]),  
                        request.POST.get('account_number', row[26]),
                        request.POST.get('designation', row[27]),
                        row[28],
                        row[29],
                        row[30] , 
                        row[31] if len(row) > 31 else '',  
                        current_user, 
                        current_time,  
                        row[34] if len(row) > 34 else '',  
                        row[35] if len(row) > 35 else '',  
                        row[36] if len(row) > 36 else '',

                    ]
                    range_to_update = f"profile!A{i+1}:AP{i+1}"
                    sheet.values().update(
                        spreadsheetId=SPREADSHEET_ID,
                        range=range_to_update,
                        valueInputOption='RAW',
                        body={"values": [updated_data]}
                    ).execute()

                    # Check if designation, salary, or role is updated
                    updated_designation = request.POST.get('designation', row[8])
                    updated_salary = request.POST.get('salary', row[9])
                    updated_role = request.POST.get('role', row[14])


                    if updated_designation != row[8] or updated_salary != row[9] or updated_role != row[14]:
                        # Send promotion email
                        subject = "Congratulations on Your Well-Deserved Promotion!"
                        message = (
                            f"Dear {request.POST.get('name')},\n\n"
                            f"I am thrilled to congratulate you on your well-deserved promotion to {updated_designation}! "
                            f"Your hard work, dedication, and exceptional performance have not gone unnoticed, and this new role "
                            f"reflects our confidence in your abilities.\n\n"
                            f"As {updated_role} starting 20-07-25, you will be taking on new responsibilities that align "
                            f"perfectly with your skill set. In recognition of your contributions, we are pleased to inform you that "
                            f"your new salary will be {updated_salary}.\n\n"
                            f"We are excited to see how you will continue to grow and impact our team in your new position. "
                            f"Please feel free to reach out if you have any questions or need assistance during this transition.\n\n"
                            f"Once again, congratulations on this significant milestone in your career!\n\n"
                            f"Best regards,\n"
                            f"[Your Name]\n"
                            f"[Your Job Title]\n"
                            f"[Your Company]\n"
                            f"[Your Contact Information]"
                        )
                    else:
                        # Send profile update email
                        subject = "Profile Updated"
                        message = (
                            f"Dear {request.POST.get('name')},\n\n"
                            f"Your profile has been successfully updated.\n\n"
                            f"Thank you,\n"
                        )

                    send_mail(
                        subject,
                        message,
                        settings.EMAIL_HOST_USER,
                        [email],
                        fail_silently=False,
                    )
                    
                    
                    return render(request, 'pages/profile-update.html', {'success': "Profile updated and email sent successfully!",'designations': designations,'roles': roles,'languages': languages ,'skills': skills,'states':states})
    return render(request, 'pages/profile-update.html',{'designations': designations,'roles': roles,'languages': languages,'skills': skills,'states':states})

def profiledelete(request):
    # Load Google Sheets credentials
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()

    # Get all rows from the spreadsheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE).execute()
    rows = result.get('values', [])
    email_index = 1  # Email column index

    # Get the logged-in user's email
    current_user = request.session.get('email')

    


    if request.method == 'POST' and request.POST.get('email'):
        email_to_delete = request.POST['email']
        deleted_by = current_user  # Logged-in user's email

        # Update the spreadsheet for the delete operation
        for i, row in enumerate(rows):
            if len(row) > email_index and row[email_index].strip() == email_to_delete:
                # Ensure the row has enough columns to update
                while len(row) < 37:
                    row.append('')

                # Mark the profile as deleted and add audit information
                row[29] = '1'  # Mark as deleted
                row[34] = deleted_by  # Deleted by (logged-in user)
                row[35] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Deleted date

                # Update the row in the spreadsheet
                body = {
                    'values': [row]
                }
                sheet.values().update(
                    spreadsheetId=SPREADSHEET_ID,
                    range=f'profile!A{i+1}:AP{i+1}',
                    valueInputOption='RAW',
                    body=body
                ).execute()

                # Return success message
                return render(request, "pages/profile-delete.html", {
                    "success": f"Profile with email {email_to_delete} has been successfully deleted."
                })

        # If the email is not found
        return render(request, "pages/profile-delete.html", {
            "error": f"No profile found with the email {email_to_delete}."
        })

    # Default render
    return render(request, "pages/profile-delete.html")

#=========================================================================================================================

# Function to append data to the Ex_chart sheet
def append_to_ex_chart_sheet(data, sheet_range):
    try:
        # Google Sheets API credentials and setup
        SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
        SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

        # Load the credentials
        credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)

        # Build the Google Sheets API service
        service = build('sheets', 'v4', credentials=credentials)

        # Prepare data body
        body = {'values': data}

        # Append data to the spreadsheet
        result = service.spreadsheets().values().append(
            spreadsheetId=SPREADSHEET_ID,
            range=sheet_range,
            valueInputOption='RAW',
            body=body
        ).execute()

        return result
    except Exception as e:
        print(f"Error appending to Google Sheet: {e}")
        raise

#=================================== Task Part ========================================
# Google Sheets Configuration
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH
SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

def get_google_sheet_data(sheet_name, range_name):
    """Fetch data from the Google Sheet."""
    credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=f'{sheet_name}!{range_name}').execute()
    return result.get('values', [])

def access_assign(request):
    if request.method == 'POST':
        selected_email = request.POST.get('email_id')
        role = request.POST.get('role')
        access_fields = ['campus_training', 'placement_training', 'lateral_training', 'corporate_training']

        # Prepare the access data as a dictionary
        selected_access = {field: field in request.POST for field in access_fields}
        access_json = json.dumps(selected_access)  # Convert dictionary to JSON string

        try:
            # Fetch the current spreadsheet data
            data = get_google_sheet_data('profile', 'A:AK')

            # Update the spreadsheet with the new access
            credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
            service = build('sheets', 'v4', credentials=credentials)
            sheet = service.spreadsheets()

            # Locate and update the relevant row
            for i, row in enumerate(data):
                if row[1] == selected_email:  # Assuming email is in column B
                    # Update range for AK column
                    update_range = f'profile!AK{i + 1}'
                    body = {'values': [[access_json]]}  # JSON string for access

                    # Update the cell in column AK
                    sheet.values().update(
                        spreadsheetId=SPREADSHEET_ID,
                        range=update_range,
                        valueInputOption='RAW',
                        body=body
                    ).execute()
                    break

            messages.success(request, "Access updated successfully!")
        except Exception as e:
            messages.error(request, f"Error: {str(e)}")

    return render(request, 'pages/access-assign.html')

def get_emails_by_role(request):
    if request.method == 'GET':
        role = request.GET.get('role')
        if not role:
            return JsonResponse({'error': 'Role parameter is required'}, status=400)

        try:
            credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
            service = build('sheets', 'v4', credentials=credentials)
            sheet = service.spreadsheets()

            result = sheet.values().get(
                spreadsheetId=SPREADSHEET_ID,
                range='profile!A:AH'  # Adjust the range
            ).execute()

            rows = result.get('values', [])
            headers = rows[0] if rows else []
            data_rows = rows[1:] if len(rows) > 1 else []

            if 'role' not in headers or 'Email id' not in headers:
                return JsonResponse({'error': f"Columns 'role' and 'Email id' not found in headers: {headers}"}, status=500)

            role_index = headers.index('role')
            email_index = headers.index('Email id')

            filtered_emails = [
                row[email_index] for row in data_rows
                if len(row) > role_index and row[role_index] == role
            ]

            return JsonResponse({'emails': filtered_emails})

        except Exception as e:
            import traceback
            return JsonResponse({'error': f"{str(e)}\n{traceback.format_exc()}"}, status=500)

    return JsonResponse({'error': 'Invalid request method'}, status=400)

SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
RANGE_NAME = 'Expenses!A:Z'  # Target sheet and range
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
service = build('sheets', 'v4', credentials=credentials)

TASK_LIST_RANGE = "Task_List!A:Q"  # Update the range as per your columns

def add_task(request):
    """Add a new task with checkboxes for On_site/Off_site and FullDay/Half_day."""
    assigned_to_options = []  # Initialize dropdown options

    try:
        # Fetch Email IDs from the Profile sheet (assuming column B contains the email IDs)
        sheet = service.spreadsheets()
        result = sheet.values().get(
            spreadsheetId=SPREADSHEET_ID,
            range='Profile!B2:B'  # Adjust the range if email IDs are in a different column or start elsewhere
        ).execute()
        assigned_to_options = result.get('values', [])  # Get values as a list of lists
        assigned_to_options = [item[0] for item in assigned_to_options if item]  # Flatten list and remove empty entries
    except Exception as e:
        print(f"Error fetching assigned_to options: {str(e)}")

    if request.method == "POST":
        task_name = request.POST.get('Task_Name')
        task_details = request.POST.get('Task_Details')
        assigned_to = request.POST.get('AssignedTo')
        assigned_by = request.session.get('email', 'Anonymous')  # Use session email or default
        status = request.POST.get('Status')
        start_date = request.POST.get('StartDate')
        end_date = request.POST.get('EndDate')

        # Checkbox logic for On_site/Off_site
        on_site_off_site = "On Site" if request.POST.get('On_site_Off_site') == 'on' else "Off Site"

        # Checkbox logic for FullDay/HalfDay
        full_day_half_day = "Full Day" if request.POST.get('FullDay_Half_day') == 'on' else "Half Day"

        remarks = request.POST.get('Remarks')
        created_by = assigned_by
        dtm_created = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Add a new row to the Task_List sheet
        new_task = [
            task_name, task_details, assigned_to, assigned_by, status,
            start_date, end_date, on_site_off_site, full_day_half_day,
            remarks, 0, created_by, dtm_created, "", "", "", ""
        ]

        try:
            sheet.values().append(
                spreadsheetId=SPREADSHEET_ID,
                range=TASK_LIST_RANGE,
                valueInputOption="RAW",
                body={"values": [new_task]}
            ).execute()
            return HttpResponse("Task added successfully!")
        except Exception as e:
            return HttpResponse(f"An error occurred: {str(e)}")

    # Pass dropdown options to the template
    context = {
        'assigned_to_options': assigned_to_options
    }
    return render(request, 'pages/add_task.html', context)

def update_task(request):
    """
    View to render the update task page.
    """
    return render(request, 'pages/task_update.html')

SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
INTERVIEW_RANGE_NAME = 'Interview!A:Z'  # For interview data
INCHARGE_RANGE_NAME = 'Incharge_Round!A:Z'  # For incharge data
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH

'''
def update_invoice(request):
    if request.method == 'POST':
        name = request.POST.get('Name', '').strip()

        if 'fetch_data' in request.POST:  # Fetch data based on Name
            try:
                sheet = service.spreadsheets()
                result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
                values = result.get('values', [])

                for row in values:
                    if len(row) > 0 and row[0].strip() == name:
                        context = {
                            'name': row[1] if len(row) > 1 else '',
                            'college_name': row[2] if len(row) > 2 else '',
                            'address': row[3] if len(row) > 3 else '',
                            'misc_expenses': row[4] if len(row) > 4 else '0',
                            'travel_expenses': row[5] if len(row) > 5 else '0',
                            'food_expenses': row[6] if len(row) > 6 else '0',
                            'purpose_of_travel': row[7] if len(row) > 7 else '',
                            'date': row[8] if len(row) > 8 else '',
                            'total_amount': row[9] if len(row) > 9 else '0'
                        }
                        return render(request, 'pages/update_invoice.html', context)

                return HttpResponse("No data found for the specified name.")
            except Exception as e:
                return HttpResponse(f"Error fetching data: {str(e)}")

        elif 'update_data' in request.POST:  # Update the data
            try:
                college_name = request.POST.get('College_Name', '').strip()
                address = request.POST.get('Address', '').strip()
                misc_expenses = float(request.POST.get('Misc_Expenses', 0))
                travel_expenses = float(request.POST.get('Travel_Expenses', 0))
                food_expenses = float(request.POST.get('Food_Expenses', 0))
                purpose_of_travel = request.POST.get('Purpose_of_travel', '').strip()
                date = request.POST.get('Date', '').strip()
                total_amount = misc_expenses + travel_expenses + food_expenses

                updated_by = request.session.get('email', 'Anonymous')
                dtm_update = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                sheet = service.spreadsheets()
                result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
                values = result.get('values', [])

                for i, row in enumerate(values):
                    if len(row) > 0 and row[0].strip() == name:
                        updated_row = [
                            name, college_name, address,
                            misc_expenses, travel_expenses, food_expenses,
                            purpose_of_travel, date, total_amount,
                            updated_by, dtm_update
                        ]
                        range_to_update = f'Expenses!A{i + 1}:K{i + 1}'
                        body = {'values': [updated_row]}
                        sheet.values().update(
                            spreadsheetId=SPREADSHEET_ID,
                            range=range_to_update,
                            valueInputOption='RAW',
                            body=body
                        ).execute()

                        context = {
                            'name': name, 'college_name': college_name, 'address': address,
                            'misc_expenses': misc_expenses, 'travel_expenses': travel_expenses,
                            'food_expenses': food_expenses, 'purpose_of_travel': purpose_of_travel,
                            'date': date, 'total_amount': total_amount,
                            'updated_by': updated_by, 'dtm_update': dtm_update
                        }

                        html_string = render_to_string('pages/update_invoice.html', context)
                        response = HttpResponse(content_type='application/pdf')
                        response['Content-Disposition'] = f'attachment; filename="Updated_Invoice_{name}.pdf"'

                        pisa_status = pisa.CreatePDF(BytesIO(html_string.encode('UTF-8')), dest=response)

                        if pisa_status.err:
                            return HttpResponse(f"PDF generation error: {str(pisa_status.err)}")

                        return response

                return HttpResponse("No data found to update for the specified name.")
            except Exception as e:
                return HttpResponse(f"Error updating data: {str(e)}")

    return render(request, 'pages/update_invoice.html')
'''

#=============================================================================================
#=============================================== Expenses ================================================================

NOTIFICATIONS_FILE_PATH = os.path.join(settings.BASE_DIR, 'DjangoHUDApp', 'notifications.json')

def load_notifications():
    """Load notifications from the JSON file."""
    logger.debug(f"Checking for notifications file at: {NOTIFICATIONS_FILE_PATH}")
    if os.path.exists(NOTIFICATIONS_FILE_PATH):
        try:
            with open(NOTIFICATIONS_FILE_PATH, 'r') as file:
                data = file.read().strip()
                logger.debug(f"Raw file content: {data}")
                if not data:
                    logger.warning("Notifications file is empty.")
                    return []
                notifications = json.loads(data)
                logger.debug(f"Parsed notifications: {notifications}")
                return notifications
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding JSON: {e}")
        except IOError as e:
            logger.error(f"Error reading file: {e}")
    else:
        logger.warning("Notifications file does not exist.")
    return []

def save_notifications(notifications):
    """Save notifications to the JSON file."""
    try:
        with open(NOTIFICATIONS_FILE_PATH, 'w') as file:
            json.dump(notifications, file, indent=4)
    except IOError as e:
        logger.error(f"Error writing notifications to file: {e}")

def get_notifications_json(request):
    """Returns the notifications as JSON."""
    try:
        # Read the JSON file and return it as a response
        with open(NOTIFICATIONS_FILE_PATH, 'r') as json_file:
            data = json.load(json_file)
        return JsonResponse(data, safe=False)
    except FileNotFoundError:
        logger.error("Notifications file not found.")
        return JsonResponse({'error': 'File not found'}, status=404)
    except json.JSONDecodeError as e:
        logger.error(f"Error decoding JSON: {e}")
        return JsonResponse({'error': 'Error decoding JSON'}, status=500)
    
def save_expenses_to_spreadsheet(expenses_data):
    # Open the existing spreadsheet or create a new one
    try:
        wb = openpyxl.load_workbook('expenses.xlsx')  # Adjust path if needed
        sheet = wb['Expenses']  # Make sure the sheet is named 'Expenses'

        # Find the next available row
        next_row = sheet.max_row + 1

        # Write expense data to the next available row
        sheet.append(expenses_data)

        # Save the workbook after appending
        wb.save('expenses.xlsx')
        print(f"Data saved to spreadsheet for {expenses_data[0]}.")
    except Exception as e:
        print(f"Error saving data to spreadsheet: {str(e)}")

# Path to your service account credentials file
GOOGLE_CREDENTIALS_FILE = GOOGLE_CREDENTIALS_PATH

# Spreadsheet ID and Range
SPREADSHEET_ID = 'https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=2061598985#gid=2061598985'
SPREADSHEET_RANGE = 'Expenses!P2:P'  # Column P starting from row 2

'''
def send_query(request):
    """
    Handles a POST request to store a query dynamically in Google Sheets based on the given ID.
    
    Expects JSON data:
    - 'id': The row ID where the query should be stored
    - 'queryText': The text of the query
    - 'role': The role associated with the query (optional)
    """
    if request.method == "POST":
        try:
            # Parse incoming JSON data
            data = json.loads(request.body)
            id = data.get("id")  # Ensure 'id' is present
            query_text = data.get("queryText")  # Ensure 'queryText' is present
            role = data.get("role")  # Role is optional

            # Validate required fields
            if id is None or not query_text:
                return JsonResponse({"success": False, "error": "Both 'id' and 'queryText' are required."}, status=400)

            # Authorize Google Sheets API
            credentials = Credentials.from_service_account_file(
                GOOGLE_CREDENTIALS_FILE,
                scopes=["https://www.googleapis.com/auth/spreadsheets"],
            )
            service = build("sheets", "v4", credentials=credentials)

            # Map the 'id' to the correct row number in the Google Sheet
            row_number = int(id) + 1  # Adjust for 1-based indexing in Google Sheets
            range_ = f"Expenses!P{row_number}"  # Specify column P for queries

            # Prepare the data to update
            values = [[query_text]]  # The query text as a 2D list
            body = {"values": values}

            # Execute the request to update the data
            result = service.spreadsheets().values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=range_,
                valueInputOption="RAW",
                body=body,
            ).execute()

            print(f"Updated spreadsheet at range {range_}: {result}")

            

        except Exception as e:
            # Log the error for debugging
            print(f"Error occurred: {e}")
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    # Return error for non-POST requests
    return JsonResponse({"success": False, "error": "Invalid request method."}, status=405)

'''

SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'  # Replace with your Google Sheet ID
GOOGLE_CREDENTIALS_FILE = GOOGLE_CREDENTIALS_PATH # Replace with your credentials file path

'''

def send_query(request):
    """
    Handles a POST request to store a query dynamically in Google Sheets based on the given ID.
    
    Expects JSON data:
    - 'id': The row ID where the query should be stored
    - 'queryText': The text of the query
    - 'role': The role associated with the query (optional)
    """
    if request.method == "POST":
        try:
            # Parse incoming JSON data
            data = json.loads(request.body)
            id = data.get("id")  # Ensure 'id' is present
            query_text = data.get("queryText")  # Ensure 'queryText' is present
            role = data.get("role")  # Role is optional

            # Validate required fields
            if id is None or not query_text:
                return JsonResponse({"success": False, "error": "Both 'id' and 'queryText' are required."}, status=400)

            # Authorize Google Sheets API
            credentials = Credentials.from_service_account_file(
                GOOGLE_CREDENTIALS_FILE,
                scopes=["https://www.googleapis.com/auth/spreadsheets"],
            )
            service = build("sheets", "v4", credentials=credentials)

            # Map the 'id' to the correct row number in the Google Sheet
            row_number = int(id) + 1  # Adjust for 1-based indexing in Google Sheets
            range_ = f"Expenses!P{row_number}"  # Specify column P for queries

            # Prepare the data to update
            values = [[query_text]]  # The query text as a 2D list
            body = {"values": values}

            # Execute the request to update the data
            result = service.spreadsheets().values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=range_,
                valueInputOption="RAW",
                body=body,
            ).execute()

            print(f"Updated spreadsheet at range {range_}: {result}")

            # Fetch the data from the 16th column (P) of the Expenses sheet
            gspread_credentials = ServiceAccountCredentials.from_json_keyfile_name(
                GOOGLE_CREDENTIALS_FILE, ["https://www.googleapis.com/auth/spreadsheets.readonly"]
            )
            client = gspread.authorize(gspread_credentials)
            sheet = client.open_by_key(SPREADSHEET_ID)
            worksheet = sheet.get_worksheet(15)  # Get the first worksheet
            column_p_values = worksheet.col_values(16)  # Fetch all values from column P (16th column)

            # Exclude the header and return the query data
            query_data = column_p_values[1:]  # Skip the header row
            print(f"Fetched data from column P: {query_data}")

            return JsonResponse({"success": True, "queryData": query_data}, status=200)

        except Exception as e:
            # Log the error for debugging
            print(f"Error occurred: {e}")
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    # Return error for non-POST requests
    return JsonResponse({"success": False, "error": "Invalid request method."}, status=405)

'''

NOTIFICATIONS_FILE_PATH = os.path.join('DjangoHUDApp', 'notifications.json')

# Set up logging
logger = logging.getLogger(__name__)

def send_query(request):
    """
    Handles a POST request to store a query dynamically in Google Sheets based on the given ID and stores it in notifications.json.
    
    Expects JSON data:
    - 'id': The row ID where the query should be stored
    - 'queryText': The text of the query
    - 'role': The role associated with the query (optional)
    """
    if request.method == "POST":
        try:
            # Parse incoming JSON data
            data = json.loads(request.body)
            id = data.get("id")  # Ensure 'id' is present
            query_text = data.get("queryText")  # Ensure 'queryText' is present
            role = data.get("role")  # Role is optional

            # Validate required fields
            if id is None or not query_text:
                return JsonResponse({"success": False, "error": "Both 'id' and 'queryText' are required."}, status=400)

            # Authorize Google Sheets API
            credentials = Credentials.from_service_account_file(
                SERVICE_ACCOUNT_FILE,
                scopes=["https://www.googleapis.com/auth/spreadsheets"],
            )
            service = build("sheets", "v4", credentials=credentials)

            # Map the 'id' to the correct row number in the Google Sheet
            row_number = int(id) + 1  # Adjust for 1-based indexing in Google Sheets
            range_ = f"Expenses!P{row_number}"  # Specify column P for queries

            # Prepare the data to update
            values = [[query_text]]  # The query text as a 2D list
            body = {"values": values}

            # Execute the request to update the data
            result = service.spreadsheets().values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=range_,
                valueInputOption="RAW",
                body=body,
            ).execute()

            logger.info(f"Updated spreadsheet at range {range_}: {result}")

            # Load the notifications.json file
            if not os.path.exists(NOTIFICATIONS_FILE_PATH):
                logger.info("Notifications file not found, creating new one.")
                with open(NOTIFICATIONS_FILE_PATH, 'w') as file:
                    json.dump([], file)  # Initialize with an empty list

            # Load the existing notifications from the JSON file
            with open(NOTIFICATIONS_FILE_PATH, 'r') as file:
                notifications = json.load(file)

            # Log current notifications loaded
            logger.debug(f"Loaded notifications: {notifications}")

            # Update the notification that matches the ID in the JSON
            notification_found = False
            for notification in notifications:
                logger.debug(f"Checking notification with ID {notification['id']} against input ID {id}")
                if str(notification['id']).strip() == str(id).strip():  # Ensure comparison is clean
                    notification['query'] = query_text  # Update the query
                    notification['timestamp'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    notification_found = True
                    logger.info(f"Notification for ID {id} updated successfully with query.")
                    break

            if not notification_found:
                logger.warning(f"No notification found for ID {id}. No update was made to the notifications.")

            # Save the updated notifications back to the JSON file
            with open(NOTIFICATIONS_FILE_PATH, 'w') as file:
                json.dump(notifications, file, indent=4)

            # Return success response with the updated query data
            return JsonResponse({"success": True, "queryData": query_text}, status=200)

        except Exception as e:
            # Log the error for debugging
            logger.error(f"Error occurred: {e}")
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    # Return error for non-POST requests
    return JsonResponse({"success": False, "error": "Invalid request method."}, status=405)

SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'  # Replace with your Google Sheet ID
GOOGLE_CREDENTIALS_FILE = GOOGLE_CREDENTIALS_PATH  # Path to your service account key JSON file

#===================================================================================

#=====================================================================================
# Define your Google Sheets service and spreadsheet ID here
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH
SPREADSHEET_ID = 'https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=2061598985#gid=2061598985'

# Spreadsheet range for Expenses sheet
RANGE_EXPENSES = 'Expenses!A:Z'  # Range covering all the required columns

# Google Sheets service initialization
def get_google_sheets_service():
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE)
    service = build('sheets', 'v4', credentials=credentials)
    return service

def get_expenses_status():
    # Retrieve the data from the spreadsheet
    service = get_google_sheets_service()
    range_ = 'Expenses!A2:P'  # We are fetching all columns including the 'Query' column (column P)
    
    result = service.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=range_
    ).execute()

    # Extract the rows from the result
    rows = result.get('values', [])

    # Prepare a dictionary or list to return status and query data
    status_data = {}
    for row in rows:
        if len(row) >= 16:  # Check if there are enough columns
            expense_id = row[15]  # Assuming the ID is in the 16th column (index 15)
            query = row[15]  # Assuming the query is in the 16th column (index 15)
            status_data[expense_id] = {
                'status': row[14],  # Status in column O
                'query': query  # Query in column P
            }

    return status_data

def add_expenses(request):
    # Load existing notifications from the JSON file
    notifications = load_notifications()

    # Fetch the status data from Google Sheets
    status_data = get_expenses_status()

    if request.method == 'POST':
        try:
            # Extract data from the form
            name = request.POST.get('Name', '').strip()
            college_name = request.POST.get('College_Name', '').strip()
            location = request.POST.get('Location', '').strip()
            misc_expenses = float(request.POST.get('Misc_Expenses') or 0)
            travel_expenses = float(request.POST.get('Travel_Expenses') or 0)
            food_expenses = float(request.POST.get('Food_Expenses') or 0)
            purpose_of_travel = request.POST.get('POT', '').strip()
            date = request.POST.get('Date', '').strip()

            # Handle image uploads for each expense type
            misc_expenses_img = request.FILES.get('Misc_Expenses_img')
            travel_expenses_img = request.FILES.get('Travel_Expenses_img')
            food_expenses_img = request.FILES.get('Food_Expenses_img')

            misc_expenses_img_link = upload_to_drive(misc_expenses_img, '1_DZNFwErujaoUckmcd89bQ32flAi8wX-') if misc_expenses_img else None
            travel_expenses_img_link = upload_to_drive(travel_expenses_img, '1mbLxILEt47PkqYrp-EbQ_EUobBQO9LH7') if travel_expenses_img else None
            food_expenses_img_link = upload_to_drive(food_expenses_img, '1Q92dHTUzThquWbMB68GPxQ6LL3BY9shy') if food_expenses_img else None

            # Calculate Total_Amount automatically
            total_amount = misc_expenses + travel_expenses + food_expenses

            # Generate the next unique ID
            new_id = len(notifications) + 1

            # Prepare the notification (for JSON storage)
            notification = {
                'message': name,
                'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'role': request.session.get('email', 'Anonymous'),
                'status': 'Pending',
                'total_amount': total_amount,
                'college_name': college_name,
                'location': location,
                'misc_expenses': misc_expenses,
                'travel_expenses': travel_expenses,
                'food_expenses': food_expenses,
                'purpose_of_travel': purpose_of_travel,
                'date': date,
                'id': new_id,
                 'misc_expenses_img': misc_expenses_img_link,
                'travel_expenses_img': travel_expenses_img_link,
                'food_expenses_img': food_expenses_img_link,
                'query': status_data.get(new_id, {}).get('query', '')  # Add query from status_data
            }

            # Add the new notification to the list
            notifications.append(notification)

            # Save the updated notifications back to the JSON file
            save_notifications(notifications)

            # Prepare data for the spreadsheet in the correct order
            expenses_data = [
                name, college_name, location, misc_expenses, travel_expenses,
                food_expenses, purpose_of_travel, date, total_amount,
                0,  # Default value for 'deleted' column
                request.session.get('email', 'Anonymous'),  # 'created_by'
                datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  # 'dtm_created'
                None,  # 'updated_by'
                None,  # 'dtm_update'
                'Pending',  # Default value for 'Expenses_Status'
                'None',  # Default value for 'Query'
                new_id,  # Unique ID for the expense
                misc_expenses_img_link, travel_expenses_img_link, food_expenses_img_link
            ]

            # Save the expense data to the spreadsheet
            try:
                service = get_google_sheets_service()
                body = {'values': [expenses_data]}
                service.spreadsheets().values().append(
                    spreadsheetId=SPREADSHEET_ID,
                    range=RANGE_EXPENSES,
                    valueInputOption='RAW',
                    body=body
                ).execute()
                print("Expense data saved to spreadsheet successfully.")

            # After saving expense data, update the payroll totals
                update_payroll_totals(
                    spreadsheet_id='1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE',
                    expenses_dates_range='Expenses!H2:H',
                    expenses_amounts_range='Expenses!I2:I',
                    expenses_names_range='Expenses!A2:A',
                    expenses_status_range='Expenses!O2:O',
                    payroll_columns_ranges=[ 
                        'E-Payroll!C2:C',  # January
                        'E-Payroll!D2:D',  # February
                        'E-Payroll!E2:E',  # March
                        'E-Payroll!F2:F',  # April
                        'E-Payroll!G2:G',  # May
                        'E-Payroll!H2:H',  # June
                        'E-Payroll!I2:I',  # July
                        'E-Payroll!J2:J',  # August
                        'E-Payroll!K2:K',  # September
                        'E-Payroll!L2:L',  # October
                        'E-Payroll!M2:M',  # November
                        'E-Payroll!N2:N',  # December
                    ],
                    payroll_names_range='E-Payroll!A2:A',
                    credentials_path=GOOGLE_CREDENTIALS_PATH
                )


            except Exception as e:
                print(f"Error saving data to spreadsheet: {str(e)}")
                messages.error(request, "Error saving expense data to the spreadsheet.")

        except ValueError as ve:
            # Handle validation errors
            messages.error(request, f"Validation error: {str(ve)}")
        except Exception as e:
            # Handle any other errors
            messages.error(request, f"An error occurred: {str(e)}")

    # Filter notifications to show only those with status != 'accepted'
    filtered_notifications = [
        notification for notification in notifications
        if notification['status'] != 'accepted' and notification['id'] not in [entry[0] for entry in status_data]
    ]

    # Pass the filtered notifications to the template
    return render(request, 'pages/add_expenses.html', {'notifications': filtered_notifications})

#=== file store in drive====

def upload_to_drive(file, folder_id):
    """Uploads a file to Google Drive and returns the shareable link."""
    try:
        credentials = Credentials.from_service_account_file(
            GOOGLE_CREDENTIALS_PATH,
            scopes=['https://www.googleapis.com/auth/drive.file']
        )
        drive_service = build('drive', 'v3', credentials=credentials)
        file_data = io.BytesIO(file.read())
        
        file_metadata = {
            'name': file.name,
            'parents': [folder_id]
        }
        media = MediaIoBaseUpload(file_data, mimetype=file.content_type, resumable=True)
        uploaded_file = drive_service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, webViewLink'
        ).execute()
        
        return uploaded_file.get('webViewLink')
    except Exception as e:
        print(f"Error uploading file to Google Drive: {e}")
        return None

#=== file store in drive end====

def expenses_list(request):
    """View to fetch data from Google Sheets and render the invoice list."""
    import logging
    logger = logging.getLogger(__name__)

    def get_google_sheets_client():
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(
                'DjangoHUDApp/credentials/google_credentials.json',
                [
                    "https://www.googleapis.com/auth/spreadsheets",
                    "https://www.googleapis.com/auth/drive",
                ],
            )
            client = gspread.authorize(creds)
            sheet = client.open_by_url(
                "https://docs.google.com/spreadsheets/d/1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE/edit?gid=2061598985#gid=2061598985"
            )
            worksheet_name = "Expenses"
            worksheet = sheet.worksheet(worksheet_name)
            return worksheet
        except Exception as e:
            logger.error("Error obtaining Google Sheets client: %s", e)
            raise

    def get_spreadsheet_data_from_sheets():
        try:
            worksheet = get_google_sheets_client()
            rows = worksheet.get_all_values()
            if rows:
                logger.info("Rows fetched: %s", rows)  # Debug log
                header = rows[0]  # First row as column headers
                data = [
                    dict(zip(header, row))
                    for row in rows[1:]
                    if len(row) >= len(header) and row[9].strip() != '1'  # Exclude deleted rows
                ]
                logger.info("Parsed data: %s", data)  # Debug log
                return header, data
            return [], []
        except Exception as e:
            logger.error("Error retrieving Google Sheets data: %s", e)
            return [], []

    # Fetch the columns and table data
    columns, table_data = get_spreadsheet_data_from_sheets()

    # Debug log for data being passed to the template
    logger.info("Columns: %s, Table Data: %s", columns, table_data)

    # Render the data in the template
    return render(request, 'pages/Expenses_list.html', {'columns': columns, 'table_data': table_data})

'''
def update_expenses_status(request):
    if request.method == 'POST':
        try:
            # Parse the incoming request data
            data = json.loads(request.body)
            status = data.get("status", None)
            role = data.get("role", None)

            # Ensure status and role are provided
            if status is None or role is None:
                return JsonResponse({"success": False, "message": "Status and role are required"}, status=400)

            # Ensure the status is valid
            if status not in ['accepted', 'query']:
                return JsonResponse({"success": False, "message": "Invalid status"}, status=400)

            # Assuming the `SPREADSHEET_ID` and `RANGE_NAME` are set
            spreadsheet_id = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"  # Only the ID, not the full URL
            range_name = "Expenses!A2:R"  # Range should include all relevant columns

            # Load credentials from service account
            creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
            
            # Initialize Google Sheets API
            service = build('sheets', 'v4', credentials=creds)

            # Fetch the data from the Google Sheets
            sheet = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
            rows = sheet.get('values', [])

            if not rows:
                return JsonResponse({"success": False, "message": "No data found in the spreadsheet"}, status=404)

            # Print all rows to debug
            print(f"Rows fetched: {len(rows)}")
            for i, row in enumerate(rows):
                print(f"Row {i}: {row}")

            # Loop through rows to find the matching row
            matching_row_id = None
            for row_index, row in enumerate(rows):
                if len(row) > 13:  # Ensure row has enough columns
                    role_in_sheet = row[10]  # The 'role' is in column 12 (index 11)
                    status_in_sheet = row[14]  # The 'status' is in column 14 (index 13)

                    # Check if this row matches the 'role' and if the 'status' is not 'accepted'
                    if role_in_sheet == role and status_in_sheet != 'accepted':
                        matching_row_id = row_index + 2  # Google Sheets is 1-indexed
                        break

            if matching_row_id is None:
                return JsonResponse({"success": False, "message": "No matching row found"}, status=404)

            # Prepare the data to update the 15th column (O)
            values = [[status]]  # This is the new value for column 15 (O)

            body = {
                'values': values
            }

            # Update the spreadsheet
            result = service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=f"Expenses!O{matching_row_id}",
                valueInputOption="RAW",
                body=body
            ).execute()

            # If successful, return success response
            return JsonResponse({"success": True})

        except HttpError as err:
            logger.error(f"HttpError: {err}")  # Log the error
            return JsonResponse({"success": False, "message": f"HttpError: {str(err)}"}, status=500)
        except Exception as e:
            logger.error(f"Exception: {e}")  # Log the error
            return JsonResponse({"success": False, "message": f"Exception: {str(e)}"}, status=500)

    return JsonResponse({"success": False, "message": "Invalid request method"}, status=400)

'''

# Set up logging
logger = logging.getLogger(__name__)

SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH  # Replace with your actual path
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SPREADSHEET_ID = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"
RANGE_NAME = "Expenses!A2:R"  # Update this range if needed

'''

def update_expenses_status(request):
    if request.method == 'POST':
        try:
            # Parse the incoming request data
            data = json.loads(request.body)
            status = data.get("status")
            role = data.get("role")
            input_id = str(data.get("id"))  # Convert id to string for comparison

            # Ensure required fields are provided
            if not status or not role or not input_id:
                return JsonResponse({"success": False, "message": "Status, role, and id are required"}, status=400)

            # Ensure the status is valid
            if status not in ['accepted', 'query']:
                return JsonResponse({"success": False, "message": "Invalid status"}, status=400)

            # Load credentials from the service account
            creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)

            # Initialize the Google Sheets API
            service = build('sheets', 'v4', credentials=creds)

            # Fetch the data from the Google Sheets
            sheet = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
            rows = sheet.get('values', [])

            if not rows:
                return JsonResponse({"success": False, "message": "No data found in the spreadsheet"}, status=404)

            # Loop through rows to find the matching row based on `id`
            matching_row_id = None
            for row_index, row in enumerate(rows):
                if len(row) > 16:  # Ensure row has enough columns
                    id_in_sheet = row[16]  # Column Q (index 16)
                    role_in_sheet = row[10]  # Column K (index 10)
                    status_in_sheet = row[14]  # Column O (index 14)

                    # Check if this row matches the `id` and the `role`, and if the `status` is not 'accepted'
                    if id_in_sheet == input_id and role_in_sheet == role and status_in_sheet != 'accepted':
                        matching_row_id = row_index + 2  # Google Sheets is 1-indexed
                        break

            if matching_row_id is None:
                return JsonResponse({"success": False, "message": "No matching row found for the provided id"}, status=404)

            # Prepare the data to update the 15th column (O)
            values = [[status]]  # This is the new value for column 15 (O)

            body = {
                'values': values
            }

            # Update the spreadsheet
            service.spreadsheets().values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=f"Expenses!O{matching_row_id}",
                valueInputOption="RAW",
                body=body
            ).execute()

            # After saving expense data, update the payroll totals
            update_payroll_totals(
                spreadsheet_id='1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE',
                expenses_dates_range='Expenses!H2:H',
                expenses_amounts_range='Expenses!I2:I',
                expenses_names_range='Expenses!A2:A',
                expenses_status_range='Expenses!O2:O',
                payroll_columns_ranges=[
                    'E-Payroll!C2:C',  # January
                    'E-Payroll!D2:D',  # February
                    'E-Payroll!E2:E',  # March
                    'E-Payroll!F2:F',  # April
                    'E-Payroll!G2:G',  # May
                    'E-Payroll!H2:H',  # June
                    'E-Payroll!I2:I',  # July
                    'E-Payroll!J2:J',  # August
                    'E-Payroll!K2:K',  # September
                    'E-Payroll!L2:L',  # October
                    'E-Payroll!M2:M',  # November
                    'E-Payroll!N2:N',  # December
                ],
                payroll_names_range='E-Payroll!A2:A',
                credentials_path=GOOGLE_CREDENTIALS_PATH
            )

            # Return success response
            return JsonResponse({"success": True})

        except HttpError as err:
            logger.error(f"HttpError: {err}")  # Log the error
            return JsonResponse({"success": False, "message": f"HttpError: {str(err)}"}, status=500)
        except Exception as e:
            logger.error(f"Exception: {e}")  # Log the error
            return JsonResponse({"success": False, "message": f"Exception: {str(e)}"}, status=500)

    return JsonResponse({"success": False, "message": "Invalid request method"}, status=400)
  
'''

NOTIFICATIONS_FILE_PATH = os.path.join(settings.BASE_DIR, 'DjangoHUDApp', 'notifications.json')

def accept_status(request):
    if request.method == 'POST':
        try:
            # Parse the incoming request data
            data = json.loads(request.body)
            status = data.get("status")
            role = data.get("role")
            input_id = str(data.get("id")).strip()  # Convert id to string for comparison and strip any extra spaces

            # Ensure required fields are provided
            if not status or not role or not input_id:
                return JsonResponse({"success": False, "message": "Status, role, and id are required"}, status=400)

            # Ensure the status is valid
            if status not in ['accepted', 'query']:
                return JsonResponse({"success": False, "message": "Invalid status"}, status=400)

            # Load credentials from the service account
            creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=["https://www.googleapis.com/auth/spreadsheets"])

            # Initialize the Google Sheets API
            service = build('sheets', 'v4', credentials=creds)

            # Fetch the data from the Google Sheets
            sheet = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
            rows = sheet.get('values', [])

            if not rows:
                return JsonResponse({"success": False, "message": "No data found in the spreadsheet"}, status=404)

            # Loop through rows to find the matching row based on `id`
            matching_row_id = None
            for row_index, row in enumerate(rows):
                if len(row) > 16:  # Ensure row has enough columns
                    id_in_sheet = str(row[16]).strip()  # Ensure we are comparing strings and stripping spaces
                    role_in_sheet = row[10]
                    status_in_sheet = row[14]

                    # Log comparison of values
                    logger.debug(f"Comparing: ID {id_in_sheet} == {input_id}, Role {role_in_sheet} == {role}, Status {status_in_sheet} != 'accepted'")

                    # Check if this row matches the `id` and the `role`, and if the `status` is not 'accepted'
                    if id_in_sheet == input_id and role_in_sheet == role and status_in_sheet != 'accepted':
                        matching_row_id = row_index + 2  # Google Sheets is 1-indexed
                        break

            if matching_row_id is None:
                return JsonResponse({"success": False, "message": "No matching row found for the provided id"}, status=404)

            # Prepare the data to update the 15th column (O)
            values = [[status]]  # This is the new value for column 15 (O)

            body = {
                'values': values
            }

            # Update the spreadsheet
            service.spreadsheets().values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=f"Expenses!O{matching_row_id}",
                valueInputOption="RAW",
                body=body
            ).execute()

            logger.info("Spreadsheet updated successfully.")

            # Check if the notifications file exists, create if necessary
            if not os.path.exists(NOTIFICATIONS_FILE_PATH):
                logger.info("Notifications file not found, creating new one.")
                with open(NOTIFICATIONS_FILE_PATH, 'w') as file:
                    json.dump([], file)  # Initialize with an empty list

            # Load the existing notifications from the JSON file
            with open(NOTIFICATIONS_FILE_PATH, 'r') as file:
                notifications = json.load(file)

            # Log current notifications loaded
            logger.debug(f"Loaded notifications: {notifications}")

            # Update the notification that matches the ID in the JSON
            notification_found = False
            for notification in notifications:
                logger.debug(f"Checking notification with ID {notification['id']} against input ID {input_id}")
                if str(notification['id']).strip() == input_id:
                    notification['status'] = status
                    notification['timestamp'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    notification_found = True
                    logger.info(f"Notification for ID {input_id} updated successfully.")
                    break

            if not notification_found:
                logger.warning(f"No notification found for ID {input_id}. No update was made to the notifications.")

            # Save the updated notifications back to the JSON file
            with open(NOTIFICATIONS_FILE_PATH, 'w') as file:
                json.dump(notifications, file, indent=4)

            # Return success response
            return JsonResponse({"success": True})

        except HttpError as err:
            logger.error(f"HttpError: {err}")  # Log the error
            return JsonResponse({"success": False, "message": f"HttpError: {str(err)}"}, status=500)
        except Exception as e:
            logger.error(f"Exception: {e}")  # Log the error
            return JsonResponse({"success": False, "message": f"Exception: {str(e)}"}, status=500)

    return JsonResponse({"success": False, "message": "Invalid request method"}, status=400)

#=========================================================================================================================

#============================================== Invoice ==================================================================

RANGE_NAMES1 = 'college_Invoice!A:AA'

def add_college_invoice(request):
    if request.method == 'POST':
        invoice_no = request.POST.get('Invoice_No')
        invoice_date = request.POST.get('InvoiceDate')
        name = request.POST.get('Name')
        address = request.POST.get('Address')
        description_of_service = request.POST.get('Description_of_Service')
        quantity = float(request.POST.get('Quantity', 0))
        rate = float(request.POST.get('Rate', 0))
        per = request.POST.get('Per')
        amount = quantity * rate
        gst_percentage = float(request.POST.get('GST', 0))
        grand_total = amount + (amount * gst_percentage / 100)
        grand_total_words = num2words(grand_total, lang='en').capitalize() + " only"

        # Resolve the static logo URL
        logo_url = request.build_absolute_uri(static('img/logo.png'))

        # Additional data that was missing
        pan_no = request.POST.get('Pan_No', 'Not Provided')
        gst_no = request.POST.get('GST_No', 'Not Provided')
        bank_name = request.POST.get('Bank_Name', 'Not Provided')
        account_name = request.POST.get('Account_Name', 'Not Provided')
        account_no = request.POST.get('Account_No', 'Not Provided')
        branch = request.POST.get('Branch', 'Not Provided')
        ifsc_code = request.POST.get('IFSC_Code', 'Not Provided')

        created_by = request.session.get('email', 'Anonymous')
        dtm_created = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        updated_by = request.session.get('email', None) or "Not Updated"
        dtm_update = None
        deleted = 0  # Default value for deleted column

        new_row = [
            invoice_no, invoice_date, name, address, description_of_service,
            quantity, rate, per, amount, gst_percentage, grand_total,
            pan_no, gst_no, bank_name, account_name, account_no, branch,
            ifsc_code, deleted, created_by, dtm_created, updated_by, dtm_update
        ]

        try:
            # Append data to the spreadsheet (pseudo-code, replace with actual API call)
            body = {'values': [new_row]}
            service.spreadsheets().values().append(
                spreadsheetId=SPREADSHEET_ID,
                range=RANGE_NAMES1,
                valueInputOption='RAW',
                body=body
            ).execute()

        except Exception as e:
            return HttpResponse(f"Error occurred while updating the spreadsheet: {str(e)}")

        context = {
            'invoice_no': invoice_no,
            'invoice_date': invoice_date,
            'name': name,
            'address': address,
            'description_of_service': description_of_service,
            'quantity': quantity,
            'rate': rate,
            'per': per,
            'amount': amount,
            'gst_percentage': gst_percentage,
            'grand_total': grand_total,
            'grand_total_words': grand_total_words,
            'logo_url': logo_url,
            'pan_no': pan_no,
            'gst_no': gst_no,
            'bank_name': bank_name,
            'account_name': account_name,
            'account_no': account_no,
            'branch': branch,
            'ifsc_code': ifsc_code,
            'created_by': created_by,
            'dtm_created': dtm_created
        }

        html_string = render_to_string('pages/invoice.html', context)
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Invoice_{invoice_no}.pdf"'

        pisa_status = pisa.CreatePDF(html_string, dest=response)
        if pisa_status.err:
            return HttpResponse(f"PDF generation failed: {pisa_status.err}")

        return response

    return render(request, 'pages/add_college_invoice.html')

RANGE_NAMES = 'Trainer_invoice!A:AC'

def add_Trainer_invoice(request):
    if request.method == 'POST':
        # Get form data
        invoice_no = request.POST.get('Invoice_No')
        invoice_date = request.POST.get('Invoice_Date')
        name = request.POST.get('Name')
        address = request.POST.get('Address')
        misc_expenses = float(request.POST.get('Misc_Expenses', 0))
        travel_expenses = float(request.POST.get('Travel_Expenses', 0))
        food_expenses = float(request.POST.get('Food_Expenses', 0))
        purpose_of_travel = request.POST.get('Purpose_of_Travel')
        company = request.POST.get('Company')
        mode = request.POST.get('Mode')
        tg_hours = float(request.POST.get('TG_Hours', 0))
        training_fees = float(request.POST.get('Training_Fees', 0))
        training_date = request.POST.get('Training_date')

        # Calculate totals
        amount = misc_expenses + travel_expenses + food_expenses + training_fees
        gst_percentage = float(request.POST.get('GST%', 0))
        gst_amount = training_fees * gst_percentage / 100  # GST only on training fees
        grand_total = amount + gst_amount
        grand_total_words = num2words(grand_total, lang='en').capitalize() + " only"

        # Generate absolute URL for the logo
        logo_url = request.build_absolute_uri(static('img/logo.png'))
        # Additional details
        pan_no = request.POST.get('Pan_No', 'Not Provided')
        gst_no = request.POST.get('GST_No', 'Not Provided')
        bank_name = request.POST.get('Bank_Name', 'Not Provided')
        account_name = request.POST.get('Account_Name', 'Not Provided')
        account_no = request.POST.get('Acc_No', 'Not Provided')
        branch = request.POST.get('Branch', 'Not Provided')
        ifsc_code = request.POST.get('IFSC_Code', 'Not Provided')

        # Audit trail
        created_by = request.session.get('email', 'Anonymous')
        dtm_created = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        # Add data to Google Sheets (optional)
        new_row = [
            invoice_no, invoice_date, name, address, misc_expenses, travel_expenses,
            food_expenses, purpose_of_travel, company, mode, tg_hours, training_fees,
            training_date, amount, gst_percentage, grand_total, pan_no, gst_no,
            bank_name, account_name, account_no, branch, ifsc_code, created_by, dtm_created
        ]

        try:
            body = {'values': [new_row]}
            if service:
                service.spreadsheets().values().append(
                    spreadsheetId=SPREADSHEET_ID,
                    range=RANGE_NAMES,
                    valueInputOption='RAW',
                    body=body
                ).execute()
        except Exception as e:
            return HttpResponse(f"Error occurred while updating the spreadsheet: {str(e)}")

        # Prepare context for the PDF
        context = {
            'invoice_no': invoice_no,
            'invoice_date': invoice_date,
            'name': name,
            'address': address,
            'misc_expenses': misc_expenses,
            'travel_expenses': travel_expenses,
            'food_expenses': food_expenses,
            'purpose_of_travel': purpose_of_travel,
            'company': company,
            'mode': mode,
            'tg_hours': tg_hours,
            'training_fees': training_fees,
            'training_date': training_date,
            'amount': amount,
            'gst_percentage': gst_percentage,
            'grand_total': grand_total,
            'grand_total_words': grand_total_words,
            'logo_url': logo_url,
            'pan_no': pan_no,
            'gst_no': gst_no,
            'bank_name': bank_name,
            'account_name': account_name,
            'account_no': account_no,
            'branch': branch,
            'ifsc_code': ifsc_code,
            'created_by': created_by,
            'dtm_created': dtm_created
        }

        # Render the PDF
        html_string = render_to_string('pages/Trainer_invoice.html', context)
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Invoice_{invoice_no}.pdf"'

        # Generate PDF using pisa
        pisa_status = pisa.CreatePDF(html_string, dest=response)
        if pisa_status.err:
            return HttpResponse(f"PDF generation failed: {pisa_status.err}")

        return response

    return render(request, 'pages/add_trainer_invoice.html')

#=========================================================================================================================

#======================================== Payroll ================================================

RANGE_WORK_INCOME = 'work_income!A:Z'
RANGE_WORK_TIME = 'work_time!A:O'
RANGE_PROFILE = 'profile!A:AP'
RANGE_WORKING_DAYS = 'Working_days!A:C'
#this is for find the work_income sheet

def update_work_income():
    # Authenticate with Google Sheets API
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH)
    service = build('sheets', 'v4', credentials=credentials)

    # Get data from the profile sheet (income details)
    result_profile = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_PROFILE).execute()
    profile_data = result_profile.get('values', [])
    
    # Get data from the working_days sheet
    result_working_days = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORKING_DAYS).execute()
    working_days_data = result_working_days.get('values', [])

    # Get data from the work_time sheet
    result_work_time = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_TIME).execute()
    work_time_data = result_work_time.get('values', [])

    if not work_time_data or not profile_data or not working_days_data:
        print("Missing required data from one or more sheets.")
        return

    # Prepare data for work_income sheet
    work_income_data = []
    header = ["email", "emp_id"] + [dt(2024, month, 1).strftime('%b') for month in range(1, 13)]
    work_income_data.append(header)  # Add header

    # Get working days for each month from the Working_days sheet
    working_days = {}
    for wd_row in working_days_data[1:]:  # Skip header row
        try:
            # Normalize the month name to short format (e.g., "Jan", "Feb")
            month_name = dt.strptime(wd_row[0], '%b').strftime('%b')  
            total_days = int(wd_row[2])  # Total days in the month
            working_days[month_name] = total_days
            # print(f"Total working days for {month_name}: {total_days}")
        except ValueError:
            print(f"Skipping invalid data in Working_days sheet: {wd_row}")
            continue  # Skip invalid rows

    # Process each row in the work_time sheet
    for row in work_time_data[1:]:  # Skip header row
        email = row[0] if len(row) > 0 else ""
        emp_id = row[1] if len(row) > 1 else ""

        # Get income from profile sheet by matching email
        income = 0
        for profile_row in profile_data[1:]:  # Skip header row
            if profile_row[1] == email:  # Email is in the second column of profile sheet
                income = float(profile_row[9])  # Income is in the 10th column
                # print("Income is", income)
                break

        # Prepare the row for work_income sheet with calculated income for each month
        monthly_incomes = [email, emp_id]
        
        for month in range(1, 13):
            month_name = dt(2024, month, 1).strftime('%b')  # Get the month name (e.g., "Jan", "Feb", etc.)
            # Get working days for the month
            month_working_days = working_days.get(month_name, 0)
            
            # Get working days by person from work_time sheet (parse the time string)
            person_working_days = 0
            for work_time_row in work_time_data[1:]:
                if work_time_row[0] == email:
                    time_str = work_time_row[month + 1]  # Get the corresponding month data (Jan is at index 3)
                    if time_str:
                        # Extract the working days (e.g., 2.0 from "18:19:00 Hr (2.0 days)")
                        try:
                            days_str = time_str.split('(')[-1].split(' ')[0]  # Extract the days value
                            person_working_days = float(days_str)
                            # print(f"Person's working days for {email} in {month_name}: {person_working_days}")
                        except ValueError:
                            print(f"Invalid working days format for {email} in month {month}: {time_str}")
                    break

            # Calculate income for the month
            if month_working_days > 0:
                monthly_income = (income / month_working_days) * person_working_days
                # print(f"Monthly income for {email} in {month_name}: {monthly_income}")
            else:
                monthly_income = 0
                print(f"Monthly income for no work {email} in {month_name}: {monthly_income}")

            # Add the monthly income to the row
            monthly_incomes.append(monthly_income)

        # Append the row to work_income_data
        work_income_data.append(monthly_incomes)

    # Update work_income sheet
    body = {
        'values': work_income_data
    }
    service.spreadsheets().values().update(
        spreadsheetId=SPREADSHEET_ID,
        range=RANGE_WORK_INCOME,
        valueInputOption='RAW',
        body=body
    ).execute()

    print("work_income sheet updated successfully.")

# Google Sheets API setup
RANGE_WORK_INCOME = 'work_income!A:Z'
RANGE_WORK_PAYROLL = 'Payroll!A:Z'
RANGE_E_PAYROLL = 'E-Payroll!A:Z'
RANGE_I_PAYROLL = 'I-Payroll!A:Z'
#add all sheets

def create_payroll_sheet():
    try:
        # Authenticate with Google Sheets API
        credentials = Credentials.from_service_account_file(
            GOOGLE_CREDENTIALS_PATH, scopes=SCOPES
        )
        service = build('sheets', 'v4', credentials=credentials)

        # Read data from the work_income sheet
        sheet = service.spreadsheets()
        work_income_result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_INCOME).execute()
        work_income_values = work_income_result.get('values', [])
        # print("Work Income Values:", work_income_values)

        if not work_income_values or len(work_income_values) <= 1:
            return JsonResponse({"message": "No data found in work_income sheet."}, status=404)

        # Read data from the E-Payroll sheet
        e_payroll_result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_E_PAYROLL).execute()
        e_payroll_values = e_payroll_result.get('values', [])
        # print("E-Payroll Values:", e_payroll_values)

        # Read data from the I-Payroll sheet
        i_payroll_result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_I_PAYROLL).execute()
        i_payroll_values = i_payroll_result.get('values', [])
        # print("I-Payroll Values:", i_payroll_values)

        # Prepare data for the Payroll sheet
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        payroll_data = [["Email", "Employee ID"] + months]  # Add header row

        # Create dictionaries for quick lookup
        work_income_dict = {row[1]: row for row in work_income_values[1:] if len(row) >= 2}  # Map emp_id to row
        e_payroll_dict = {row[1]: row for row in e_payroll_values[1:] if len(row) >= 2}  # Map emp_id to row
        i_payroll_dict = {row[1]: row for row in i_payroll_values[1:] if len(row) >= 2}  # Map emp_id to row

        # Process each employee
        for row in work_income_values[1:]:  # Skip the header row from work_income
            if len(row) >= 2:  # Ensure the row has at least two columns
                email = row[0]
                emp_id = row[1]
                monthly_totals = []

                # print(f"Processing emp_id: {emp_id}")
                for month_index in range(2, 14):  # Iterate over months (columns 3 to 14)
                    work_income_amount = float(work_income_dict.get(emp_id, [0] * 14)[month_index] or 0)
                    expences_amount = float(e_payroll_dict.get(emp_id, [0] * 14)[month_index] or 0)
                    incentive_amount = float(i_payroll_dict.get(emp_id, [0] * 14)[month_index] or 0)

                    total_amount = work_income_amount + expences_amount + incentive_amount
                    
                    # print(f"Month {months[month_index - 2]}: Total Amount for emp_id {emp_id} = {total_amount}")
                    monthly_totals.append(total_amount)

                payroll_data.append([email, emp_id] + monthly_totals)
        # Debug Payroll Data
        # print("Payroll data being prepared:")
        # for data_row in payroll_data:
        #     print(data_row)
        # Write data to the Payroll sheet
        body = {
            'values': payroll_data
        }
        sheet.values().update(
            spreadsheetId=SPREADSHEET_ID,
            range=RANGE_WORK_PAYROLL,
            valueInputOption='RAW',
            body=body
        ).execute()
        print("Payroll data is successfully store")

        return JsonResponse({"message": "Payroll sheet created successfully."}, status=200)

    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

RANGE_WORK_PAYROLL = 'Payroll!A:Z'
#show thw data on payroll webpage

def fetch_payroll_data():
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_PAYROLL).execute()
    values = result.get('values', [])
    return values

RANGE_WORK_PAYROLL2 = 'Profile!A:Z'

def fetch_profile_data():
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_PAYROLL2).execute()
    values = result.get('values', [])
    return values

RANGE_WORK_PAYROLL3 = 'work_time!A:Z'

def fetch_work_time_data():
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_PAYROLL3).execute()
    values = result.get('values', [])
    return values

RANGE_WORK_PAYROLL4 = 'I-Payroll!A:Z'

def fetch_i_payroll_data():
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_PAYROLL4).execute()
    values = result.get('values', [])
    return values

RANGE_WORK_PAYROLL5 = 'E-Payroll!A:Z'

def fetch_E_payroll_data():
    creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_PAYROLL5).execute()
    values = result.get('values', [])
    return values

@csrf_exempt
def payroll(request):
    if request.method == 'POST':
        emp_id = request.POST.get('employee_id')
        month = request.POST.get('month')
        request_type = request.POST.get('request_type', 'pdf')  # Default to PDF generation

        # Map month to column index (January starts at index 2)
        month_to_column = {
            "January": 2, "February": 3, "March": 4, "April": 5, "May": 6,
            "June": 7, "July": 8, "August": 9, "September": 10, "October": 11,
            "November": 12, "December": 13
        }

        # Fetch payroll, profile, and work time data
        payroll_data = fetch_payroll_data()  # Implement this function to return payroll data
        profile_data = fetch_profile_data()  # Implement this function to return profile data
        work_time_data = fetch_work_time_data()  # Implement this function to return work time data
        i_payroll_data = fetch_i_payroll_data()
        e_payroll_data = fetch_E_payroll_data()

        # Initialize variables for payroll details
        total_amount = "Not Found"
        basic_pay = hra = other_allowance = advance = total_deductions = net_pay = expenses = "0.00"
        employee_name = "Not Found"  # Default value for employee name
        working_days = "Not Found"  # Default value for working days

        # Get the current pay date using the now() function
        pay_date = datetime.datetime.now().strftime("%Y-%m-%d")  # Current date in 'YYYY-MM-DD' format
        
        # Search for employee's payroll data
        for row in payroll_data[1:]:  # Skip the header row
            if len(row) > 1 and row[1].strip() == emp_id.strip():  # Check emp_id matches (payroll!B), stripping spaces
                column_index = month_to_column.get(month)
                if column_index and len(row) > column_index:
                    total_amount = row[column_index]
                    basic_pay = row[2]
                    hra = row[3]
                    other_allowance = row[4]
                    advance = row[5]
                    total_deductions = row[6]
                    net_pay = row[7]
                break
        
        # Fetch the employee name from profile data based on emp_id
        for profile in profile_data[1:]:  # Skip the header row
            if profile[7].strip() == emp_id.strip():  # Match emp_id (profile!B2:B), stripping spaces
                employee_name = profile[0]  # Get the corresponding employee_name (profile!A)
                basic_pay = profile[9]  # Get the basic pay from profile[9]
                break

        # Fetch the working days from work time data based on emp_id and month
        for work_time_row in work_time_data[1:]:  # Skip the header row
            if work_time_row[1].strip() == emp_id.strip():  # Match emp_id (work_time!B2:B), stripping spaces
                month_column_index = month_to_column.get(month)  # Find the corresponding month column
                if month_column_index and len(work_time_row) > month_column_index:
                    working_days = work_time_row[month_column_index]  # Get the working days for the month
                break
       
        # Fetch other_allowance from I-Payroll data
        for row in i_payroll_data[1:]:  # Skip the header row
            if len(row) > 1 and row[1].strip() == emp_id.strip():  # Check if emp_id matches I-Payroll!B2:B
                column_index = month_to_column.get(month)  # Get the corresponding month column index
                if column_index and len(row) > column_index:  # Ensure the column exists in the row
                    try:
                        # Convert values to float before performing subtraction
                        total_value = float(row[column_index])  # Value from the I-Payroll sheet for the month
                        basic_pay_value = float(basic_pay)  # Ensure basic_pay is also a number
                        other_allowance = total_value - basic_pay_value  # Calculate other_allowance
                    except ValueError:
                        # Handle cases where conversion to float fails
                        other_allowance = "0.00"
                break 
        
        # Fetch expenses from E-Payroll data
        for row in e_payroll_data[1:]:  # Skip the header row
            if len(row) > 1 and row[1].strip() == emp_id.strip():  # Match emp_id with E-Payroll!B2:B
                column_index = month_to_column.get(month)  # Get the corresponding month column index
                if column_index and len(row) > column_index:  # Ensure the column exists in the row
                    try:
                        expenses = float(row[column_index])  # Fetch the expenses value
                    except ValueError:
                        expenses = "0.00"  # Default value if conversion fails
                break

        if request_type == 'json':  # Handle JSON response
            return JsonResponse({
                "total_amount": total_amount,
                "basic_pay": basic_pay,
                "hra": hra,
                "other_allowance": other_allowance,
                "advance": advance,
                "total_deductions": total_deductions,
                "net_pay": net_pay,
                "employee_name": employee_name,  # Include employee name in JSON response
                "working_days": working_days,  # Include working days in JSON response
                "expenses": expenses,  # Include expenses in JSON response
            })

        # Fetch the CSRF token for the PDF response
        csrf_token = get_token(request)

        # Prepare context for the PDF generation
        context = {
            'emp_id': emp_id,
            'month': month,
            'pay_date': pay_date,  # Include the pay_date in the context
            'total_amount': total_amount,
            'basic_pay': basic_pay,
            'hra': hra,
            'other_allowance': other_allowance,
            'advance': advance,
            'total_deductions': total_deductions,
            'net_pay': net_pay,
            'employee_name': employee_name,  # Add employee_name to context
            'working_days': working_days,  # Add working_days to context
            'total_earnings': float(basic_pay) + float(hra) + float(other_allowance),
            'total_amount_in_words': convert_amount_to_words(total_amount),
            'csrf_token': csrf_token,  # Pass CSRF token to context for PDF generation
            'expenses': expenses,  # Add expenses to context
        }

        # Render the HTML template for the payroll slip
        html_string = render_to_string('pages/payroll_slip.html', context)

        # Create PDF from HTML string using xhtml2pdf
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Payroll_Slip_{emp_id}_{month}.pdf"'

        # Generate PDF
        pisa_status = pisa.CreatePDF(html_string, dest=response)

        if pisa_status.err:
            return HttpResponse(f"PDF generation failed: {pisa_status.err}")

        return response

    return render(request, "pages/payroll.html")

def convert_amount_to_words(amount):
    try:
        amount_in_words = num2words(float(amount), to='currency', currency='INR')
        return amount_in_words
    except ValueError:
        return "Amount in words conversion failed"
 
def payroll_slip(request):
    # Your logic to render or generate the payroll slip
    return render(request, "pages/payroll_slip.html")

def update_payroll_totals(spreadsheet_id, expenses_dates_range, expenses_amounts_range, expenses_names_range,
                          expenses_status_range, payroll_columns_ranges, payroll_names_range, credentials_path):
    # Define the scope
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

    # Load the credentials
    credentials = Credentials.from_service_account_file(credentials_path, scopes=SCOPES)
    # Build the Google Sheets API service
    service = build('sheets', 'v4', credentials=credentials)

    # Fetch data from the Expenses sheet (dates, amounts, names, and status)
    expenses_dates_data = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=expenses_dates_range
    ).execute()

    expenses_amounts_data = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=expenses_amounts_range
    ).execute()

    expenses_names_data = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=expenses_names_range
    ).execute()

    expenses_status_data = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=expenses_status_range
    ).execute()

    # Fetch data from the E-Payroll sheet (names and columns for all months)
    payroll_columns_data = []
    for payroll_range in payroll_columns_ranges:
        data = service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range=payroll_range
        ).execute()
        payroll_columns_data.append(data)

    payroll_names_data = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=payroll_names_range
    ).execute()

    # Get the values from the fetched data
    expenses_dates = expenses_dates_data.get('values', [])
    expenses_amounts = expenses_amounts_data.get('values', [])
    expenses_names = expenses_names_data.get('values', [])
    expenses_status = expenses_status_data.get('values', [])
    payroll_names = payroll_names_data.get('values', [])

    # Initialize a dictionary to store totals for each name and month
    totals = {i: {} for i in range(1, 13)}  # Key = month (1-12), value = {name: total}

    # Loop through each row in Expenses to check the month, status, and sum the amounts for each name
    for i in range(len(expenses_dates)):
        # Extract the date, amount, name, and status
        date_str = expenses_dates[i][0]
        amount = float(expenses_amounts[i][0]) if expenses_amounts[i] else 0
        name = expenses_names[i][0] if expenses_names[i] else None
        status = expenses_status[i][0] if expenses_status[i] else None

        # Parse the date and check the month
        try:
            date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d')  # Adjust the date format as needed
            month = date_obj.month
            
            # Only process if there's a valid name, amount > 0, and status is 'accepted'
            if name and amount > 0 and status == 'accepted':
                if name not in totals[month]:
                    totals[month][name] = 0
                totals[month][name] += amount
        except ValueError:
            # If the date is invalid, skip the entry
            print(f"Skipping invalid date: {date_str}")

    # Prepare the body for the update
    updated_values = {i: [] for i in range(1, 13)}  # Prepare for each month

    # Loop through payroll names and add the corresponding totals to the payroll columns
    for i, payroll_name in enumerate(payroll_names):
        name = payroll_name[0] if payroll_name else None
        if name:
            for month in range(1, 13):
                # Add total for each month
                total = totals[month].get(name, 0)
                updated_values[month].append([total])

    # Update E-Payroll columns for all months
    for month in range(1, 13):
        if updated_values[month]:
            body = {'values': updated_values[month]}
            result = service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=payroll_columns_ranges[month - 1],
                valueInputOption='RAW',
                body=body
            ).execute()

    print("Payroll update complete.")

# Example usage of the function:
update_payroll_totals(
    spreadsheet_id='1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE',
    expenses_dates_range='Expenses!H2:H',
    expenses_amounts_range='Expenses!I2:I',
    expenses_names_range='Expenses!A2:A',
    expenses_status_range='Expenses!O2:O',
    payroll_columns_ranges=[
        'E-Payroll!C2:C',  # January
        'E-Payroll!D2:D',  # February
        'E-Payroll!E2:E',  # March
        'E-Payroll!F2:F',  # April
        'E-Payroll!G2:G',  # May
        'E-Payroll!H2:H',  # June
        'E-Payroll!I2:I',  # July
        'E-Payroll!J2:J',  # August
        'E-Payroll!K2:K',  # September
        'E-Payroll!L2:L',  # October
        'E-Payroll!M2:M',  # November
        'E-Payroll!N2:N',  # December
    ],
    payroll_names_range='E-Payroll!A2:A',
    credentials_path=GOOGLE_CREDENTIALS_PATH
)

# Replace these with your actual credentials and spreadsheet details
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH  # Update with actual path
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'

# Build the Google Sheets service
def build_service():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    return service

# Fill all empty cells with 0
def fill_empty_cells(service, range_to_check):
    try:
        # Fetch the existing data
        response = service.spreadsheets().values().get(
            spreadsheetId=SPREADSHEET_ID,
            range=range_to_check
        ).execute()

        rows = response.get("values", [])
        updates = []
        max_columns = 12  # Define the maximum number of columns to check (adjust if needed)

        # Normalize rows to have the same number of columns
        for row_index, row in enumerate(rows):
            row_length = len(row)
            if row_length < max_columns:
                rows[row_index].extend([""] * (max_columns - row_length))

        # Fill in missing rows with empty cells
        if len(rows) < 50:  # Adjust this if you expect more rows in your sheet
            for _ in range(50 - len(rows)):
                rows.append([""] * max_columns)

        # Check each cell and create updates for empty cells
        for row_index, row in enumerate(rows, start=2):  # Start from row 2 (to skip headers)
            for col_index, cell in enumerate(row):
                if not cell:  # If the cell is empty
                    cell_range = f"{chr(67 + col_index)}{row_index}"  # Convert to A1 notation
                    updates.append({
                        "range": f"I-Payroll!{cell_range}",
                        "values": [[0]]
                    })

        # Batch update all empty cells to 0
        if updates:
            body = {"valueInputOption": "RAW", "data": updates}
            service.spreadsheets().values().batchUpdate(
                spreadsheetId=SPREADSHEET_ID,
                body=body
            ).execute()
            print("All empty cells filled with 0.")
        else:
            print("No empty cells found.")
    except Exception as e:
        print(f"Error while filling empty cells: {e}")

# Fetch data from Google Sheets
def fetch_training_data(service, ranges):
    try:
        response = service.spreadsheets().values().batchGet(
            spreadsheetId=SPREADSHEET_ID,
            ranges=ranges
        ).execute()
        return response
    except HttpError as err:
        print(f"HttpError: {err}")
    except Exception as e:
        print(f"Exception: {e}")

# Process incentives and aggregate data
def process_incentives(training_name, incentive_data, date_data, name_data):
    aggregated_incentives = {}

    for incentive, date, name in zip(incentive_data, date_data, name_data):
        value_in_incentive = incentive[0] if incentive and incentive[0] else 0
        training_date = date[0] if date and date[0] else '0000-00-00'
        name_in_training = name[0] if name and name[0] else 'Unknown'

        if not value_in_incentive or not training_date or not name_in_training:
            continue

        if isinstance(value_in_incentive, str) and value_in_incentive.isdigit():
            try:
                month = datetime.datetime.strptime(training_date, '%Y-%m-%d').month
                key = (name_in_training, month)

                if key not in aggregated_incentives:
                    aggregated_incentives[key] = 0

                aggregated_incentives[key] += int(value_in_incentive)
            except ValueError as ve:
                print(f"Invalid date format for {training_date}: {ve}")
        else:
            print(f"Invalid incentive value for {name_in_training}: {value_in_incentive}")

    return aggregated_incentives

# Update payroll sheet with incentives
def update_payroll_with_incentives(service, payroll_names, base_salaries, aggregated_incentives):
    updates = []

    for (name, month), total_incentive in aggregated_incentives.items():
        for j, payroll_row in enumerate(payroll_names):
            payroll_name = payroll_row[0].strip() if payroll_row and payroll_row[0] else None
            if not payroll_name:
                continue

            if payroll_name == name:
                base_salary = (
                    int(base_salaries[j][0]) if j < len(base_salaries) and base_salaries[j] and base_salaries[j][0].isdigit() else 0
                )
                total_amount = base_salary + total_incentive
                column_letter = chr(64 + month + 2)
                update_range = f"I-Payroll!{column_letter}{j + 2}"
                updates.append({
                    "range": update_range,
                    "values": [[total_amount]]
                })
                break
        else:
            print(f"Warning: Name '{name}' not found in payroll sheet.")

    if updates:
        body = {"valueInputOption": "RAW", "data": updates}
        service.spreadsheets().values().batchUpdate(
            spreadsheetId=SPREADSHEET_ID,
            body=body
        ).execute()
    else:
        print("No updates were made. Ensure the data is correct.")

# Process a specific training form
def process_form(sheet_name, incentive_range, date_range, name_range, service, payroll_names, base_salaries):
    ranges = [
        f"{sheet_name}!{incentive_range}",
        f"{sheet_name}!{date_range}",
        f"{sheet_name}!{name_range}",
    ]

    response = fetch_training_data(service, ranges)
    if not response:
        return

    incentive_data = response['valueRanges'][0].get('values', [])
    date_data = response['valueRanges'][1].get('values', [])
    name_data = response['valueRanges'][2].get('values', [])

    aggregated_incentives = process_incentives(sheet_name, incentive_data, date_data, name_data)
    update_payroll_with_incentives(service, payroll_names, base_salaries, aggregated_incentives)

# Main function to update all payroll incentives
def update_all_payroll_incentives():
    service = build_service()

    # Training sheet details
    training_sheets = [
        {"name": "campus_training", "incentive": "AD2:AD", "date": "H2:H", "name_column": "B2:B"},
        {"name": "placement_training", "incentive": "AD2:AD", "date": "H2:H", "name_column": "B2:B"},
        {"name": "lateral_training", "incentive": "W2:W", "date": "F2:F", "name_column": "B2:B"},
        {"name": "corporate_training", "incentive": "W2:W", "date": "F2:F", "name_column": "B2:B"}
    ]

    # Fetch payroll names and base salaries
    ranges = ['I-Payroll!A2:A', 'I-Payroll!B2:Z', 'profile!J2:J']
    response = fetch_training_data(service, ranges)

    if not response:
        print("Failed to fetch data.")
        return

    payroll_names = response['valueRanges'][0].get('values', [])
    payroll_data = response['valueRanges'][1].get('values', [])
    base_salaries = response['valueRanges'][2].get('values', [])

    # Fill all empty cells with 0
    fill_empty_cells(service, "I-Payroll!C2:N")

    # Process each training form
    for sheet in training_sheets:
        process_form(sheet['name'], sheet['incentive'], sheet['date'], sheet['name_column'], service, payroll_names, base_salaries)

update_all_payroll_incentives()

#=================================================================================================
#====================================== Existing Views ===================================================================

def pageadmin(request):
    context = {
        "appSidebarHide": 1,
        "appHeaderHide": 1,
        "appContentClass": 'p-0'
    }
    return render(request, "pages/page-admin.html", context)
 
def analytics(request):
	return render(request, "pages/analytics.html")

def emailInbox(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": "p-3"
	}
	return render(request, "pages/email-inbox.html", context)

def emailDetail(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": "p-3"
	}
	return render(request, "pages/email-detail.html", context)

def emailCompose(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": "p-3"
	}
	return render(request, "pages/email-compose.html", context)

def widgets(request):
	return render(request, "pages/widgets.html")

def posCustomerOrder(request):
	context = {
		"appSidebarHide": 1, 
		"appHeaderHide": 1,  
		"appContentFullHeight": 1,
		"appContentClass": "p-1 ps-xl-4 pe-xl-4 pt-xl-3 pb-xl-3"
	}
	return render(request, "pages/pos-customer-order.html", context)

def posKitchenOrder(request):
	context = {
		"appSidebarHide": 1, 
		"appHeaderHide": 1,  
		"appContentFullHeight": 1,
		"appContentClass": "p-1 ps-xl-4 pe-xl-4 pt-xl-3 pb-xl-3"
	}
	return render(request, "pages/pos-kitchen-order.html", context)

def posCounterCheckout(request):
	context = {
		"appSidebarHide": 1, 
		"appHeaderHide": 1,  
		"appContentFullHeight": 1,
		"appContentClass": "p-1 ps-xl-4 pe-xl-4 pt-xl-3 pb-xl-3"
	}
	return render(request, "pages/pos-counter-checkout.html", context)

def posTableBooking(request):
	context = {
		"appSidebarHide": 1, 
		"appHeaderHide": 1,  
		"appContentFullHeight": 1,
		"appContentClass": "p-1 ps-xl-4 pe-xl-4 pt-xl-3 pb-xl-3"
	}
	return render(request, "pages/pos-table-booking.html", context)

def posMenuStock(request):
	context = {
		"appSidebarHide": 1, 
		"appHeaderHide": 1,  
		"appContentFullHeight": 1,
		"appContentClass": "p-1 ps-xl-4 pe-xl-4 pt-xl-3 pb-xl-3"
	}
	return render(request, "pages/pos-menu-stock.html", context)

def uiBootstrap(request):
	return render(request, "pages/ui-bootstrap.html")

def uiButtons(request):
	return render(request, "pages/ui-buttons.html")

def uiCard(request):
	return render(request, "pages/ui-card.html")

def uiIcons(request):
	return render(request, "pages/ui-icons.html")
     
def uiModalNotifications(request):
	return render(request, "pages/ui-modal-notifications.html")

def uiTypography(request):
	return render(request, "pages/ui-typography.html")

def uiTabsAccordions(request):
	return render(request, "pages/ui-tabs-accordions.html")

def formElements(request):
	return render(request, "pages/form-elements.html")

def formPlugins(request):
	return render(request, "pages/form-plugins.html")

def formWizards(request):
	return render(request, "pages/form-wizards.html")

def tableElements(request):
	return render(request, "pages/table-elements.html")

def tablePlugins(request):
	return render(request, "pages/table-plugins.html")

def chartJs(request):
	return render(request, "pages/chart-js.html")

def chartApex(request):
	return render(request, "pages/chart-apex.html")

def map(request):
	return render(request, "pages/map.html")

def layoutStarter(request):
	return render(request, "pages/layout-starter.html")

def layoutFixedFooter(request):
	context = {
		"appFooter": 1
	}
	return render(request, "pages/layout-fixed-footer.html", context)

def layoutFullHeight(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": "p-0"
	}
	return render(request, "pages/layout-full-height.html", context)

def layoutFullWidth(request):
	context = {
		"appContentFullWidth": 1,
		"appSidebarHide": 1
	}
	return render(request, "pages/layout-full-width.html", context)

def layoutBoxedLayout(request):
	context = {
		"appBoxedLayout": 1,
		"bodyClass": "pace-top"
	}
	return render(request, "pages/layout-boxed-layout.html", context)

def layoutCollapsedSidebar(request):
	context = {
		"appSidebarCollapsed": 1
	}
	return render(request, "pages/layout-collapsed-sidebar.html", context)

def layoutTopNav(request):
	context = {
		"appTopNav": 1,
		"appSidebarHide": 1
	}
	return render(request, "pages/layout-top-nav.html", context)

def layoutMixedNav(request):
	context = {
		"appTopNav": 1,
	}
	return render(request, "pages/layout-mixed-nav.html", context)

def layoutMixedNavBoxedLayout(request):
	context = {
		"appTopNav": 1,
		"appBoxedLayout": 1
	}
	return render(request, "pages/layout-mixed-nav-boxed-layout.html", context)

def pageScrumBoard(request):
	return render(request, "pages/page-scrum-board.html")

def pageProduct(request):
	return render(request, "pages/page-product.html")

def pageProductDetails(request):
	return render(request, "pages/page-product-details.html")

def pageOrder(request):
	return render(request, "pages/page-order.html")

def pageOrderDetails(request):
	return render(request, "pages/page-order-details.html")

def pageGallery(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": 'p-0',
		"appSidebarCollapsed": 1
	}
	return render(request, "pages/page-gallery.html", context)

def pageSearchResults(request):
	return render(request, "pages/page-search-results.html")

def pageComingSoon(request):
	context = {
		"appSidebarHide": 1,
		"appHeaderHide": 1,
		"appContentClass": 'p-0'
	}
	return render(request, "pages/page-coming-soon.html", context)

def pageError(request):
	context = {
		"appSidebarHide": 1,
		"appHeaderHide": 1,
		"appContentClass": 'p-0'
	}
	return render(request, "pages/page-error.html", context)

def pageMessenger(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": 'p-3'
	}
	return render(request, "pages/page-messenger.html", context)

def pageDataManagement(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": 'py-3'
	}
	return render(request, "pages/page-data-management.html", context)

def pageFileManager(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": 'd-flex flex-column'
	}
	return render(request, "pages/page-file-manager.html", context)

def pagePricing(request):
	return render(request, "pages/page-pricing.html")

def landing(request):
	context = {
		"appSidebarHide": 1,
		"appHeaderHide": 1,
		"appContentClass": 'p-0'
	}
	return render(request, "pages/landing.html", context)

def profile(request):
    # Fetch username and email from the session
    username = request.session.get('username', 'Guest')
    email = request.session.get('email', 'No Email Available')

    context = {
        'name': username,
        'email': email
    }
    return render(request, 'pages/profile.html', context)

def calendar(request):
	context = {
		"appContentFullHeight": 1,
		"appContentClass": "p-0"
	}
	return render(request, "pages/calendar.html", context)

def app_settings(request):
	return render(request, "pages/settings.html")

def helper(request):
	return render(request, "pages/helper.html")
	
def error404(request):
	context = {
		"appSidebarHide": 1,
		"appHeaderHide": 1,
		"appContentClass": 'p-0'
	}
	return render(request, "pages/page-error.html", context)

def handler404(request, exception = None):
	return redirect('/404/')

#======================================= Interview ================================================

SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
INTERVIEW_RANGE_NAME = 'Interview!A:Z'  # For interview data
INCHARGE_RANGE_NAME = 'Incharge_Round!A:Z'  # For incharge data
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH

def extract_email_and_phone(file):
    text = ""
    
    # If the file is a PDF
    if file.name.endswith('.pdf'):
        pdf_reader = PyPDF2.PdfReader(file)
        for page in pdf_reader.pages:
            text += page.extract_text()
    
    # If the file is a DOCX
    elif file.name.endswith('.docx'):
        doc = docx.Document(file)
        for para in doc.paragraphs:
            text += para.text
    
    # Refined regular expressions for extracting email and phone number
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    
    # Phone number pattern: country code +91 and 10 digits, or 10-digit number
    phone_pattern = r'(\+91[\s\-\.]?[1-9]{1}[0-9]{9}|\(?[0-9]{1,4}?\)?[\s\-\.]?[0-9]{10})'
    
    # Extract email using the updated regex
    email = re.search(email_pattern, text)
    # Extract phone using the updated regex
    phone = re.search(phone_pattern, text)

    # If a phone number is found, validate its length
    valid_phone = None
    if phone:
        # Clean the phone number from any unwanted characters (like spaces, hyphens, etc.)
        phone_number = re.sub(r'[\s\-\.]', '', phone.group(0))

        # Validate phone number length (should be 10 or 12 digits)
        if len(phone_number) == 13:  # if phone has +91, length should be 12
            valid_phone = phone_number
        elif len(phone_number) == 10:  # if phone has no country code, length should be 10
            valid_phone = phone_number
        elif len(phone_number) == 12:  # if phone has no country code, length should be 10
            valid_phone = phone_number    

    # Return the found email and valid phone number, or None if not found
    return email.group(0) if email else None, valid_phone if valid_phone else None

def interview_schedule(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        job_role = request.POST.get('job_role')
        atsScore = request.POST.get('atsScore')
        designation = request.POST.get('designation')
        department = request.POST.get('department')
        # status = request.POST.get('status')
        # print(atsScore)


        # Handle resume file upload
        resume = request.FILES.get('resume')
        resume_url = None

        if resume:
            try:
                # Authenticate with Google Drive API
                credentials = Credentials.from_service_account_file(
                    GOOGLE_CREDENTIALS_PATH,
                    scopes=['https://www.googleapis.com/auth/drive.file']
                )

                drive_service = build('drive', 'v3', credentials=credentials)
                file_data = io.BytesIO(resume.read())

                # Upload the file to Google Drive
                file_metadata = {
                    'name': resume.name,
                    'parents': ['19JXZVOUkKc5R06dfu_EMmvHCE2pfoRKH']  # Replace with your Google Drive folder ID
                }
                media = MediaIoBaseUpload(file_data, mimetype=resume.content_type, resumable=True)
                file = drive_service.files().create(
                    body=file_metadata,
                    media_body=media,
                    fields='id, webViewLink'
                ).execute()

                resume_url = file.get('webViewLink')  # Get the sharable link of the uploaded file
            except Exception as e:
                print(f"Error while uploading resume to Google Drive: {e}")
                return redirect('DjangoHUDApp:ats_tracker')
        # Extract email and phone number from the resume
        email, phone = extract_email_and_phone(resume)

        # Ensure atsScore is converted to a float after removing the '%' symbol
        try:
            atsScore_numeric = float(atsScore.strip('%'))
        except ValueError:
            atsScore_numeric = 0  # Default to 0 if conversion fails

        # Determine 'round_selection' based on 'atsScore'
        round_selection = "Round-1" if atsScore_numeric >= 50 else ""
        status = "Completed" if atsScore_numeric >= 50 else "Pending"



        # Get the 'incharge' value based on 'round_selection'
        incharge = None
        action="0"
        notification_delete="0"
        created_by = request.session.get('email', 'Anonymous')
        created_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        try:
            credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
            service = build('sheets', 'v4', credentials=credentials)
            sheet = service.spreadsheets()

            result = sheet.values().get(
                spreadsheetId=SPREADSHEET_ID,
                range=INCHARGE_RANGE_NAME
            ).execute()

            incharge_data = result.get('values', [])

            for row in incharge_data:
                if row and row[0] == round_selection:
                    incharge = row[1]
                    break

        except Exception as e:
            print(f"Error while fetching incharge: {e}")
            return redirect('DjangoHUDApp:ats_tracker')

        # Prepare data for Google Sheets
        data = [[
            name,
            resume_url,
            None,
            round_selection,
            designation,
            department,
            incharge,
            email,
            phone,
            action,
            notification_delete,
            created_by,
            created_date,
            None,  # Column 14
            None,  # Column 15
            None,  # Column 16
            None,  # Column 17
            status ,
            job_role,
            atsScore,

            
        ]]

        try:
            sheet.values().append(
                spreadsheetId=SPREADSHEET_ID,
                range=INTERVIEW_RANGE_NAME,
                valueInputOption='RAW',
                body={'values': data}
            ).execute()
            if email:
                subject = "Interview Scheduled"
                message = (
                    f"Dear {name},\n\n"
                    f"Your interview has been scheduled  for the {round_selection}.\n"
                    f"Please bring the necessary documents and be on time.\n\n"
                    f"Thank you,\n{incharge}"
                )
                send_mail(
                    subject,
                    message,
                    settings.EMAIL_HOST_USER,
                    [email],
                    fail_silently=False,
                )

            messages.success(request, 'Interview details submitted and email sent to the candidate!')
        except Exception as e:
            print(f"Error while appending to Google Sheets or sending email: {e}")
            messages.error(request, 'There was an issue submitting your details. Please try again.')

        return redirect('DjangoHUDApp:ats_tracker')

    return render(request, 'pages/interview-schedule.html')

#=============================================================================================
#===========================   Interview Process  =========================================
INTERVIEW_RANGE_NAME = 'Interview!A:R'  # For interview data
INCHARGE_RANGE_NAME = 'Incharge_Round!A:B'  # For incharge data
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH

def get_google_sheets_service():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return build('sheets', 'v4', credentials=creds)

def interview_list(request):
    service = get_google_sheets_service()
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=INTERVIEW_RANGE_NAME).execute()
    values = result.get('values', [])

    filtered_values = [row for row in values[1:] if len(row) > 9 and row[9] == "0"]
    return render(request, 'pages/interview-process.html', {'interviews': filtered_values})

def get_interview_data(request, row_index):
    service = get_google_sheets_service()
    sheet = service.spreadsheets()
    
    # Fetch all data from the interview sheet (Interview!A:R)
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=INTERVIEW_RANGE_NAME).execute()
    values = result.get('values', [])
    
    # Remove the header row (first row)
    values_without_header = values[1:]

    # Get the email ID passed from the frontend
    email_id = request.GET.get('email')  # Assuming email is passed as a query parameter

    # Search for the email in the data
    matched_row = None
    for row in values_without_header:
        if len(row) > 7 and row[7] == email_id:  # Email is in column 7 (index 7)
            matched_row = row
            break
    
    if matched_row:
        # Fetch round options (assuming this is from a different range)
        result1 = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=INCHARGE_RANGE_NAME).execute()
        round_options = [row[0] for row in result1.get('values', []) if row]

        # Prepare the response data
        response_data = {
            'success': True,
            'data': matched_row,
            'email': matched_row[7],  # Email at index 7
            'round_options': round_options
        }
        return JsonResponse(response_data)
    
    return JsonResponse({'success': False, 'message': 'Email not found in interview data'})

@csrf_exempt
def update_interview(request, id):
    if request.method == "POST":
        try:
            # Load the incoming JSON data
            new_data = json.loads(request.body.decode('utf-8'))
            
            # Extract required fields
            email_id = new_data.get('email_id', None)
            interview_date = new_data.get('interview_date', None)
            round_selection = new_data.get('round_selection', None)
            designation = new_data.get('designation', None)
            department = new_data.get('department', None)
            status = new_data.get('status', None)
            name = new_data.get('name', 'Candidate')  # Default to 'Candidate' if not provided

            if not email_id:
                return JsonResponse({'success': False, 'message': 'Email ID is required'})

            # Initialize Google Sheets service
            print("Getting Google Sheets service...")
            service = get_google_sheets_service()
            sheet = service.spreadsheets()

            # Fetch existing data from Google Sheets
            print(f"Fetching data for spreadsheet ID {SPREADSHEET_ID} and range {INTERVIEW_RANGE_NAME}...")
            result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=INTERVIEW_RANGE_NAME).execute()
            values = result.get('values', [])

            # Find the row with the matching email_id
            print(f"Searching for email_id: {email_id}...")
            row_index = -1
            for i, row in enumerate(values):
                if row and len(row) > 7 and row[7] == email_id:  # Email assumed to be in the 8th column (index 7)
                    row_index = i
                    break

            if row_index == -1:
                print("Email ID not found!")
                return JsonResponse({'success': False, 'message': 'Email ID not found'})

            print(f"Found row index: {row_index} for email_id: {email_id}")

            # Ensure row has enough columns
            while len(values[row_index]) < 19:  # Ensure at least 19 columns
                values[row_index].append("")
            print(f"Row {row_index} after ensuring sufficient columns: {values[row_index]}")


            # Fetch incharge based on round_selection
            incharge = None
            if round_selection:
                # Fetch incharge value from the "Incharge_Round" sheet
                print(f"Fetching incharge for round: {round_selection}...")
                incharge_result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range="Incharge_Round!A:B").execute()
                incharge_values = incharge_result.get('values', [])

                for row in incharge_values:
                    if row and len(row) > 1 and row[0].lower() == round_selection.lower():
                        incharge = row[1]  # Get incharge from the second column
                        break

            if incharge:
                print(f"Incharge found: {incharge}")
            else:
                print(f"No incharge found for round: {round_selection}")




            # Update fields
            if interview_date:
                values[row_index][2] = interview_date  # Update Interview Date (index 2)
            if round_selection:
                values[row_index][3] = round_selection  # Update Round Selection (index 3)
            if designation:
                values[row_index][4] = designation  # Update Designation (index 4)
            if department:
                values[row_index][5] = department  # Update Department (index 5)
            if status:
                values[row_index][17] = status  # Update Status (index 17)

            if incharge:
                values[row_index][6] = incharge   

            # Add updated_by and updated_date
            updated_by = request.session.get('email', 'Anonymous')  # Get the email of the user who updated
            updated_date = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Get current date and time
            noti="0"
            # Set updated_by and updated_date in the 14th and 15th columns
            values[row_index][13] = updated_by  # Column 14 (index 13)
            values[row_index][14] = updated_date     
            values[row_index][10]=noti

            print(f"Updated row {row_index}: {values[row_index]}")

            # Update the spreadsheet
            update_range = f"Interview!A{row_index + 1}:Z{row_index + 1}"
            print(f"Updating spreadsheet at range {update_range}...")
            sheet.values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=update_range,
                valueInputOption="RAW",
                body={"values": [values[row_index]]}
            ).execute()

            print("Interview updated successfully")

            # **Email Sending Logic**
            if round_selection and round_selection.lower() == "offer":
                subject = "Submission of Required Documents for Joining"
                message = f"""
Dear {name},

Congratulations on your selection! We are excited to have you join our organization.

📌 **Required Documents for Joining:**
- PAN Card
- Aadhaar Card
- 10th & 12th Marksheet
- Degree Certificate(s)
- Recent Passport-size Photograph
- Full Name (as per official documents)
- Full Residential Address

📩 Please email these documents to example@gmail.com or submit them in person at our office by [specific date].

If you have any questions, feel free to contact us.

Best regards,  
{incharge}  
HR Team  
                """
            else:
                subject = f"Interview Scheduled for {round_selection}"
                message = f"""
Dear {name},

Your interview has been scheduled on **{interview_date}** for the **{round_selection}** round.  
Please bring the necessary documents and arrive on time.

Best regards,  
{incharge}  
HR Team  
                """

            # Send the email
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,  # Sender
                [email_id],  # Recipient
                fail_silently=False,
            )

            print(f"Email sent successfully to {email_id}")

            return JsonResponse({'success': True, 'message': 'Interview updated and email sent successfully'})

        except Exception as e:
            print(f"Error occurred: {str(e)}")
            return JsonResponse({'success': False, 'error': str(e)})

    print("Invalid request method")
    return JsonResponse({'success': False, 'message': 'Invalid request method'})

# Function to update data in Google Sheets
def update_interview_in_spreadsheet(interview_data, row_number , existing_row):
    try:
        credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=credentials)
        sheet = service.spreadsheets()

        # Prepare the data to be updated in the sheet
        values = [
            [
                interview_data['name'],
                interview_data['resume'],  # Ensure this is the resume URL or path
                interview_data['interview_date'],
                interview_data['round_selection'],
                interview_data['designation'],
                interview_data['department'],
                interview_data['incharge'],  # Set the incharge
                existing_row[7] if len(existing_row) > 7 else '',  # Preserve col[7]
                existing_row[8] if len(existing_row) > 8 else '',  # Preserve col[8]
                existing_row[9] if len(existing_row) > 9 else '',  # Preserve col[9]
                interview_data['noti'],
                existing_row[11] if len(existing_row) > 11 else '',  # Preserve col[11]
                existing_row[12] if len(existing_row) > 12 else '',  # Preserve col[11]
                interview_data['session_email'],  # Add session email to col[12]
                interview_data['timestamp'],
            ]
        ]

        # Specify the range and the values to update
        range_name = f'Interview!A{row_number}:Z{row_number}'  # Update the specific row
        body = {
            'values': values
        }

        # Update the data in Google Sheets
        response = sheet.values().update(
            spreadsheetId=SPREADSHEET_ID,
            range=range_name,


            valueInputOption="RAW",
            body=body
        ).execute()

        return True
    except Exception as e:
        print(f"Error updating Google Sheets: {e}")
        return False

def get_round_selection(request):
    try:
        credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
        service = build('sheets', 'v4', credentials=credentials)
        sheet = service.spreadsheets()

        # Fetch the round names from the "Incharge_Round" sheet
        result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range="Incharge_Round!A:A").execute()
        rounds = result.get('values', [])

        round_options = [r[0] for r in rounds if r]  # Extract only the round names

        return JsonResponse({'round_options': round_options})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def get_sheets_service():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    return service.spreadsheets()

@csrf_exempt
def delete_interview(request):
    if request.method == "POST":
        data = json.loads(request.body)
        email_id = data.get("email_id")

        if not email_id:
            return JsonResponse({"success": False, "message": "Email ID is required."})

        # Get Sheets API service
        service = get_sheets_service()

        # Get data from the sheet
        try:
            # Update range to "Interview" sheet with columns A to R (adjust range if needed)
            result = service.values().get(spreadsheetId=SPREADSHEET_ID, range="Interview!A1:R1000").execute()
            rows = result.get('values', [])

            if not rows:
                return JsonResponse({"success": False, "message": "No data found."})

            # Find row index based on email_id
            header_row = rows[0]
            email_index = header_row.index('Email_id') if 'Email_id' in header_row else None

            if email_index is None:
                return JsonResponse({"success": False, "message": "Missing required 'Email_id' column in the spreadsheet."})

            # Find the matching row for email_id
            row_index = next((i for i, row in enumerate(rows[1:], 1) if row[email_index] == email_id), None)

            if row_index is None:
                return JsonResponse({"success": False, "message": "Record not found."})

            # Update deleted_status to 1
            if len(rows[row_index]) < 16:
                rows[row_index].extend([""] * (16 - len(rows[row_index])))  # Ensure the row has at least 17 columns

            rows[row_index][9] = '1'  # Column 16 (index 15) for deleted_status
            rows[row_index][15] = request.session.get('email', 'Anonymous')  # Column 17 (index 16) for deleted_by
            rows[row_index][16] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Column 18 (index 17) for deleted_date

            # Write back the updated data to the sheet
            service.values().update(
                spreadsheetId=SPREADSHEET_ID,
                range=f"Interview!A{row_index+1}:R{row_index+1}",
                valueInputOption="RAW",
                body={"values": [rows[row_index]]}
            ).execute()

            return JsonResponse({"success": True, "message": "Record deleted successfully."})

        except Exception as e:
            return JsonResponse({"success": False, "message": str(e)})

    return JsonResponse({"success": False, "message": "Invalid request method."})


#=============================================================================================
#=============================== Working Days and Holidays =================================================
# Google Sheets API setup
SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH  # Replace with your service account file path

# Google Sheets authentication and client setup
creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = gspread.authorize(creds)

# Open the spreadsheet
spreadsheet = client.open_by_key(SPREADSHEET_ID)

# Access the existing sheet 'cal'
worksheet = spreadsheet.worksheet('cal')

# Function to get Sundays and 2nd and 4th Saturdays
def get_saturdays_sundays(year, month):
    holidays = set()
    first_day_of_month = datetime(year, month, 1)
    last_day_of_month = date(year, month, calendar.monthrange(year, month)[1])

    # Add Sundays (weekday 6)
    current_day = first_day_of_month
    while current_day <= last_day_of_month:
        if current_day.weekday() == 6:  # Sunday
            holidays.add(current_day.date())
        current_day += timedelta(days=1)

    # Add 2nd and 4th Saturdays
    first_saturday = first_day_of_month + timedelta(days=(5 - first_day_of_month.weekday()) % 7)
    second_saturday = first_saturday + timedelta(weeks=1)
    fourth_saturday = first_saturday + timedelta(weeks=3)

    holidays.add(second_saturday.date())
    holidays.add(fourth_saturday.date())

    return holidays

# Function to fill in holidays for the entire year
def fill_2025_holidays():
    for month in range(1, 13):  # For each month from January (1) to December (12)
        holidays = get_saturdays_sundays(2025, month)

        # For 2025, columns E3/F3 for January, E4/F4 for February, etc.
        row = month + 2  # Starting at row 3 for January, row 4 for February, etc.
        
        # Count the holidays and working days
        holidays_count = len(holidays)
        working_days_count = (calendar.monthrange(2025, month)[1]) - holidays_count

        # Update the Google Sheet with the calculated holidays and working days
        worksheet.update(f'E{row}', [[working_days_count]])  # Working days
        worksheet.update(f'F{row}', [[holidays_count]])     # Holidays

        print(f"Google Sheets updated for {calendar.month_name[month]} 2025!")

# Function to calculate working days and holidays dynamically
def calculate_working_days_view(request):
    context = {}
    if request.method == 'POST':
        # Retrieve month and year from the form
        month = int(request.POST['month'])
        year = int(request.POST['year'])

        # Retrieve and debug the holiday input
        holiday_input = request.POST.get('holidays', '')  # Single concatenated string
        print("Holiday Input (Raw):", holiday_input)  # Debug print

        # Convert the string into individual dates
        dynamic_holidays = set()
        if holiday_input:  # Ensure the input is not empty
            try:
                holiday_list = [date_str.strip() for date_str in holiday_input.split(',')]  # Split and strip whitespace
                for holiday in holiday_list:
                    dynamic_holidays.add(datetime.strptime(holiday, '%Y-%m-%d').date())
            except ValueError as e:
                print("Invalid holiday format:", e)  # Debug invalid date format

        print("Dynamic Holidays (Processed):", dynamic_holidays)  # Debug print for successful parsing

        # Define the range for the given month
        first_day = date(year, month, 1)
        last_day = date(year, month, calendar.monthrange(year, month)[1])

        holidays = 0
        working_days = 0
        saturday_count = 0
        current_day = first_day

        # Iterate through all days in the month
        while current_day <= last_day:
            if current_day in dynamic_holidays:  # Check if the day is in dynamic holidays
                holidays += 1
            elif current_day.weekday() == 6:  # Sunday
                holidays += 1
            elif current_day.weekday() == 5:  # Saturday
                saturday_count += 1
                if saturday_count <= 2:  # First two Saturdays are holidays
                    holidays += 1
                else:
                    working_days += 1
            else:
                working_days += 1
            current_day += timedelta(days=1)

        # Update context with the results
        context = {
            "month": calendar.month_name[month],
            "year": year,
            "total_days": (last_day - first_day).days + 1,
            "working_days": working_days,
            "holidays": holidays,
            "result": True,  # Indicates results are ready
        }

        # Update Google Sheet with working days and holidays count
        update_google_sheet(year, month, working_days, holidays)

    return render(request, 'pages/working_days_form.html', context)

# Function to update the Google Sheet with working days and holidays count
def update_google_sheet(year, month, working_days_count, holidays_count):
    # For 2024, columns B3 (working days) and C3 (holidays)
    # For 2025, columns E3 (working days) and F3 (holidays), E4, F4 for February, etc.

    if year == 2024:
        # For 2024, the columns are fixed in B3 (working days) and C3 (holidays)
        col_start = 2  # Column B (working days)
        col_end = 3    # Column C (holidays)
        row = 3
    elif year == 2025:
        # For 2025, columns start from E3, F3 for January and then move to E4, F4 for February, etc.
        col_start = 5  # Column E (working days)
        col_end = 6    # Column F (holidays)
        row = month + 2  # The row starts at 3 for January and increments for each subsequent month

    # Update the worksheet with working days and holidays count
    worksheet.update(f'{get_column_letter(col_start)}{row}', [[working_days_count]])  # Working days
    worksheet.update(f'{get_column_letter(col_end)}{row}', [[holidays_count]])     # Holidays

    print(f"Google Sheets updated for {calendar.month_name[month]} {year}!")

# Function to convert column number to letter (e.g., 2 -> 'B', 5 -> 'E')
def get_column_letter(col_num):
    letters = ''
    while col_num > 0:
        col_num, remainder = divmod(col_num - 1, 26)
        letters = chr(65 + remainder) + letters
    return letters

#===============================================================================================================


#=================================== ATS ===========================================

# Define job role dictionary with extended job descriptions
JOB_ROLES = {
    'software_developer': [
        'python', 'java', 'c++', 'problem-solving', 'git', 'html', 'css', 'javascript', 'mysql', 
        'algorithms', 'data-structures', 'docker', 'rest-api', 'angular', 'react', 'node.js', 'sql'
    ],
    'data_analyst': [
        'sql', 'excel', 'python', 'tableau', 'statistics', 'data-visualization', 'r', 'powerbi', 
        'machine-learning', 'data-cleaning', 'data-mining', 'etl', 'big-data', 'spark', 'hadoop', 
        'd3.js', 'pandas', 'numpy'
    ],
    'web_developer': [
        'html', 'css', 'javascript', 'react', 'django', 'angular', 'node.js', 'sass', 'webpack', 
        'responsive-design', 'ajax', 'jquery', 'git', 'rest-api', 'graphql', 'mysql', 'mongodb', 
        'docker'
    ],
    'machine_learning_engineer': [
        'python', 'tensorflow', 'scikit-learn', 'numpy', 'deep-learning', 'pytorch', 'keras', 
        'data-cleaning', 'nlp', 'opencv', 'statistics', 'algorithms', 'cloud', 'big-data', 'r', 
        'apache-spark', 'matplotlib', 'pandas'
    ],
    'project_manager': [
        'leadership', 'communication', 'scrum', 'agile', 'planning', 'risk-management', 'stakeholder-management', 
        'team-collaboration', 'budgeting', 'budget-analysis', 'scheduling', 'time-management', 'conflict-resolution', 
        'client-relationship', 'resource-allocation', 'project-lifecycle', 'quality-assurance', 'documentation'
    ],
    'business_analyst': [
        'requirements-gathering', 'business-process', 'sql', 'excel', 'r', 'powerbi', 'data-analysis', 'data-visualization', 
        'user-stories', 'stakeholder-management', 'jira', 'agile', 'documentation', 'communication', 
        'problem-solving', 'decision-making', 'risk-assessment'
    ],
    'network_engineer': [
        'network-architecture', 'routing', 'switching', 'firewalls', 'vpn', 'tcp/ip', 'dns', 'dhcp', 'network-monitoring', 
        'wireshark', 'cisco', 'juniper', 'linux', 'ip-addressing', 'security', 'load-balancing', 'cloud-networking'
    ],
    'cybersecurity_expert': [
        'network-security', 'firewalls', 'penetration-testing', 'risk-assessment', 'vulnerability-management', 
        'incident-response', 'cloud-security', 'compliance', 'cryptography', 'ethical-hacking', 'security-tools', 
        'endpoint-security', 'malware-analysis', 'os-hardening', 'data-protection', 'security-audits', 'gdpr'
    ],
    'quality_assurance': [
        'manual-testing', 'automation-testing', 'selenium', 'cucumber', 'pytest', 'java', 'python', 'test-cases', 
        'bug-tracking', 'regression-testing', 'unit-testing', 'performance-testing', 'api-testing', 'sql', 'git', 
        'ci/cd', 'test-plans'
    ],
    'ux_designer': [
        'user-research', 'wireframing', 'prototyping', 'user-flows', 'user-testing', 'sketch', 'figma', 'adobe-xd', 
        'ux-writing', 'interaction-design', 'accessibility', 'responsive-design', 'visual-design', 
        'persona-development', 'usability-testing', 'information-architecture', 'color-theory'
    ],
    'data_scientist': [
        'python', 'r', 'sql', 'data-visualization', 'machine-learning', 'deep-learning', 'numpy', 'pandas', 'matplotlib',
        'hadoop', 'spark', 'tensorflow', 'cloud', 'big-data', 'statistical-analysis', 'natural-language-processing', 
        'feature-engineering', 'model-deployment'
    ],
    'devops_engineer': [
        'automation', 'cloud-computing', 'ci/cd', 'docker', 'kubernetes', 'terraform', 'aws', 'azure', 'gcp', 
        'ansible', 'monitoring', 'jenkins', 'git', 'linux', 'shell-scripting', 'networking', 'configuration-management', 
        'infrastructure-as-code'
    ],
    'it_support_specialist': [
        'hardware-troubleshooting', 'software-support', 'network-troubleshooting', 'helpdesk', 'customer-support', 
        'ticketing-system', 'windows', 'mac-os', 'linux', 'remote-desktop', 'it-security', 'data-recovery', 
        'networking', 'backups', 'cloud-services', 'communication', 'problem-solving'
    ],
    'full_stack_developer': [
        'html', 'css', 'javascript', 'react', 'node.js', 'express', 'mongodb', 'mysql', 'python', 'django', 'git',
        'rest-api', 'graphql', 'docker', 'kubernetes', 'aws', 'css-frameworks', 'agile', 'ci/cd'
    ]
}

def is_professional_filename(filename):
    """
    Check if the filename is professional.
    A professional filename should:
    - Contain both first and last names (e.g., 'john_doe_resume.pdf').
    - Avoid unprofessional patterns like only numbers or very short names.
    """
    unprofessional_patterns = [
        r'^\d+$',  # Only numbers
        r'^[a-zA-Z]{1,3}$'  # Very short names
    ]
    professional_pattern = r'^[a-zA-Z]+[_\s][a-zA-Z]+.*$'  # Contains first and last names
    
    # Check if the filename matches any unprofessional patterns
    for pattern in unprofessional_patterns:
        if re.match(pattern, filename):
            return False
    
    # Check if the filename matches the professional pattern
    return bool(re.match(professional_pattern, filename))

def check_margins_and_spaces(resume_text):
    """
    Check if the resume text has consistent margins and spaces.
    - Consistency is determined by analyzing line lengths and indentation.
    """
    lines = resume_text.splitlines()
    margins = []
    for line in lines:
        stripped_line = line.lstrip()  # Remove leading spaces
        margin = len(line) - len(stripped_line)  # Count leading spaces
        if stripped_line:  # Only consider non-empty lines
            margins.append(margin)
    
    # Check if all margins are consistent
    return len(set(margins)) <= 1  # Set size <= 1 means all margins are equal

def parse_html_resume(resume_file):
    """Parse and extract text from an HTML resume."""
    content = resume_file.read().decode('utf-8', errors='ignore')
    soup = BeautifulSoup(content, 'html.parser')
    resume_text = soup.get_text()  # Extract plain text
    return resume_text

def parse_pdf_resume(resume_file):
    """Parse and extract text from a PDF resume."""
    reader = PdfReader(resume_file)
    resume_text = " ".join(page.extract_text() for page in reader.pages if page.extract_text())
    return resume_text

def extract_bullet_point_score(resume_text):
    """
    Check for bullet points in the resume.
    Adds 10% score if bullet points are found, otherwise adds 0%.
    Returns:
        - bullet_point_score (int): 10% if bullet points are found, otherwise 0%.
    """
    # Debugging print statement to check the resume text
    print("Checking for bullet points in the resume...")

    # Print the first 500 characters of the resume text to check its content
    print(resume_text[:500])

    # Check if the resume contains bullet points using a regex pattern (e.g., '-', '*', '•')
    if re.search(r'[-\*•]', resume_text):
        print("Bullet points found in the resume!")  # Print if bullet points are detected
        return 10  # Add 10% score if bullet points are found
    else:
        print("No bullet points found in the resume.")  # Print if no bullet points are detected
        return 0  # No bullet points, return 0% score

def extract_project_related_score(resume_text, required_skills):
    """
    Check if the resume contains a project related to the required skills.
    Adds 10% score if a related project is found, otherwise adds 0%.
    Args:
        resume_text (str): The text of the resume.
        required_skills (list): List of skills required for the job role.
    Returns:
        int: 10 if a related project is found, 0 otherwise.
    """
    # Use regex to detect projects in the resume
    project_keywords = re.findall(r'project|projects|implemented|developed', resume_text, re.IGNORECASE)

    if project_keywords:
        # Check if any required skill is mentioned in the context of the project
        for skill in required_skills:
            if skill.lower() in resume_text.lower():
                print(f"Found project related to skill: {skill}")
                return 10  # Return 10% score if a related project is found

    print("No project related to required skills found.")
    return 0  # Return 0% if no related project is found

def extract_certification_details(resume_text):
    """
    Check if the resume contains a certification section.
    Returns:
        - certification_score (int): 10% if certifications are found, 0% if not.
    """
    certification_keywords = r'\b(certification|certified|certificate)\b'

    # Check for the presence of certification-related terms
    if re.search(certification_keywords, resume_text, re.IGNORECASE):
        return 10  # Add 10% if certification section is present
    
    return 0  # Add 0% if certification section is not found

def extract_design_score(resume_text):
    """
    Check the resume's design for color usage.
    Returns:
        - design_score (int): 10% if official colors or no colors are used, 0% if funky colors are found.
    """
    # List of official colors (you can modify this based on your preferences)
    official_colors = ['black', 'white', 'blue', 'gray', 'darkblue', 'navy', 'darkgray']

    # Search for color-related styles in the resume
    # This looks for inline styles or CSS classes with color properties
    color_pattern = r'color\s*:\s*([^;]+);'

    # Find all color mentions in the resume
    color_matches = re.findall(color_pattern, resume_text, re.IGNORECASE)

    # If colors are found, check if they are official
    if color_matches:
        for color in color_matches:
            color_name = color.strip().lower()
            # If the color is not in the official list, return 0%
            if color_name not in official_colors:
                return 0  # Funky color detected

    # If no colors or only official colors are found, return 10%
    return 10

def extract_education_details(resume_text):
    """
    Extract and check education details from the resume text.
    Returns:
        - education_score (int): 10% if complete, 8% if incomplete, 0% if missing.
    """
    # Define patterns for detecting education-related terms
    institute_pattern = r'\b(university|college|institute|school|academy)\b'
    degree_pattern = r'\b(bachelor|master|phd|degree|graduate|undergraduate)\b'
    year_pattern = r'\b(\d{4})\b'  # Match 4-digit years
    percentage_pattern = r'\b(\d{2,3}\.\d{1,2}|\d{2,3})%\b|\b(cgpa|gpa)\s*[:\-]?\s*(\d(\.\d{1,2})?)\b'  # Match percentages or GPA

    # Check for institute, degree, year, and percentage or GPA
    has_institute = re.search(institute_pattern, resume_text, re.IGNORECASE)
    has_degree = re.search(degree_pattern, resume_text, re.IGNORECASE)
    has_year = re.search(year_pattern, resume_text)
    has_percentage = re.search(percentage_pattern, resume_text, re.IGNORECASE)

    # Check for the presence of all required education components
    if has_institute and has_degree and has_year:
        if has_percentage:
            return 10  # Full 10% for complete education details
        else:
            return 8  # Incomplete education details (missing percentage or GPA)
    
    # If any education component is missing, return 0%
    return 0

def calculate_ats_score(resume_text, job_description, required_skills, is_professional_name):
    """
    Calculate the ATS score based on matching keywords and additional criteria:
    - All matching skills contribute 15% out of 100%.
    - 5% if the resume contains both an email and a phone number.
    - 10% if the resume mentions 'skills' and 'projects'.
    - Add 5% if the filename is professional.
    - Add 10% if margins and spaces are consistent.
    - Add education score based on education details.
    """
    # Extract words from the resume
    resume_words = re.findall(r'\b\w+\b', resume_text.lower())

    # Calculate skill-based score
    matching_skills = set(required_skills).intersection(resume_words)
    total_skills_score = 15  # Set total weightage for skills to 15%
    per_skill_score = total_skills_score / len(required_skills) if required_skills else 0
    skills_score = len(matching_skills) * per_skill_score  # Each skill contributes equally to the 15%

    # Scoring for email and phone number
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    phone_pattern = r'\b\d{10}\b|\(\d{3}\)\s?\d{3}-\d{4}'  # Matches 10-digit or (XXX) XXX-XXXX format
    has_email = bool(re.search(email_pattern, resume_text))
    has_phone = bool(re.search(phone_pattern, resume_text))
    contact_score = 5 if has_email and has_phone else 0

    # Scoring for "skills" and "projects"
    skill_project_score = 10 if 'skills' in resume_text.lower() and 'projects' in resume_text.lower() else 0

    # Bonus for professional filename
    filename_score = 5 if is_professional_name else 0

    # Bonus for consistent margins and spaces
    margin_space_score = 10 if check_margins_and_spaces(resume_text) else 0

    # Extract education score
    education_score = extract_education_details(resume_text)

    # Calculate total score
    ats_score = skills_score + contact_score + skill_project_score + filename_score + margin_space_score + education_score
    ats_score = min(max(ats_score, 0), 100)  # Ensure score is between 0 and 100%

    return round(ats_score, 2), matching_skills

# List of ATS-friendly fonts
ATS_FRIENDLY_FONTS = [
    'Calibri', 'Cambria', 'Georgia', 'Helvetica', 'Arial', 
    'Times New Roman', 'Garamond', 'Palatino'
]

def extract_font_score(resume_text):
    """
    Check if the resume uses ATS-friendly fonts.
    Adds 10% score if an ATS-friendly font is found, otherwise adds 0%.
    Returns:
        - font_score (int): 10% if ATS-friendly font is found, otherwise 0%.
    """
    # Check for ATS-friendly fonts in the resume's font-family styles (for HTML resumes)
    if any(font in resume_text for font in ATS_FRIENDLY_FONTS):
        return 10  # Add 10% if an ATS-friendly font is found
    return 0  # No ATS-friendly font found

def ats_tracker(request):
    """
    Handle the ATS tracker functionality.
    """
    score = None
    matching_skills = None
    job_roles = JOB_ROLES.keys()
    is_professional_name = True
    total_score = 0  # Initialize total_score in case the POST condition is not met

    if request.method == 'POST':
        # Get the uploaded resume file and job role
        resume_file = request.FILES.get('resume_file')
        job_role = request.POST.get('job_role')  # Job role from the dropdown
        required_skills = JOB_ROLES.get(job_role, [])

        if resume_file and job_role and required_skills:
            # Check if the filename is professional
            is_professional_name = is_professional_filename(resume_file.name)

            # Parse resume text based on file type
            if resume_file.name.endswith('.html'):
                resume_text = parse_html_resume(resume_file)
            elif resume_file.name.endswith('.pdf'):
                resume_text = parse_pdf_resume(resume_file)
            else:
                # Handle unsupported file formats gracefully
                resume_text = resume_file.read().decode('utf-8', errors='ignore')

            # Extract additional scores (certification, education, design, bullet points)
            certification_score = extract_certification_details(resume_text)
            print(f"Certification Score: {certification_score}")

            education_score = extract_education_details(resume_text)
            print(f"Education Score: {education_score}")

            design_score = extract_design_score(resume_text)
            print(f"Design Score: {design_score}")

            bullet_point_score = extract_bullet_point_score(resume_text)
            print(f"Bullet Point Score: {bullet_point_score}")

            # Check if the resume contains a project related to required skills
            project_related_score = extract_project_related_score(resume_text, required_skills)
            print(f"Project Related Score: {project_related_score}")

            # Calculate ATS score and matching skills
            score, matching_skills = calculate_ats_score(
                resume_text, job_role, required_skills, is_professional_name
            )
            print(f"ATS Score (Matching Skills): {score}")

            # Add the certification, education, design, bullet point, and project-related score to the overall ATS score
            total_score = score + certification_score + education_score + design_score + bullet_point_score + project_related_score
            print(f"Total Score: {total_score}")

    return render(request, 'pages/ats_tracker.html', {
        'score': total_score,  # Display the total score
        'matching_skills': matching_skills,
        'job_roles': job_roles,  # Pass job roles for dropdown
        'is_professional_name': is_professional_name,
    })

#===================================== Dashboard ====================================
#=============================== User Dashboard =====================================
# Path to your Google credentials JSON file
GOOGLE_CREDENTIALS_PATH =  r"E:\template_djangoo\template_djangoo\DjangoHUDApp\credentials\google_credentials.json"


def get_username_call_count(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        counts = {}
        
        # Iterate over each worksheet and fetch the count for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_number = 2  # Column B
            column_data = worksheet.col_values(column_number)
            
            # Count occurrences of the username
            count = column_data.count(username)
            counts[worksheet_name] = count
        
        return counts

    except Exception as e:
        raise

def get_response_count(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        counts = {}
        
        # Iterate over each worksheet and fetch the count for the username with 'no_response' in column 12
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            column_data_12 = worksheet.col_values(12)  # Column L (status)
            
            # Count occurrences of the username where status is 'no_response'
            count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_12[i] == 'no_response')
            
            counts[worksheet_name] = count
        
        return counts

    except Exception as e:
        raise

def get_closure_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store closure counts
        closure_counts = {}

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            
            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count occurrences of the username in column 2
            closure_count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_check[i] == 'closure')
            closure_counts[worksheet_name] = closure_count
        
        return closure_counts

    except Exception as e:
        raise

def get_callback_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store callback counts and appointment fixed counts
        callback_counts = {}
        appointment_fixed_counts = {}

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)

            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check_callback = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check_callback = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count 'callback' occurrences
            callback_count = sum(
                1 for i in range(len(column_data_2))
                if column_data_2[i] == username and column_data_check_callback[i].lower() == 'callback'
            )
            callback_counts[worksheet_name] = callback_count

            # Count 'appointment_fixed' or 'appointment fixed' occurrences
            appointment_fixed_count = sum(
                1 for i in range(len(column_data_2))
                if column_data_2[i] == username and column_data_check_callback[i].lower() in ['fixed_appointment', 'fixed appointment']
            )
            appointment_fixed_counts[worksheet_name] = appointment_fixed_count


        # Combine both counts in a single dictionary
        return {
            "callback_counts": callback_counts,
            "appointment_fixed_counts": appointment_fixed_counts
        }

    except Exception as e:
        raise

def get_followup_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store closure counts
        followup_counts = {}

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            
            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count occurrences of the username in column 2
            followup_count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_check[i] == 'follow_up')
            followup_counts[worksheet_name] = followup_count
        
        return followup_counts

    except Exception as e:
        raise

def get_combined_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store counts
        counts = {
            "call_counts": {},
            "response_counts": {}
        }

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            
            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count occurrences of the username in column 2
            call_count = column_data_2.count(username)
            counts["call_counts"][worksheet_name] = call_count
            
            # Count occurrences of the username with 'no_response' status in the selected column
            response_count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_check[i] == 'no_response')
            counts["response_counts"][worksheet_name] = response_count
        
        return counts

    except Exception as e:
        raise

RANGE_WORK_TIME = 'work_time!A:O'
def fetch_month_data(request):
    month = request.GET.get('month', '').lower()
    session_email = request.session.get('email')

    if not session_email or not month:
        return JsonResponse({'success': False, 'message': 'Invalid request'})

    working_hour, working_days_person = fetch_work_time(session_email, month)
    working_days_person = float(working_days_person) if working_days_person else 0.0

    balance_leave, working_days_in_month = fetch_balance_leave(month)
    working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

    leave_taken = 0.0
    if working_days_person < working_days_in_month:
        leave_taken = working_days_in_month - working_days_person

    balance_leave_remaining = 0.0
    if leave_taken < balance_leave:
        balance_leave_remaining = balance_leave - leave_taken

    data = {
        'working_hour': working_hour if working_hour else "No data",
        'working_days': working_days_person if working_days_person else 0,
        'leave_taken': leave_taken if leave_taken is not None else 0.0,
        'balance_leave': balance_leave_remaining if balance_leave_remaining is not None else "No data",
    }

    return JsonResponse({'success': True, **data})

def fetch_work_time(email, month):
    """Fetch working time and days for the given email and month."""
    if not email:
        return None, None  # Return early if email is None

    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    
    # Get all data from the sheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_TIME).execute()
    rows = result.get('values', [])
    
    if not rows or len(rows) < 2:
        return None, None  # No data available
    
    # Get the header row and find the month column index
    header = rows[0]
    try:
        month_index = header.index(month.capitalize())
    except ValueError:
        return None, None  # Month not found in header
    
    # Iterate through rows to find the matching email
    for row in rows[1:]:  # Skip the header row
        if len(row) > 0 and row[0] and row[0].strip().lower() == email.strip().lower():
            # Ensure the month column index exists in the row
            if len(row) > month_index:
                work_time = row[month_index]
                if work_time:
                    # Parse the data (e.g., "33:48:31 Hr (3.5 days)")
                    hours, days = work_time.split(" Hr ")
                    return hours.strip(), days.strip("() ").replace("days", "").strip()
            return None, None  # No data for the month
    
    return None, None  # Email not found

def fetch_balance_leave(month):
    """Fetch total days and working days for the given month to calculate balance leave."""
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    
    # Get all data from the Working_days sheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range='Working_days!A:Z').execute()
    rows = result.get('values', [])
    
    if not rows or len(rows) < 2:
        return None, None # No data available
    
    # Get the header row and find the month row index
    month_row_index = None
    for i, row in enumerate(rows[1:], start=1):  # Skip the header row
        if row[0].strip().lower() == month.strip().lower():
            month_row_index = i
            break
    
    if month_row_index is None:
        return None ,None  # Month not found
    
    # Fetch total_days and working_days for the given month
    try:
        total_days = float(rows[month_row_index][1])  # 2nd column
        working_days_in_month = float(rows[month_row_index][2])  # 3rd column
        balance_leave = total_days - working_days_in_month
        return balance_leave ,working_days_in_month
    except (IndexError, ValueError):
        return None ,None # Handle missing or invalid data

def index(request):
    try:
        # Get the session email and username, default to None if not set
        session_email = request.session.get('email')
        current_username = request.session.get('username', '')


        # Handle missing email or username gracefully
        if not session_email or not current_username:
            return render(request, "pages/index.html", {
                'working_hour': "0",
                'working_days': "0",
                'leave_taken': "0",
                'balance_leave': "0",
                "total_calls": {},
                "total_calls_sum": 0,
                "response_counts": {},
                "response_counts_sum": 0,
                "closure_counts": {},
                "closure_counts_sum": 0,
                "callback_counts": {},
                "callback_counts_sum": 0,
                "followup_counts": {},
                "followup_counts_sum": 0,
                "appointment_fixed_counts": {},
                "appointment_fixed_sum": 0,
            })

        # Get the current month name
        current_month = datetime.datetime.now().strftime('%b').lower()  # e.g., "jan", "feb", "mar"

        # Fetch working time and days
        working_hour, working_days_person = fetch_work_time(session_email, current_month)
        working_days_person = float(working_days_person) if working_days_person else 0.0

        # Fetch balance leave and working days in the month
        balance_leave, working_days_in_month = fetch_balance_leave(current_month)
        working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

        # Calculate leave taken
        leave_taken = 0.0
        if working_days_person < working_days_in_month:
            leave_taken = working_days_in_month - working_days_person

        # Calculate balance leave remaining
        balance_leave_remaining = 0.0
        if leave_taken < balance_leave:
            balance_leave_remaining = balance_leave - leave_taken

        # Fetch combined counts, closure counts, callback counts, followup counts, and appointment_fixed counts
        combined_counts = get_combined_counts(current_username)
        closure_counts = get_closure_counts(current_username)
        callback_data = get_callback_counts(current_username)
        callback_counts = callback_data["callback_counts"]
        appointment_fixed_counts = callback_data["appointment_fixed_counts"]
        followup_counts = get_followup_counts(current_username)


        # Calculate sum of all counts
        total_calls_sum = sum(combined_counts["call_counts"].values())
        response_counts_sum = sum(combined_counts["response_counts"].values())
        closure_counts_sum = sum(closure_counts.values())
        callback_counts_sum = sum(callback_counts.values())
        appointment_fixed_sum = sum(appointment_fixed_counts.values())
        followup_counts_sum = sum(followup_counts.values())

        # Prepare the context to render
        context = {
            'working_hour': working_hour if working_hour else "No data",
            'working_days': working_days_person if working_days_person else 0,
            'leave_taken': leave_taken if leave_taken is not None else 0.0,
            'balance_leave': balance_leave_remaining if balance_leave_remaining is not None else "No data",
            "total_calls": combined_counts["call_counts"],
            "total_calls_sum": total_calls_sum,
            "response_counts": combined_counts["response_counts"],
            "response_counts_sum": response_counts_sum,
            "closure_counts": closure_counts,
            "closure_counts_sum": closure_counts_sum,
            "callback_counts": callback_counts,
            "callback_counts_sum": callback_counts_sum,
            "followup_counts": followup_counts,
            "followup_counts_sum": followup_counts_sum,
            "appointment_fixed_counts": appointment_fixed_counts,
            "appointment_fixed_sum": appointment_fixed_sum
        }

        return render(request, "pages/index.html", context)

    except Exception as e:
        return render(request, "pages/index.html", {
            'working_hour': "Error fetching data",
            'working_days': "Error fetching data",
            'leave_taken': "Error fetching data",
            'balance_leave': "Error fetching data",
            "total_calls": {},
            "total_calls_sum": 0,
            "response_counts": {},
            "response_counts_sum": 0,
            "closure_counts": {},
            "closure_counts_sum": 0,
            "callback_counts": {},
            "callback_counts_sum": 0,
            "followup_counts": {},
            "followup_counts_sum": 0,
            "appointment_fixed_counts": {},
            "appointment_fixed_sum": 0,
        })

#====================================================================================

#=============================== Co-ordinator Dashboard ============================
# Path to your Google credentials JSON file
GOOGLE_CREDENTIALS_PATH =  r"E:\template_djangoo\template_djangoo\DjangoHUDApp\credentials\google_credentials.json"


def get_username_call_count(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        counts = {}
        
        # Iterate over each worksheet and fetch the count for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_number = 2  # Column B
            column_data = worksheet.col_values(column_number)
            
            # Count occurrences of the username
            count = column_data.count(username)
            counts[worksheet_name] = count
        
        return counts

    except Exception as e:
        raise

def get_response_count(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        counts = {}
        
        # Iterate over each worksheet and fetch the count for the username with 'no_response' in column 12
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            column_data_12 = worksheet.col_values(12)  # Column L (status)
            
            # Count occurrences of the username where status is 'no_response'
            count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_12[i] == 'no_response')
            
            counts[worksheet_name] = count
        
        return counts

    except Exception as e:
        raise

def get_closure_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store closure counts
        closure_counts = {}

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            
            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count occurrences of the username in column 2
            closure_count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_check[i] == 'closure')
            closure_counts[worksheet_name] = closure_count
        
        return closure_counts

    except Exception as e:
        raise

def get_callback_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store callback counts and appointment fixed counts
        callback_counts = {}
        appointment_fixed_counts = {}

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)

            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check_callback = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check_callback = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count 'callback' occurrences
            callback_count = sum(
                1 for i in range(len(column_data_2))
                if column_data_2[i] == username and column_data_check_callback[i].lower() == 'callback'
            )
            callback_counts[worksheet_name] = callback_count

            # Count 'appointment_fixed' or 'appointment fixed' occurrences
            appointment_fixed_count = sum(
                1 for i in range(len(column_data_2))
                if column_data_2[i] == username and column_data_check_callback[i].lower() in ['fixed_appointment', 'fixed appointment']
            )
            appointment_fixed_counts[worksheet_name] = appointment_fixed_count


        # Combine both counts in a single dictionary
        return {
            "callback_counts": callback_counts,
            "appointment_fixed_counts": appointment_fixed_counts
        }

    except Exception as e:
        raise

def get_followup_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store closure counts
        followup_counts = {}

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            
            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count occurrences of the username in column 2
            followup_count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_check[i] == 'follow_up')
            followup_counts[worksheet_name] = followup_count
        
        return followup_counts

    except Exception as e:
        raise

def get_combined_counts(username):
    try:
        gc = gspread.service_account(filename=GOOGLE_CREDENTIALS_PATH)

        # Open the spreadsheet
        spreadsheet_name = "CALL _TRACKER -  format"
        spreadsheet = gc.open(spreadsheet_name)

        # List of worksheet names to check
        worksheet_names = ["campus_training", "placement_training", "lateral_training", "corporate_training"]
        
        # Dictionary to store counts
        counts = {
            "call_counts": {},
            "response_counts": {}
        }

        # Iterate over each worksheet and fetch the counts for the username
        for worksheet_name in worksheet_names:
            worksheet = spreadsheet.worksheet(worksheet_name)
            
            # Fetch the column data
            column_data_2 = worksheet.col_values(2)  # Column B (username)
            
            # Choose column 12 or 10 based on the worksheet
            if worksheet_name in ["campus_training", "placement_training"]:
                column_data_check = worksheet.col_values(12)  # Column L for first two forms
            else:
                column_data_check = worksheet.col_values(10)  # Column J for third and fourth forms
            
            # Count occurrences of the username in column 2
            call_count = column_data_2.count(username)
            counts["call_counts"][worksheet_name] = call_count
            
            # Count occurrences of the username with 'no_response' status in the selected column
            response_count = sum(1 for i in range(len(column_data_2)) if column_data_2[i] == username and column_data_check[i] == 'no_response')
            counts["response_counts"][worksheet_name] = response_count
        
        return counts

    except Exception as e:
        raise

RANGE_WORK_TIME = 'work_time!A:O'
def fetch_month_data(request):
    month = request.GET.get('month', '').lower()
    session_email = request.session.get('email')

    if not session_email or not month:
        return JsonResponse({'success': False, 'message': 'Invalid request'})

    working_hour, working_days_person = fetch_work_time(session_email, month)
    working_days_person = float(working_days_person) if working_days_person else 0.0

    balance_leave, working_days_in_month = fetch_balance_leave(month)
    working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

    leave_taken = 0.0
    if working_days_person < working_days_in_month:
        leave_taken = working_days_in_month - working_days_person

    balance_leave_remaining = 0.0
    if leave_taken < balance_leave:
        balance_leave_remaining = balance_leave - leave_taken

    data = {
        'working_hour': working_hour if working_hour else "No data",
        'working_days': working_days_person if working_days_person else 0,
        'leave_taken': leave_taken if leave_taken is not None else 0.0,
        'balance_leave': balance_leave_remaining if balance_leave_remaining is not None else "No data",
    }

    return JsonResponse({'success': True, **data})

def fetch_work_time(email, month):
    """Fetch working time and days for the given email and month."""
    if not email:
        return None, None  # Return early if email is None

    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    
    # Get all data from the sheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_TIME).execute()
    rows = result.get('values', [])
    
    if not rows or len(rows) < 2:
        return None, None  # No data available
    
    # Get the header row and find the month column index
    header = rows[0]
    try:
        month_index = header.index(month.capitalize())
    except ValueError:
        return None, None  # Month not found in header
    
    # Iterate through rows to find the matching email
    for row in rows[1:]:  # Skip the header row
        if len(row) > 0 and row[0] and row[0].strip().lower() == email.strip().lower():
            # Ensure the month column index exists in the row
            if len(row) > month_index:
                work_time = row[month_index]
                if work_time:
                    # Parse the data (e.g., "33:48:31 Hr (3.5 days)")
                    hours, days = work_time.split(" Hr ")
                    return hours.strip(), days.strip("() ").replace("days", "").strip()
            return None, None  # No data for the month
    
    return None, None  # Email not found

def fetch_balance_leave(month):
    """Fetch total days and working days for the given month to calculate balance leave."""
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    
    # Get all data from the Working_days sheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range='Working_days!A:Z').execute()
    rows = result.get('values', [])
    
    if not rows or len(rows) < 2:
        return None, None # No data available
    
    # Get the header row and find the month row index
    month_row_index = None
    for i, row in enumerate(rows[1:], start=1):  # Skip the header row
        if row[0].strip().lower() == month.strip().lower():
            month_row_index = i
            break
    
    if month_row_index is None:
        return None ,None  # Month not found
    
    # Fetch total_days and working_days for the given month
    try:
        total_days = float(rows[month_row_index][1])  # 2nd column
        working_days_in_month = float(rows[month_row_index][2])  # 3rd column
        balance_leave = total_days - working_days_in_month
        return balance_leave ,working_days_in_month
    except (IndexError, ValueError):
        return None ,None # Handle missing or invalid data

def index_coordinator(request):
    try:
        # Get the session email and username, default to None if not set
        session_email = request.session.get('email')
        current_username = request.session.get('username', '')


        # Handle missing email or username gracefully
        if not session_email or not current_username:
            return render(request, "pages/index_coordinator.html", {
                'working_hour': "0",
                'working_days': "0",
                'leave_taken': "0",
                'balance_leave': "0",
                "total_calls": {},
                "total_calls_sum": 0,
                "response_counts": {},
                "response_counts_sum": 0,
                "closure_counts": {},
                "closure_counts_sum": 0,
                "callback_counts": {},
                "callback_counts_sum": 0,
                "followup_counts": {},
                "followup_counts_sum": 0,
                "appointment_fixed_counts": {},
                "appointment_fixed_sum": 0,
            })

        # Get the current month name
        current_month = datetime.datetime.now().strftime('%b').lower()  # e.g., "jan", "feb", "mar"

        # Fetch working time and days
        working_hour, working_days_person = fetch_work_time(session_email, current_month)
        working_days_person = float(working_days_person) if working_days_person else 0.0

        # Fetch balance leave and working days in the month
        balance_leave, working_days_in_month = fetch_balance_leave(current_month)
        working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

        # Calculate leave taken
        leave_taken = 0.0
        if working_days_person < working_days_in_month:
            leave_taken = working_days_in_month - working_days_person

        # Calculate balance leave remaining
        balance_leave_remaining = 0.0
        if leave_taken < balance_leave:
            balance_leave_remaining = balance_leave - leave_taken

        # Fetch combined counts, closure counts, callback counts, followup counts, and appointment_fixed counts
        combined_counts = get_combined_counts(current_username)
        closure_counts = get_closure_counts(current_username)
        callback_data = get_callback_counts(current_username)
        callback_counts = callback_data["callback_counts"]
        appointment_fixed_counts = callback_data["appointment_fixed_counts"]
        followup_counts = get_followup_counts(current_username)


        # Calculate sum of all counts
        total_calls_sum = sum(combined_counts["call_counts"].values())
        response_counts_sum = sum(combined_counts["response_counts"].values())
        closure_counts_sum = sum(closure_counts.values())
        callback_counts_sum = sum(callback_counts.values())
        appointment_fixed_sum = sum(appointment_fixed_counts.values())
        followup_counts_sum = sum(followup_counts.values())


        # Prepare the context to render
        context = {
            'working_hour': working_hour if working_hour else "No data",
            'working_days': working_days_person if working_days_person else 0,
            'leave_taken': leave_taken if leave_taken is not None else 0.0,
            'balance_leave': balance_leave_remaining if balance_leave_remaining is not None else "No data",
            "total_calls": combined_counts["call_counts"],
            "total_calls_sum": total_calls_sum,
            "response_counts": combined_counts["response_counts"],
            "response_counts_sum": response_counts_sum,
            "closure_counts": closure_counts,
            "closure_counts_sum": closure_counts_sum,
            "callback_counts": callback_counts,
            "callback_counts_sum": callback_counts_sum,
            "followup_counts": followup_counts,
            "followup_counts_sum": followup_counts_sum,
            "appointment_fixed_counts": appointment_fixed_counts,
            "appointment_fixed_sum": appointment_fixed_sum
        }

        return render(request, "pages/index_coordinator.html", context)

    except Exception as e:
        return render(request, "pages/index_coordinator.html", {
            'working_hour': "Error fetching data",
            'working_days': "Error fetching data",
            'leave_taken': "Error fetching data",
            'balance_leave': "Error fetching data",
            "total_calls": {},
            "total_calls_sum": 0,
            "response_counts": {},
            "response_counts_sum": 0,
            "closure_counts": {},
            "closure_counts_sum": 0,
            "callback_counts": {},
            "callback_counts_sum": 0,
            "followup_counts": {},
            "followup_counts_sum": 0,
            "appointment_fixed_counts": {},
            "appointment_fixed_sum": 0,
        })

#===================================================================================    

#========dashboard common working time for manager and superadmin =======================================================================

# Google Sheets configuration
RANGE_WORK_TIME = 'work_time!A:O'

def fetch_month_data_manager(request):
    selected_month = request.GET.get("month")
    selected_email = request.GET.get("email")

    if not selected_month or not selected_email:
        return JsonResponse({"success": False, "error": "Missing parameters"})

    working_hour, working_days_person = fetch_work_time_manager(selected_email, selected_month)
    working_days_person = float(working_days_person) if working_days_person else 0.0

    balance_leave, working_days_in_month = fetch_balance_leave_manager(selected_month)
    working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

    leave_taken = max(0, working_days_in_month - working_days_person)
    balance_leave_remaining = max(0, balance_leave - leave_taken)

    return JsonResponse({
        "success": True,
        "working_days": working_days_person,
        "working_days_in_month":working_days_in_month,
        "working_hour": working_hour,
        "leave_taken": leave_taken,
        "balance_leave": balance_leave_remaining
    })

def fetch_work_time_manager(email, month):
    """Fetch working time and days for the given email and month."""
    if not email:
        return None, None  # Return early if email is None

    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    
    # Get all data from the sheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_TIME).execute()
    rows = result.get('values', [])
    
    if not rows or len(rows) < 2:
        return None, None  # No data available
    
    # Get the header row and find the month column index
    header = rows[0]
    try:
        month_index = header.index(month.capitalize())
    except ValueError:
        return None, None  # Month not found in header
    
    # Iterate through rows to find the matching email
    for row in rows[1:]:  # Skip the header row
        if len(row) > 0 and row[0] and row[0].strip().lower() == email.strip().lower():
            # Ensure the month column index exists in the row
            if len(row) > month_index:
                work_time = row[month_index]
                if work_time:
                    # Parse the data (e.g., "33:48:31 Hr (3.5 days)")
                    hours, days = work_time.split(" Hr ")
                    return hours.strip(), days.strip("() ").replace("days", "").strip()
            return None, None  # No data for the month
    
    return None, None  # Email not found

def fetch_balance_leave_manager(month):
    """Fetch total days and working days for the given month to calculate balance leave."""
    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()
    
    # Get all data from the Working_days sheet
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range='Working_days!A:Z').execute()
    rows = result.get('values', [])
    
    if not rows or len(rows) < 2:
        return None, None # No data available
    
    # Get the header row and find the month row index
    month_row_index = None
    for i, row in enumerate(rows[1:], start=1):  # Skip the header row
        if row[0].strip().lower() == month.strip().lower():
            month_row_index = i
            break
    
    if month_row_index is None:
        return None ,None  # Month not found
    
    # Fetch total_days and working_days for the given month
    try:
        total_days = float(rows[month_row_index][1])  # 2nd column
        working_days_in_month = float(rows[month_row_index][2])  # 3rd column
        balance_leave = total_days - working_days_in_month
        return balance_leave ,working_days_in_month
    except (IndexError, ValueError):
        return None ,None # Handle missing or invalid data

def fetch_line_chart_data(request):
    email = request.GET.get('email')

    if not email:
        return JsonResponse({'success': False, 'error': 'Email is required'})

    credentials = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()

    # Fetch all work time data in a single request
    work_time_result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_WORK_TIME).execute()
    work_time_rows = work_time_result.get('values', [])

    # Fetch all balance leave data in a single request
    balance_leave_result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range='Working_days!A:Z').execute()
    balance_leave_rows = balance_leave_result.get('values', [])

    if not work_time_rows or not balance_leave_rows:
        return JsonResponse({'success': False, 'error': 'Data not available'})

    # Get headers for work_time sheet
    work_time_header = work_time_rows[0]
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # Find email row in work_time data
    worked_days_list = []
    leave_taken_list = []
    balance_leave_list = []

    # Locate the row that corresponds to the email
    email_row = next((row for row in work_time_rows[1:] if row[0].strip().lower() == email.strip().lower()), None)

    # Extract worked days for each month
    if email_row:
        for month in months:
            try:
                month_index = work_time_header.index(month)
                work_time = email_row[month_index]
                hours, days = work_time.split(" Hr ")
                worked_days_list.append(float(days.strip("() ").replace("days", "").strip()))
            except (ValueError, IndexError):
                worked_days_list.append(0.0)
    else:
        worked_days_list = [0.0] * 12  # Default if email not found

    # Extract balance leave and working days for each month
    for month in months:
        balance_leave = 0.0
        working_days_in_month = 0.0
        for row in balance_leave_rows[1:]:  # Skip header row
            if row[0].strip().lower() == month.strip().lower():
                try:
                    working_days_in_month = float(row[2])  # 3rd column
                    total_days = float(row[1])  # 2nd column
                    balance_leave = total_days - working_days_in_month
                except (ValueError, IndexError):
                    pass
                break

        leave_taken = max(0, working_days_in_month - worked_days_list[months.index(month)])
        balance_leave_remaining = max(0, balance_leave - leave_taken)

        leave_taken_list.append(leave_taken)
        balance_leave_list.append(balance_leave_remaining)

    return JsonResponse({
        'success': True,
        'months': months,
        'worked_days': worked_days_list,
        'leave_taken': leave_taken_list,
        'balance_leave': balance_leave_list
    })

#========== common end manager superadmin=================================================================================================

#=============================== Superadmin Dashboard ==============================

# Define your Google Sheets service account file and API scopes
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH  # Replace with your file path
SCOPES = ['https://www.googleapis.com/auth/spreadsheets.readonly']
# Google Sheets Configuration
SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
PROFILE_RANGE = 'profile!A2:A'  # The range to fetch profile names

# Google Sheets API client setup
def get_google_sheets_service():
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return build('sheets', 'v4', credentials=creds)

def get_profile_names():
    """Fetch profile names from Google Sheets."""
    service = get_google_sheets_service()
    sheet = service.spreadsheets()
    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=PROFILE_RANGE).execute()
    values = result.get('values', [])

    # Flatten the list to avoid nested lists
    profile_names = [row[0] for row in values if row]
    return profile_names

# Function to count entries by role and track status
def count_entries_by_role():
    # Your spreadsheet ID and ranges
    spreadsheet_id = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'  # Replace with your Google Sheets ID
    profile_range = 'profile!A2:O'  # Range for profile data
    campus_training_user_range = 'campus_training!B2:B'  # Range for usernames in campus training
    campus_training_status_range = 'campus_training!L2:L'  # Range for status column

    service = get_google_sheets_service()

    # Get profile and campus training data
    #print("Fetching profile data...")
    profile_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=profile_range).execute()
    #print("Profile data fetched:", profile_data)

    #print("Fetching campus training user data...")
    campus_training_user_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=campus_training_user_range).execute()
    #print("Campus training user data fetched:", campus_training_user_data)

    #print("Fetching campus training status data...")
    campus_training_status_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=campus_training_status_range).execute()
    #print("Campus training status data fetched:", campus_training_status_data)

    profile_values = profile_data.get('values', [])
    campus_training_user_values = campus_training_user_data.get('values', [])
    campus_training_status_values = campus_training_status_data.get('values', [])

    # Add 'Superadmin' to the roles list
    valid_roles = ['User', 'Manager', 'Co-ordinator', 'Superadmin']
    role_username_count = {role: {} for role in valid_roles}
    status_count = {role: {} for role in valid_roles}  # Track status counts per role and username
    total_count = 0

    # Define the statuses to track
    tracked_statuses = ['callback', 'no_response', 'follow_up', 'Fixed Appointment', 'closure']

    # Overall status count variables
    callback_total = 0
    no_response_total = 0
    follow_up_total = 0
    fixed_appointment_total = 0
    closure_total = 0

    # Map usernames to roles
    profile_dict = {}
    #print("Mapping usernames to roles...")
    for row in profile_values:
        if len(row) > 1:
            username = row[0]
            role = row[-1]
            if role in valid_roles:
                profile_dict[username] = role
    #print("Profile dictionary (username to role):", profile_dict)

    # Count occurrences of roles in campus training and track status
    #print("Counting occurrences of roles in campus training and tracking status...")
    for i in range(len(campus_training_user_values)):
        if campus_training_user_values[i]:
            username = campus_training_user_values[i][0]
            status = campus_training_status_values[i][0] if i < len(campus_training_status_values) else None

            #print(f"Processing user: {username}, Status: {status}")

            if username in profile_dict:
                role = profile_dict[username]
                #print(f"User {username} has role {role}")

                # Count role occurrences
                if username not in role_username_count[role]:
                    role_username_count[role][username] = 0
                role_username_count[role][username] += 1
                total_count += 1
                #print(f"Updated role_username_count for {role}: {role_username_count[role]}")

                # Count status occurrences
                if status and status in tracked_statuses:
                    if username not in status_count[role]:
                        status_count[role][username] = {s: 0 for s in tracked_statuses}
                    status_count[role][username][status] += 1
                    #print(f"Updated status_count for {role} and {username}: {status_count[role][username]}")

                    # Update overall status counts
                    if status == 'callback':
                        callback_total += 1
                    elif status == 'no_response':
                        no_response_total += 1
                    elif status == 'follow_up':
                        follow_up_total += 1
                    elif status == 'Fixed Appointment':
                        fixed_appointment_total += 1
                    elif status == 'closure':
                        closure_total += 1
                    #print("Updated overall status totals:", callback_total, no_response_total, follow_up_total, fixed_appointment_total, closure_total)

    #print("Total count:", total_count)
    #print("Role username count:", role_username_count)
    #print("Status count:", status_count)
    #print("Overall status counts:", callback_total, no_response_total, follow_up_total, fixed_appointment_total, closure_total)

    return (total_count, role_username_count, status_count, 
            callback_total, no_response_total, follow_up_total, fixed_appointment_total, closure_total)

# Function to count entries by role and track status for placement training
def count_entries_by_role_for_placement_training():
    # Your spreadsheet ID and ranges
    spreadsheet_id = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'  # Replace with your Google Sheets ID
    profile_range = 'profile!A2:O'  # Range for profile data
    placement_training_users_range = 'placement_training!B2:B'  # Range for usernames in placement training
    placement_training_status_range = 'placement_training!L2:L'  # Range for status column

    service = get_google_sheets_service()

    # Get profile and placement training data
    #print("Fetching profile data...")
    profile_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=profile_range).execute()
    #print("Profile data fetched:", profile_data)

    #print("Fetching placement training users data...")
    placement_training_users_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=placement_training_users_range).execute()
    #print("Placement training users data fetched:", placement_training_users_data)

    #print("Fetching placement training status data...")
    placement_training_status_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=placement_training_status_range).execute()
    #print("Placement training status data fetched:", placement_training_status_data)

    profile_data_values = profile_data.get('values', [])
    placement_training_users_values = placement_training_users_data.get('values', [])
    placement_training_status_values = placement_training_status_data.get('values', [])

    # Add 'Superadmin' to the roles list
    available_roles = ['User', 'Manager', 'Co-ordinator', 'Superadmin']
    role_user_count = {role: {} for role in available_roles}
    status_user_count = {role: {} for role in available_roles}  # Track status counts per role and username
    overall_count = 0

    # Define the statuses to track
    monitored_statuses = ['callback', 'no_response', 'follow_up', 'Fixed Appointment', 'closure']

    # Overall status count variables
    callback_total_count = 0
    no_response_total_count = 0
    follow_up_total_count = 0
    fixed_appointment_total_count = 0
    closure_total_count = 0

    # Map usernames to roles
    user_role_mapping = {}
    #print("Mapping usernames to roles...")
    for row in profile_data_values:
        if len(row) > 1:
            username = row[0]
            role = row[-1]
            if role in available_roles:
                user_role_mapping[username] = role
    #print("User role mapping (username to role):", user_role_mapping)

    # Count occurrences of roles in placement training and track status
    #print("Counting occurrences of roles in placement training and tracking status...")
    for i in range(len(placement_training_users_values)):
        if placement_training_users_values[i]:
            username = placement_training_users_values[i][0]
            status = placement_training_status_values[i][0] if i < len(placement_training_status_values) else None

            #print(f"Processing user: {username}, Status: {status}")

            if username in user_role_mapping:
                role = user_role_mapping[username]
                #print(f"User {username} has role {role}")

                # Count role occurrences
                if username not in role_user_count[role]:
                    role_user_count[role][username] = 0
                role_user_count[role][username] += 1
                overall_count += 1
                #print(f"Updated role_user_count for {role}: {role_user_count[role]}")

                # Count status occurrences
                if status and status in monitored_statuses:
                    if username not in status_user_count[role]:
                        status_user_count[role][username] = {s: 0 for s in monitored_statuses}
                    status_user_count[role][username][status] += 1
                    #print(f"Updated status_user_count for {role} and {username}: {status_user_count[role][username]}")

                    # Update overall status counts
                    if status == 'callback':
                        callback_total_count += 1
                    elif status == 'no_response':
                        no_response_total_count += 1
                    elif status == 'follow_up':
                        follow_up_total_count += 1
                    elif status == 'Fixed Appointment':
                        fixed_appointment_total_count += 1
                    elif status == 'closure':
                        closure_total_count += 1
                    #print("Updated overall status totals:", callback_total_count, no_response_total_count, follow_up_total_count, fixed_appointment_total_count, closure_total_count)

    #print("Overall count:", overall_count)
    #print("Role user count:", role_user_count)
    #print("Status user count:", status_user_count)
    #print("Overall status counts:", callback_total_count, no_response_total_count, follow_up_total_count, fixed_appointment_total_count, closure_total_count)

    return (overall_count, role_user_count, status_user_count, 
            callback_total_count, no_response_total_count, follow_up_total_count, fixed_appointment_total_count, closure_total_count)

# Function to count entries by role and track status for lateral training
def count_entries_by_role_for_lateral_training():
    # Your spreadsheet ID and ranges
    spreadsheet_id = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'  # Replace with your Google Sheets ID
    profile_range = 'profile!A2:O'  # Range for profile data
    lateral_training_users_range = 'lateral_training!B2:B'  # Range for usernames in lateral training
    lateral_training_status_range = 'lateral_training!H2:H'  # Range for status column

    service = get_google_sheets_service()

    # Get profile and lateral training data
    #print("Fetching profile data...")
    profile_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=profile_range).execute()
    #print("Profile data fetched:", profile_data)

    #print("Fetching lateral training users data...")
    lateral_training_users_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=lateral_training_users_range).execute()
    #print("Lateral training users data fetched:", lateral_training_users_data)

    #print("Fetching lateral training status data...")
    lateral_training_status_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=lateral_training_status_range).execute()
    #print("Lateral training status data fetched:", lateral_training_status_data)

    profile_data_values = profile_data.get('values', [])
    lateral_training_users_values = lateral_training_users_data.get('values', [])
    lateral_training_status_values = lateral_training_status_data.get('values', [])

    # Add 'Superadmin' to the roles list
    available_roles = ['User', 'Manager', 'Co-ordinator', 'Superadmin']
    role_user_count_lateral = {role: {} for role in available_roles}
    status_user_count_lateral = {role: {} for role in available_roles}  # Track status counts per role and username
    overall_count_lateral = 0

    # Define the statuses to track
    monitored_statuses_lateral = ['callback', 'no_response', 'follow_up', 'Fixed Appointment', 'closure']

    # Overall status count variables
    callback_total_count_lateral = 0
    no_response_total_count_lateral = 0
    follow_up_total_count_lateral = 0
    fixed_appointment_total_count_lateral = 0
    closure_total_count_lateral = 0

    # Map usernames to roles
    user_role_mapping_lateral = {}
    #print("Mapping usernames to roles...")
    for row in profile_data_values:
        if len(row) > 1:
            username = row[0]
            role = row[-1]
            if role in available_roles:
                user_role_mapping_lateral[username] = role
    #print("User role mapping (username to role):", user_role_mapping_lateral)

    # Count occurrences of roles in lateral training and track status
    #print("Counting occurrences of roles in lateral training and tracking status...")
    for i in range(len(lateral_training_users_values)):
        if lateral_training_users_values[i]:
            username = lateral_training_users_values[i][0]
            status = lateral_training_status_values[i][0] if i < len(lateral_training_status_values) else None

            #print(f"Processing user: {username}, Status: {status}")

            if username in user_role_mapping_lateral:
                role = user_role_mapping_lateral[username]
                #print(f"User {username} has role {role}")

                # Count role occurrences
                if username not in role_user_count_lateral[role]:
                    role_user_count_lateral[role][username] = 0
                role_user_count_lateral[role][username] += 1
                overall_count_lateral += 1
                #print(f"Updated role_user_count for {role}: {role_user_count_lateral[role]}")

                # Count status occurrences
                if status and status in monitored_statuses_lateral:
                    if username not in status_user_count_lateral[role]:
                        status_user_count_lateral[role][username] = {s: 0 for s in monitored_statuses_lateral}
                    status_user_count_lateral[role][username][status] += 1
                    #print(f"Updated status_user_count for {role} and {username}: {status_user_count_lateral[role][username]}")

                    # Update overall status counts
                    if status == 'callback':
                        callback_total_count_lateral += 1
                    elif status == 'no_response':
                        no_response_total_count_lateral += 1
                    elif status == 'follow_up':
                        follow_up_total_count_lateral += 1
                    elif status == 'Fixed Appointment':
                        fixed_appointment_total_count_lateral += 1
                    elif status == 'closure':
                        closure_total_count_lateral += 1
                    #print("Updated overall status totals:", callback_total_count_lateral, no_response_total_count_lateral, follow_up_total_count_lateral, fixed_appointment_total_count_lateral, closure_total_count_lateral)

    #print("Overall count:", overall_count_lateral)
    #print("Role user count:", role_user_count_lateral)
    #print("Status user count:", status_user_count_lateral)
    #print("Overall status counts:", callback_total_count_lateral, no_response_total_count_lateral, follow_up_total_count_lateral, fixed_appointment_total_count_lateral, closure_total_count_lateral)

    return (overall_count_lateral, role_user_count_lateral, status_user_count_lateral, 
            callback_total_count_lateral, no_response_total_count_lateral, follow_up_total_count_lateral, 
            fixed_appointment_total_count_lateral, closure_total_count_lateral)

# Function to count entries by role and track status for corporate training
def count_entries_by_role_for_corporate_training():
    # Your spreadsheet ID and ranges
    spreadsheet_id = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'  # Replace with your Google Sheets ID
    profile_range = 'profile!A2:O'  # Range for profile data
    corporate_training_users_range = 'corporate_training!B2:B'  # Range for usernames in corporate training
    corporate_training_status_range = 'corporate_training!J2:J'  # Range for status column

    service = get_google_sheets_service()

    # Get profile and corporate training data
    # print("Fetching profile data...")
    profile_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=profile_range).execute()
    # print("Profile data fetched:", profile_data)

    # print("Fetching corporate training users data...")
    corporate_training_users_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=corporate_training_users_range).execute()
    # print("Corporate training users data fetched:", corporate_training_users_data)

    # print("Fetching corporate training status data...")
    corporate_training_status_data = service.spreadsheets().values().get(spreadsheetId=spreadsheet_id, range=corporate_training_status_range).execute()
    # print("Corporate training status data fetched:", corporate_training_status_data)

    profile_data_values = profile_data.get('values', [])
    corporate_training_users_values = corporate_training_users_data.get('values', [])
    corporate_training_status_values = corporate_training_status_data.get('values', [])

    # Add 'Superadmin' to the roles list
    available_roles = ['User', 'Manager', 'Co-ordinator', 'Superadmin']
    role_user_count_corporate = {role: {} for role in available_roles}
    status_user_count_corporate = {role: {} for role in available_roles}  # Track status counts per role and username
    overall_count_corporate = 0

    # Define the statuses to track
    monitored_statuses_corporate = ['callback', 'no_response', 'follow_up', 'Fixed Appointment', 'closure']

    # Overall status count variables
    callback_total_count_corporate = 0
    no_response_total_count_corporate = 0
    follow_up_total_count_corporate = 0
    fixed_appointment_total_count_corporate = 0
    closure_total_count_corporate = 0

    # Map usernames to roles
    user_role_mapping_corporate = {}
    for row in profile_data_values:
        if len(row) > 1:
            username = row[0]
            role = row[-1]
            if role in available_roles:
                user_role_mapping_corporate[username] = role

    # Count occurrences of roles in corporate training and track status
    for i in range(len(corporate_training_users_values)):
        if corporate_training_users_values[i]:
            username = corporate_training_users_values[i][0]
            status = corporate_training_status_values[i][0] if i < len(corporate_training_status_values) else None


            if username in user_role_mapping_corporate:
                role = user_role_mapping_corporate[username]

                # Count role occurrences
                if username not in role_user_count_corporate[role]:
                    role_user_count_corporate[role][username] = 0
                role_user_count_corporate[role][username] += 1
                overall_count_corporate += 1

                # Count status occurrences
                if status and status in monitored_statuses_corporate:
                    if username not in status_user_count_corporate[role]:
                        status_user_count_corporate[role][username] = {s: 0 for s in monitored_statuses_corporate}
                    status_user_count_corporate[role][username][status] += 1

                    # Update overall status counts
                    if status == 'callback':
                        callback_total_count_corporate += 1
                    elif status == 'no_response':
                        no_response_total_count_corporate += 1
                    elif status == 'follow_up':
                        follow_up_total_count_corporate += 1
                    elif status == 'Fixed Appointment':
                        fixed_appointment_total_count_corporate += 1
                    elif status == 'closure':
                        closure_total_count_corporate += 1


    return (overall_count_corporate, role_user_count_corporate, status_user_count_corporate, 
            callback_total_count_corporate, no_response_total_count_corporate, follow_up_total_count_corporate, 
            fixed_appointment_total_count_corporate, closure_total_count_corporate)

def index_superadmin(request):

    session_email = request.session.get('email')  # Get session email
    if not session_email:
        return render(request, "pages/index_superadmin.html", {
            'working_hour': "0",
            'working_days': "0",
            'working_days_in_month': "0",
            'balance_leave': "0",
            'leave_taken': "0",
            'email_list': [],
            'selected_email': None,
            'total_count': 0,
            'role_username_count': {},
            'status_count': {},
            'callback_total': 0,
            'no_response_total': 0,
            'follow_up_total': 0,
            'fixed_appointment_total': 0,
            'closure_total': 0,
            'overall_count_placement': 0,
            'role_user_count_placement': {},
            'status_user_count_placement': {},
            'overall_count_lateral': 0,
            'role_user_count_lateral': {},
            'status_user_count_lateral': {},
            'overall_count_corporate': 0,
            'role_user_count_corporate': {},
            'status_user_count_corporate': {},
            'profiles': []
        })

    # Fetch necessary data
    email_list = get_email_list()  # Fetch emails from the sheet
    current_month = datetime.datetime.now().strftime('%b').lower()  # e.g., "jan", "feb"

    # Fetch working details
    working_hour, working_days_person = fetch_work_time_manager(session_email, current_month)
    working_days_person = float(working_days_person) if working_days_person else 0.0

    balance_leave, working_days_in_month = fetch_balance_leave_manager(current_month)
    working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

    leave_taken = max(0, working_days_in_month - working_days_person)
    balance_leave_remaining = max(0, balance_leave - leave_taken)

    # Fetch role-based counts
    total_count, role_username_count, status_count, callback_total, no_response_total, follow_up_total, fixed_appointment_total, closure_total = count_entries_by_role()
    
    overall_count_placement, role_user_count_placement, status_user_count_placement, callback_total_count_placement, no_response_total_count_placement, follow_up_total_count_placement, fixed_appointment_total_count_placement, closure_total_count_placement = count_entries_by_role_for_placement_training()

    overall_count_lateral, role_user_count_lateral, status_user_count_lateral, callback_total_count_lateral, no_response_total_count_lateral, follow_up_total_count_lateral, fixed_appointment_total_count_lateral, closure_total_count_lateral = count_entries_by_role_for_lateral_training()

    overall_count_corporate, role_user_count_corporate, status_user_count_corporate, callback_total_count_corporate, no_response_total_count_corporate, follow_up_total_count_corporate, fixed_appointment_total_count_corporate, closure_total_count_corporate = count_entries_by_role_for_corporate_training()

    profiles = get_profile_names()


    context = {
        # Working details
        'working_hour': working_hour if working_hour else "No data",
        'working_days': working_days_person if working_days_person else 0,
        'working_days_in_month': working_days_in_month if working_days_in_month else 0,
        'leave_taken': leave_taken,
        'balance_leave': balance_leave_remaining,
        'email_list': email_list,
        'selected_email': session_email,

        # Campus Training Data
        'total_count': total_count,
        'role_username_count': role_username_count,
        'status_count': status_count,
        'callback_total': callback_total,
        'no_response_total': no_response_total,
        'follow_up_total': follow_up_total,
        'fixed_appointment_total': fixed_appointment_total,
        'closure_total': closure_total,
        
        # Placement Training Data
        'overall_count_placement': overall_count_placement,
        'role_user_count_placement': role_user_count_placement,
        'status_user_count_placement': status_user_count_placement,
        'callback_total_count_placement': callback_total_count_placement,
        'no_response_total_count_placement': no_response_total_count_placement,
        'follow_up_total_count_placement': follow_up_total_count_placement,
        'fixed_appointment_total_count_placement': fixed_appointment_total_count_placement,
        'closure_total_count_placement': closure_total_count_placement,

        # Lateral Training Data
        'overall_count_lateral': overall_count_lateral,
        'role_user_count_lateral': role_user_count_lateral,
        'status_user_count_lateral': status_user_count_lateral,
        'callback_total_count_lateral': callback_total_count_lateral,
        'no_response_total_count_lateral': no_response_total_count_lateral,
        'follow_up_total_count_lateral': follow_up_total_count_lateral,
        'fixed_appointment_total_count_lateral': fixed_appointment_total_count_lateral,
        'closure_total_count_lateral': closure_total_count_lateral,

        # Corporate Training Data
        'overall_count_corporate': overall_count_corporate,
        'role_user_count_corporate': role_user_count_corporate,
        'status_user_count_corporate': status_user_count_corporate,
        'callback_total_count_corporate': callback_total_count_corporate,
        'no_response_total_count_corporate': no_response_total_count_corporate,
        'follow_up_total_count_corporate': follow_up_total_count_corporate,
        'fixed_appointment_total_count_corporate': fixed_appointment_total_count_corporate,
        'closure_total_count_corporate': closure_total_count_corporate,

        'profiles': profiles
    }

    return render(request, 'pages/index_superadmin.html', context)

RANGE_NAME_PROFILE = 'profile!A:AP'
def get_email_list():
    """Fetch all emails from the 2nd column of the profile sheet (excluding the header)."""
    creds = service_account.Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE).execute()

    values = sheet.get('values', [])
    if not values:
        return []
    
    emails = [row[1] for row in values[1:] if len(row) > 1]  # Skip header row and ensure row has at least 2 columns
    return emails

#==========================superadmin dashbard end=========================================================

#================================ Manager Dashboard ================================

SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH
SCOPES = ["https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
# Google Sheets Configuration

def get_google_sheets_service():
    """Initialize and return the Google Sheets API service."""
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return build('sheets', 'v4', credentials=creds)

def get_profile_names():
    """Fetch profile names where role == 'User' from Google Sheets."""
    service = get_google_sheets_service()
    sheet = service.spreadsheets()

    # Define spreadsheet details
    SPREADSHEET_ID = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"
    PROFILE_NAMES_RANGE = "profile!A2:A"  # Profile names
    ROLES_RANGE = "profile!O2:O"         # Corresponding roles

    # Fetch profile names
    names_response = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=PROFILE_NAMES_RANGE).execute()
    profile_names_data = names_response.get("values", [])

    # Fetch corresponding roles
    roles_response = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=ROLES_RANGE).execute()
    roles_data = roles_response.get("values", [])

    # Flatten lists and filter only "User" roles
    profile_names = [profile_names_data[i][0] for i in range(len(profile_names_data)) if i < len(roles_data) and roles_data[i][0] == "User"]

    return profile_names

def count_training_entries(session_username):
    """Counts rows from 'campus_training', groups them by role, and counts statuses."""
    service = get_google_sheets_service()
    sheets = service.spreadsheets()

    SPREADSHEET_ID = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"

    # Fetch usernames from 'campus_training'
    training_range = "campus_training!B2:B"
    training_response = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range=training_range).execute()
    training_data = training_response.get("values", [])

    # Fetch roles from 'profile'
    profile_roles_range = "profile!O2:O"
    profile_roles_response = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range=profile_roles_range).execute()
    roles_data = profile_roles_response.get("values", [])

    # Fetch profile usernames from 'profile'
    profile_usernames_range = "profile!A2:A"
    profile_usernames_response = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range=profile_usernames_range).execute()
    profile_usernames_data = profile_usernames_response.get("values", [])

    # Fetch statuses from 'campus_training'
    status_range = "campus_training!L2:L"
    status_response = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range=status_range).execute()
    status_data = status_response.get("values", [])

    # Convert fetched data to lists
    training_usernames = [row[0] for row in training_data if row]
    profile_usernames = [row[0] for row in profile_usernames_data if row]
    profile_roles = [row[0] if row else None for row in roles_data]
    statuses = [row[0] if row else "Unknown" for row in status_data]

    # Create a dictionary mapping profile usernames to roles
    profile_role_map = {profile_usernames[i]: profile_roles[i] for i in range(len(profile_usernames)) if i < len(profile_roles)}

    # Initialize counters
    total_count = 0
    role_wise_count = {"User": {}, "Manager": {}}

    # Initialize individual status counters
    callback_count = 0
    follow_up_count = 0
    closure_count = 0
    no_response_count = 0
    fixed_appointment_count = 0

    # Define status categories
    valid_statuses = {"callback", "closure", "no_response", "Fixed Appointment", "follow_up"}

    # Process each username in training_data
    for index, username in enumerate(training_usernames):
        role = profile_role_map.get(username, "Unknown")  # Get role
        status = statuses[index] if index < len(statuses) else "Unknown"  # Get status

        # Count total for all "User" roles and request.session.username (Manager)
        if role == "User" or username == session_username:
            total_count += 1  # Count the row

        # Skip invalid status rows for status counts
        if status not in valid_statuses:
            continue  

        # Count status only for "User" or request.session.username
        if role == "User":
            if username not in role_wise_count["User"]:
                role_wise_count["User"][username] = {}
            role_wise_count["User"][username][status] = role_wise_count["User"][username].get(status, 0) + 1

        elif username == session_username:  # Only count if Manager matches session email
            if username not in role_wise_count["Manager"]:
                role_wise_count["Manager"][username] = {}
            role_wise_count["Manager"][username][status] = role_wise_count["Manager"][username].get(status, 0) + 1

        # Update individual status counts only for valid User and session_username
        if role == "User" or username == session_username:
            if status == "callback":
                callback_count += 1
            elif status == "follow_up":
                follow_up_count += 1
            elif status == "closure":
                closure_count += 1
            elif status == "no_response":
                no_response_count += 1
            elif status == "Fixed Appointment":
                fixed_appointment_count += 1

    return total_count, role_wise_count, callback_count, follow_up_count, closure_count, no_response_count, fixed_appointment_count

def count_placement_entries(session_username):
    """Counts rows from 'placement_training', groups them by role, and counts statuses."""
    
    service = get_google_sheets_service()
    sheets = service.spreadsheets()

    SPREADSHEET_ID = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"

    # Fetch necessary data from Google Sheets
    placement_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="placement_training!B2:B").execute().get("values", [])
    roles_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="profile!O2:O").execute().get("values", [])
    profile_usernames_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="profile!A2:A").execute().get("values", [])
    status_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="placement_training!L2:L").execute().get("values", [])

    # Convert fetched data to lists
    placement_usernames = [row[0] for row in placement_data if row]
    profile_usernames = [row[0] for row in profile_usernames_data if row]
    profile_roles = [row[0] if row else None for row in roles_data]
    statuses = [row[0] if row else "Unknown" for row in status_data]

    # Map profile usernames to roles
    profile_role_map = {profile_usernames[i]: profile_roles[i] for i in range(len(profile_usernames)) if i < len(profile_roles)}

    # Initialize counters
    total_entries = 0
    role_wise_entries = {"User": {}, "Manager": {}}
    
    # Initialize individual status counters
    callback_total = 0
    follow_up_total = 0
    closure_total = 0
    no_response_total = 0
    fixed_appointment_total = 0

    # Define valid statuses
    valid_statuses = ["callback", "closure", "no_response", "Fixed Appointment", "follow_up"]

    # Process each username in placement_data
    for index, username in enumerate(placement_usernames):
        role = profile_role_map.get(username, "Unknown")
        status = statuses[index] if index < len(statuses) else "Unknown"

        # Count all Users and the session Manager
        if role == "User" or username == session_username:
            total_entries += 1

        # Only count statuses for "User" and session Manager
        if role == "User" or username == session_username:
            if status in valid_statuses:
                if status == "callback":
                    callback_total += 1
                elif status == "follow_up":
                    follow_up_total += 1
                elif status == "closure":
                    closure_total += 1
                elif status == "no_response":
                    no_response_total += 1
                elif status == "Fixed Appointment":
                    fixed_appointment_total += 1

                # Store data in role-wise dictionary
                if role == "User":
                    if username not in role_wise_entries["User"]:
                        role_wise_entries["User"][username] = {}
                    role_wise_entries["User"][username][status] = role_wise_entries["User"][username].get(status, 0) + 1

                elif username == session_username:  # Only count if Manager matches session username
                    if username not in role_wise_entries["Manager"]:
                        role_wise_entries["Manager"][username] = {}
                    role_wise_entries["Manager"][username][status] = role_wise_entries["Manager"][username].get(status, 0) + 1

    return total_entries, role_wise_entries, callback_total, follow_up_total, closure_total, no_response_total, fixed_appointment_total

def count_lateral_entries(session_username):
    """Counts rows from 'lateral_training', groups them by role, and counts statuses."""
    
    service = get_google_sheets_service()
    sheets = service.spreadsheets()

    SPREADSHEET_ID = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"

    # Fetch necessary data from Google Sheets
    lateral_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="lateral_training!B2:B").execute().get("values", [])
    roles_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="profile!O2:O").execute().get("values", [])
    profile_usernames_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="profile!A2:A").execute().get("values", [])
    status_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="lateral_training!H2:H").execute().get("values", [])

    # Convert fetched data to lists
    lateral_usernames = [row[0] for row in lateral_data if row]
    profile_usernames = [row[0] for row in profile_usernames_data if row]
    profile_roles = [row[0] if row else "Unknown" for row in roles_data]
    statuses = [row[0] if row else "Unknown" for row in status_data]

    # Map profile usernames to roles
    profile_role_map = {profile_usernames[i]: profile_roles[i] for i in range(len(profile_usernames)) if i < len(profile_roles)}

    # Initialize counters
    total_entries = 0
    role_wise_entries = {"User": {}, "Manager": {}}
    
    # Initialize individual status counters
    callback_total = 0
    follow_up_total = 0
    closure_total = 0
    no_response_total = 0
    fixed_appointment_total = 0

    # Define valid statuses
    valid_statuses = ["callback", "closure", "no_response", "Fixed Appointment", "follow_up"]

    # Process each username in lateral_data
    for index, username in enumerate(lateral_usernames):
        role = profile_role_map.get(username, "Unknown")
        status = statuses[index] if index < len(statuses) else "Unknown"

        # Count all Users and the session Manager
        if role == "User" or username == session_username:
            total_entries += 1

        # Only count statuses for "User" and session Manager
        if role == "User" or username == session_username:
            if status in valid_statuses:
                if status == "callback":
                    callback_total += 1
                elif status == "follow_up":
                    follow_up_total += 1
                elif status == "closure":
                    closure_total += 1
                elif status == "no_response":
                    no_response_total += 1
                elif status == "Fixed Appointment":
                    fixed_appointment_total += 1

                # Store data in role-wise dictionary
                if role == "User":
                    if username not in role_wise_entries["User"]:
                        role_wise_entries["User"][username] = {}
                    role_wise_entries["User"][username][status] = role_wise_entries["User"][username].get(status, 0) + 1

                elif username == session_username:  # Only count if Manager matches session username
                    if username not in role_wise_entries["Manager"]:
                        role_wise_entries["Manager"][username] = {}
                    role_wise_entries["Manager"][username][status] = role_wise_entries["Manager"][username].get(status, 0) + 1

    return total_entries, role_wise_entries, callback_total, follow_up_total, closure_total, no_response_total, fixed_appointment_total

def count_corporate_entries(session_username):
    """Counts rows from 'corporate_training', groups them by role, and counts statuses."""

    service = get_google_sheets_service()
    sheets = service.spreadsheets()

    # Spreadsheet ID
    SPREADSHEET_ID = "1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE"

    # Fetch required data
    corporate_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="corporate_training!B2:B").execute().get("values", [])
    roles_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="profile!O2:O").execute().get("values", [])
    profile_usernames_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="profile!A2:A").execute().get("values", [])
    status_data = sheets.values().get(spreadsheetId=SPREADSHEET_ID, range="corporate_training!J2:J").execute().get("values", [])


    # Convert fetched data to lists (handle empty values)
    corporate_usernames = [row[0].strip() for row in corporate_data if row]
    profile_usernames = [row[0].strip() for row in profile_usernames_data if row]
    profile_roles = [row[0].strip() if row else "Unknown" for row in roles_data]
    statuses = [row[0].strip() if row else "Unknown" for row in status_data]

    # Create a dictionary to map profile usernames to roles
    profile_role_map = {profile_usernames[i]: profile_roles[i] for i in range(len(profile_usernames)) if i < len(profile_roles)}


    # Initialize counters
    total_corporate_entries = 0
    role_wise_corporate_entries = {"User": {}, "Manager": {}}
    
    # Initialize individual status counters
    status_counts = {
        "callback": 0,
        "follow_up": 0,
        "closure": 0,
        "no_response": 0,
        "Fixed Appointment": 0
    }

    # Define valid statuses
    valid_statuses = set(status_counts.keys())

    # Process each username in corporate_data and find its role and status
    for index, username in enumerate(corporate_usernames):
        username = username.strip()  # Normalize username
        role = profile_role_map.get(username, "Unknown")  # Get role
        status = statuses[index] if index < len(statuses) else "Unknown"  # Get status


        # Count all "Users" and the session "Manager" for total entries
        if role == "User" or username == session_username:
            total_corporate_entries += 1

        # Only count statuses for "User" and the session "Manager"
        if (role == "User" or username == session_username) and status in valid_statuses:
            status_counts[status] += 1

            # Store data in role-wise dictionary
            if role == "User":
                if username not in role_wise_corporate_entries["User"]:
                    role_wise_corporate_entries["User"][username] = {}
                role_wise_corporate_entries["User"][username][status] = role_wise_corporate_entries["User"][username].get(status, 0) + 1

            elif username == session_username:  # Only count if Manager matches session username
                if username not in role_wise_corporate_entries["Manager"]:
                    role_wise_corporate_entries["Manager"][username] = {}
                role_wise_corporate_entries["Manager"][username][status] = role_wise_corporate_entries["Manager"][username].get(status, 0) + 1


    return (
        total_corporate_entries,
        role_wise_corporate_entries,
        status_counts["callback"],
        status_counts["follow_up"],
        status_counts["closure"],
        status_counts["no_response"],
        status_counts["Fixed Appointment"]
    )

def index_manager(request):
    session_email = request.session.get('email', "")
    session_username = request.session.get("username", "")

    if not session_email:
        return render(request, "pages/index_manager.html", {
            'working_hour': "0",
            'working_days': "0",
            'working_days_in_month': "0",
            'balance_leave': "0",
            'leave_taken': "0",
            'email_list': [],
            'selected_email': None,
            'profiles': [],
            'total_count': 0,
            'role_wise_count': {},
            'callback_count': 0,
            'follow_up_count': 0,
            'closure_count': 0,
            'no_response_count': 0,
            'fixed_appointment_count': 0,
            'total_placement_count': 0,
            'role_wise_placement_count': {},
            'placement_callback_count': 0,
            'placement_follow_up_count': 0,
            'placement_closure_count': 0,
            'placement_no_response_count': 0,
            'placement_fixed_appointment_count': 0,
            'total_lateral_count': 0,
            'role_wise_lateral_count': {},
            'lateral_callback_count': 0,
            'lateral_follow_up_count': 0,
            'lateral_closure_count': 0,
            'lateral_no_response_count': 0,
            'lateral_fixed_appointment_count': 0,
            'total_corporate_count': 0,
            'role_wise_corporate_count': {},
            'corporate_callback_count': 0,
            'corporate_follow_up_count': 0,
            'corporate_closure_count': 0,
            'corporate_no_response_count': 0,
            'corporate_fixed_appointment_count': 0,
        })

    # Fetch training data
    (
        total_count, role_wise_count, callback_count, follow_up_count,
        closure_count, no_response_count, fixed_appointment_count
    ) = count_training_entries(session_username)

    # Fetch placement data
    (
        total_placement_count, role_wise_placement_count, placement_callback_count,
        placement_follow_up_count, placement_closure_count, placement_no_response_count,
        placement_fixed_appointment_count
    ) = count_placement_entries(session_username)

    # Fetch lateral training data
    (
        total_lateral_count, role_wise_lateral_count, lateral_callback_count,
        lateral_follow_up_count, lateral_closure_count, lateral_no_response_count,
        lateral_fixed_appointment_count
    ) = count_lateral_entries(session_username)

    # Fetch corporate training data
    (
        total_corporate_count, role_wise_corporate_count, corporate_callback_count,
        corporate_follow_up_count, corporate_closure_count, corporate_no_response_count,
        corporate_fixed_appointment_count
    ) = count_corporate_entries(session_username)

    # Fetch email list
    email_list = get_email_list_manager(session_email)

    # Fetch working hours & leave data
    current_month = datetime.datetime.now().strftime('%b').lower()
    working_hour, working_days_person = fetch_work_time_manager(session_email, current_month)
    working_days_person = float(working_days_person) if working_days_person else 0.0

    balance_leave, working_days_in_month = fetch_balance_leave_manager(current_month)
    working_days_in_month = float(working_days_in_month) if working_days_in_month else 0.0

    leave_taken = max(0, working_days_in_month - working_days_person)
    balance_leave_remaining = max(0, balance_leave - leave_taken)

    # Fetch profile names
    profiles = get_profile_names()

    context = {
        # Email & Profiles
        'email_list': email_list,
        'selected_email': session_email,
        'profiles': profiles,

        # Working hours & Leave
        'working_hour': working_hour if working_hour else "No data",
        'working_days': working_days_person if working_days_person else 0,
        'working_days_in_month': working_days_in_month if working_days_in_month else 0,
        'leave_taken': leave_taken,
        'balance_leave': balance_leave_remaining,

        # Training Data
        "total_count": total_count,
        "role_wise_count": role_wise_count,
        "callback_count": callback_count,
        "follow_up_count": follow_up_count,
        "closure_count": closure_count,
        "no_response_count": no_response_count,
        "fixed_appointment_count": fixed_appointment_count,

        # Placement Data
        "total_placement_count": total_placement_count,
        "role_wise_placement_count": role_wise_placement_count,
        "placement_callback_count": placement_callback_count,
        "placement_follow_up_count": placement_follow_up_count,
        "placement_closure_count": placement_closure_count,
        "placement_no_response_count": placement_no_response_count,
        "placement_fixed_appointment_count": placement_fixed_appointment_count,

        # Lateral Training Data
        "total_lateral_count": total_lateral_count,
        "role_wise_lateral_count": role_wise_lateral_count,
        "lateral_callback_count": lateral_callback_count,
        "lateral_follow_up_count": lateral_follow_up_count,
        "lateral_closure_count": lateral_closure_count,
        "lateral_no_response_count": lateral_no_response_count,
        "lateral_fixed_appointment_count": lateral_fixed_appointment_count,

        # Corporate Training Data
        "total_corporate_count": total_corporate_count,
        "role_wise_corporate_count": role_wise_corporate_count,
        "corporate_callback_count": corporate_callback_count,
        "corporate_follow_up_count": corporate_follow_up_count,
        "corporate_closure_count": corporate_closure_count,
        "corporate_no_response_count": corporate_no_response_count,
        "corporate_fixed_appointment_count": corporate_fixed_appointment_count,
    }

    return render(request, "pages/index_manager.html", context)

RANGE_NAME_PROFILE = 'profile!A:AP'
def get_email_list_manager(current_session_email):
    """Fetch emails based on the current session email and user role."""

    creds = service_account.Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets().values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME_PROFILE).execute()

    values = sheet.get('values', [])
    if not values:
        return []
    
    emails = []
    for row in values[1:]:  # Skip header row
        if len(row) > 14:  # Ensure row has at least 15 columns
            email = row[1]  # 2nd column (Email)
            role = row[14]  # 15th column (Role)
            
            if email == current_session_email or role == "User":
                emails.append(email)
    
    return emails

    
#==================================================================================

