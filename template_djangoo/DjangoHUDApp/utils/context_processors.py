from django.urls import resolve
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from django.conf import settings
import json
    
GOOGLE_CREDENTIALS_PATH =  r"E:\template_djangoo\template_djangoo\DjangoHUDApp\credentials\google_credentials.json"

# this is for role and access part
# Google Sheets API credentials and configuration
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH
SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
RANGE_NAME = 'profile!A:AM'  # Assuming the role is in column 15

def get_user_role_and_filter_from_spreadsheet(email):
    credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=['https://www.googleapis.com/auth/spreadsheets.readonly'])
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()

    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
    rows = result.get('values', [])

    for row in rows:
        if len(row) > 1 and row[1].strip() == email:  # Assuming email is in column 2 (index 1)
            role= row[14]  # Assuming the role is in column 15 (index 14)
            filter_data = json.loads(row[36]) if len(row) > 36 else {}  # Assuming filter data is in column 37 (index 36)
            return role, filter_data
    return None, {}

def get_sidebar_context(request):
    currents_user_role = None
    currents_user_filter = {}
    currents_user_email = request.session.get('email')  # Assuming the email is saved in session

    if currents_user_email:
        currents_user_role, currents_user_filter = get_user_role_and_filter_from_spreadsheet(currents_user_email)

    return {
        'currents_user_role': currents_user_role,
        'currents_user_filter': currents_user_filter
    }

# Google Sheets API credentials and configuration
SERVICE_ACCOUNT_FILE = GOOGLE_CREDENTIALS_PATH
SPREADSHEET_ID = '1yIixxRzO7rqG9Iey7r9zQfww-e89zwqpjBpb3TxE0fE'
RANGE_NAME = 'profile!A:AM'  # Assuming the role is in column 15

def get_user_role_from_spreadsheet(email):
    credentials = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=['https://www.googleapis.com/auth/spreadsheets.readonly'])
    service = build('sheets', 'v4', credentials=credentials)
    sheet = service.spreadsheets()

    result = sheet.values().get(spreadsheetId=SPREADSHEET_ID, range=RANGE_NAME).execute()
    rows = result.get('values', [])

    for row in rows:
        if len(row) > 1 and row[1].strip() == email:  # Assuming email is in column 2 (index 1)
            return row[14]  # Assuming the role is in column 15 (index 14)
    return None

def user_role(request):
    current_user_role = None
    current_user_email = request.session.get('email')  # Assuming the email is saved in session

    if current_user_email:
        current_user_role = get_user_role_from_spreadsheet(current_user_email)

    return {
        'current_user_role': current_user_role
    }

def mark_active_link(menu, current_path_name):
    for item in menu:
        item['is_active'] = item.get('name', '') == current_path_name

        if 'children' in item:
            item['children'] = mark_active_link(item['children'], current_path_name)

            if any(child.get('is_active', False) for child in item['children']):
                item['is_active'] = True

    return menu

def sidebar_menu(request):
	sidebar_menu = [{
		'text': 'Navigation',
		'is_header': 1
	},
    # {
	# 	'url': '/',
	# 	'icon': 'bi bi-cpu',
	# 	'text': 'Dashboard',
	# 	'name': 'index'
	# }, {
	# 	'url': '/analytics',
	# 	'icon': 'bi bi-bar-chart',
	# 	'text': 'Analytics',
	# 	'name': 'analytics'
	# }, {
	# 	'icon': 'bi bi-envelope',
	# 	'text': 'Email',
	# 	'children': [{
	# 		'url': '/email/inbox',
	# 		'action': 'Inbox',
	# 		'text': 'Inbox',
	# 		'name': 'emailInbox'
	# 	}, {
	# 		'url': '/email/compose',
	# 		'action': 'Compose',
	# 		'text': 'Compose',
	# 		'name': 'emailCompose'
	# 	}, {
	# 		'url': '/email/detail',
	# 		'action': 'Detail',
	# 		'text': 'Detail',
	# 		'name': 'emailDetail'
	# 	}]
	# }
	# , {
	# 	'is_divider': 1
	# }, 
    
	# {
	# 	'text': 'Components',
	# 	'is_header': 1
	# }, {
	# 	'url': '/widgets',
	# 	'icon': 'bi bi-columns-gap',
	# 	'text': 'Widgets',
	# 	'name': 'widgets'
	# }, {
	# 	'icon': 'bi bi-bag-check',
	# 	'text': 'POS System',
	# 	'children': [{
	# 		'url': '/pos/customer-order',
	# 		'text': 'Customer Order',
	# 		'name': 'posCustomerOrder'
	# 	}, {
	# 		'url': '/pos/kitchen-order',
	# 		'text': 'Kitchen Order',
	# 		'name': 'posKitchenOrder'
	# 	}, {
	# 		'url': '/pos/counter-checkout',
	# 		'text': 'Counter Checkout',
	# 		'name': 'posCounterCheckout'
	# 	}, {
	# 		'url': '/pos/table-booking',
	# 		'text': 'Table Booking',
	# 		'name': 'posTableBooking'
	# 	}, {
	# 		'url': '/pos/menu-stock',
	# 		'text': 'Menu Stock',
	# 		'name': 'posMenuStock'
	# 	}]
	# }, {
	# 	'icon': 'fa fa-heart',
	# 	'text': 'UI Kits',
	# 	'children': [{
	# 		'url': '/ui/bootstrap',
	# 		'text': 'Bootstrap',
	# 		'name': 'uiBootstrap'
	# 	}, {
	# 		'url': '/ui/buttons',
	# 		'text': 'Buttons',
	# 		'name': 'uiButtons'
	# 	}, {
	# 		'url': '/ui/card',
	# 		'text': 'Card',
	# 		'name': 'uiCard'
	# 	}, {
	# 		'url': '/ui/icons',
	# 		'text': 'Icons',
	# 		'name': 'uiIcons'
	# 	}, {
	# 		'url': '/ui/modal-notifications',
	# 		'text': 'Modal & Notifications',
	# 		'name': 'uiModalNotifications'
	# 	}, {
	# 		'url': '/ui/typography',
	# 		'text': 'Typography',
	# 		'name': 'uiTypography'
	# 	}, {
	# 		'url': '/ui/tabs-accordions',
	# 		'text': 'Tabs & Accordions',
	# 		'name': 'uiTabsAccordions'
	# 	}]
	# }, {
	# 	'icon': 'bi bi-pen',
	# 	'text': 'Forms',
	# 	'children': [{
	# 		'url': '/form/elements',
	# 		'text': 'Form Elements',
	# 		'name': 'formElements'
	# 	}, {
	# 		'url': '/form/plugins',
	# 		'text': 'Form Plugins',
	# 		'name': 'formPlugins'
	# 	}, {
	# 		'url': '/form/wizards',
	# 		'text': 'Wizards',
	# 		'name': 'formWizards'
	# 	}]
	# }, {
	# 	'icon': 'bi bi-grid-3x3',
	# 	'text': 'Tables',
	# 	'children': [{
	# 		'url': '/table/elements',
	# 		'text': 'Table Elements',
	# 		'name': 'tableElements'
	# 	},
	# 	{
	# 		'url': '/table/plugins',
	# 		'text': 'Table Plugins',
	# 		'name': 'tablePlugins'
	# 	}]
	# }, {
	# 	'icon': 'bi bi-pie-chart',
	# 	'text': 'Charts',
	# 	'children': [{
	# 		'url': '/chart/js',
	# 		'text': 'Chart.js',
	# 		'name': 'chartJs'
	# 	},{
	# 		'url': '/chart/apex',
	# 		'text': 'Apexcharts.js',
	# 		'name': 'chartApex'
	# 	}]
	# }, {
	# 	'url': '/map',
	# 	'icon': 'bi bi-compass',
	# 	'text': 'Map',
	# 	'name': 'map'
	# }, {
	# 	'url': 'Layout',
	# 	'icon': 'bi bi-layout-sidebar',
	# 	'text': 'Layout',
	# 	'children': [{
	# 		'url': '/layout/starter',
	# 		'text': 'Starter Page',
	# 		'name': 'layoutStarter'
	# 	}, {
	# 		'url': '/layout/fixed-footer',
	# 		'text': 'Fixed Footer',
	# 		'name': 'layoutFixedFooter'
	# 	}, {
	# 		'url': '/layout/full-height',
	# 		'text': 'Full Height',
	# 		'name': 'layoutFullHeight'
	# 	}, {
	# 		'url': '/layout/full-width',
	# 		'text': 'Full Width',
	# 		'name': 'layoutFullWidth'
	# 	}, {
	# 		'url': '/layout/boxed-layout',
	# 		'text': 'Boxed Layout',
	# 		'name': 'layoutBoxedLayout'
	# 	}, {
	# 		'url': '/layout/collapsed-sidebar',
	# 		'text': 'Collapsed Sidebar',
	# 		'name': 'layoutCollapsedSidebar'
	# 	}, {
	# 		'url': '/layout/top-nav',
	# 		'text': 'Top Nav',
	# 		'name': 'layoutTopNav'
	# 	}, {
	# 		'url': '/layout/mixed-nav',
	# 		'text': 'Mixed Nav',
	# 		'name': 'layoutMixedNav'
	# 	}, {
	# 		'url': '/layout/mixed-nav-boxed-layout',
	# 		'text': 'Mixed Nav Boxed Layout',
	# 		'name': 'layoutMixedNavBoxedLayout'
	# 	}]
	# }, {
	# 	'icon': 'bi bi-collection',
	# 	'text': 'Pages',
	# 	'children': [{
	# 		'url': '/page/scrum-board',
	# 		'text': 'Scrum Board',
	# 		'name': 'pageScrumBoard'
	# 	}, {
	# 		'url': '/page/product',
	# 		'text': 'Products',
	# 		'name': 'pageProduct'
	# 	}, {
	# 		'url': '/page/product-details',
	# 		'text': 'Product Details',
	# 		'name': 'pageProductDetails'
	# 	}, {
	# 		'url': '/page/order',
	# 		'text': 'Orders',
	# 		'name': 'pageOrder'
	# 	}, {
	# 		'url': '/page/order-details',
	# 		'text': 'Order Details',
	# 		'name': 'pageOrderDetails'
	# 	}, {
	# 		'url': '/page/gallery',
	# 		'text': 'Gallery',
	# 		'name': 'pageGallery'
	# 	}, {
	# 		'url': '/page/search-results',
	# 		'text': 'Search Results',
	# 		'name': 'pageSearchResults'
	# 	}, {
	# 		'url': '/page/coming-soon',
	# 		'text': 'Coming Soon Page',
	# 		'name': 'pageComingSoon'
	# 	}, {
	# 		'url': '/page/error',
	# 		'text': 'Error Page',
	# 		'name': 'pageError'
	# 	}, {
	# 		'url': '/page/login',
	# 		'text': 'Login',
	# 		'name': 'pageLogin'
	# 	}, {
	# 		'url': '/page/register',
	# 		'text': 'Register',
	# 		'name': 'pageRegister'
	# 	}, {
	# 		'url': '/page/messenger',
	# 		'text': 'Messenger',
	# 		'name': 'pageMessenger'
	# 	}, {
	# 		'url': '/page/data-management',
	# 		'text': 'Data Management',
	# 		'name': 'pageDataManagement'
	# 	}, {
	# 		'url': '/page/file-manager',
	# 		'text': 'File Manager',
	# 		'name': 'pageFileManager'
	# 	}, {
	# 		'url': '/page/pricing',
	# 		'text': 'Pricing Page',
	# 		'name': 'pagePricing'
	# 	}]
	# }, {
	# 	'url': '/landing',
	# 	'icon': 'bi bi-diagram-3',
	# 	'text': 'Landing Page',
	# 	'name': 'landing'
	# }, {
	# 	'is_divider': 1
	# },
     
	#   {
	# 	'text': 'Users',
	# 	'is_header': 1
	# } 
    #   {
	# 	'url': '/profile',
	# 	'icon': 'bi bi-people',
	# 	'text': 'Profile',
	# 	'name': 'profile'
	# },
      
	  
	#   {
	# 	'icon': 'bi bi-people',
	# 	'text': 'Profile',
	# 	'children': [{
	# 		'url': '/profile/add',
	# 		'text': 'Profile Add',
	# 		'name': 'profileadd'
	# 	}, {
	# 		'url': '/profile/update',
	# 		'text': 'Profile Update',
	# 		'name': 'profileupdate'
	# 	}, {
	# 		'url': '/profile/delete',
	# 		'text': 'Profile Delete',
	# 		'name': 'profiledelete'
	# 	}]
	# },
    #  {
    #       'icon': 'bi bi-pen',
		
	# 	'text': 'Forms',
	# 	'children': [{
	# 		'url': '/organization-data/',
	# 		'text': 'Campus Training',
	# 		'name': 'organization-data-list'
	# 	}, {
	# 		'url': '/placement-training/',
	# 		'text': 'Placement Training',
	# 		'name': 'placement_training'
	# 	}, {
	# 		'url': '/training-data/',
	# 		'text': 'Lateral Training',
	# 		'name': 'training_data'
	# 	},{
	# 		'url': '/corporate_training/',
	# 		'text': 'Corporate Training',
	# 		'name': 'corporate_training'
	# 	}]
	# },
	  
	  
	  
	#    {
	# 	'url': '/calendar',
	# 	'icon': 'bi bi-calendar4',
	# 	'text': 'Calendar',
	# 	'name': 'calendar'
	# }, {
	# 	'url': '/settings',
	# 	'icon': 'bi bi-gear',
	# 	'text': 'Settings',
	# 	'name': 'settings'
	# }, {
	# 	'url': '/helper',
	# 	'icon': 'bi bi-gem',
	# 	'text': 'Helper',
	# 	'name': 'helper'
	# }
    ]
	
	resolved_path = resolve(request.path_info)

	current_path_name = resolved_path.url_name
	
	sidebar_menu = mark_active_link(sidebar_menu, current_path_name)

	return {'sidebar_menu': sidebar_menu}