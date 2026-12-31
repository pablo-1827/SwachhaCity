from flask import Flask, render_template, jsonify, request, session, redirect, url_for
import random
try:
    import psycopg
    import psycopg.rows
except ImportError:
    psycopg = None

import sqlite3
import os
from datetime import datetime, timedelta
import requests
import smtplib
import uuid
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'swachha-city-premium-secret-123'

# Supabase Auth Configuration
SUPABASE_URL = os.environ.get('SUPABASE_URL', '')
SUPABASE_ANON_KEY = os.environ.get('SUPABASE_ANON_KEY', '')

# Absolute path for the database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'swachhacity.db')

# Abstract API - Email Verification
ABSTRACT_API_KEY = '0a342aee94bb3277539a86a851b5287c'

# SMTP Configuration (Update these with your credentials)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "your-email@gmail.com"  # e.g., 'swachhacity@gmail.com'
SMTP_PASSWORD = "your-app-password" # Use a Gmail App Password, not regular password
SMTP_FROM = "Swachha City <your-email@gmail.com>"

# --- Translations ---
TRANSLATIONS = {
    'en': {
        'home': 'Home',
        'dashboard': 'Dashboard',
        'map': 'Live Map',
        'rewards': 'Rewards',
        'solutions': 'Solutions',
        'drives': 'Drives',
        'login': 'Login',
        'signup': 'Sign Up',
        'signout': 'Sign Out',
        'lang': 'Language',
        'hero_title': 'Clean City.',
        'hero_subtitle': 'Better Future.',
        'hero_subtext': 'Join the movement to transform Pune into a smarter, cleaner, and greener urban ecosystem.',
        'get_started': 'Get Started',
        'explore_map': 'Explore Map',
        'env_core': 'Environmental Core',
        'four_pillars': 'Four Pillars of Impact',
        'sat_intel': 'Satellite Intel',
        'sat_intel_desc': 'Access high-resolution satellite imagery overlaid with live AQI data across every Pune sector.',
        'live_tracking': 'Live Tracking',
        'live_tracking_desc': 'Monitor the progress of your reports in real-time. Transparent resolution by local authorities.',
        'aqi_monitor': 'AQI Monitor',
        'aqi_monitor_desc': 'Check the live air quality of your neighborhood. Receive alerts for high pollution levels.',
        'impact_drive': 'Impact Drive',
        'impact_drive_desc': 'Collaborate with eco-volunteers and earn Swachha Points for your community contributions.',
        'env_intel_hub': 'Environmental Intelligence Hub',
        'intel_hub_desc': "Access our high-resolution Satellite ecosystem. Monitor Live AQI, track urban heat islands, and explore Pune's environmental health from space.",
        'launch_map': 'Launch Live Satellite Map',
        'preview_data': 'Preview Live Data',
        'regional_ops': 'Regional Impact Operations',
        'citizen_intervention': 'Direct Citizen Intervention',
        'view_all_ops': 'View All Operations',
        'join_op': 'Join Operation',
        'ready_action': 'Ready to Take Action?',
        'submit_report_cta': "Submit your first report today and help us track Pune's cleanliness.",
        'submit_report_btn': 'Submit Waste Report',
        'report_waste': 'Report Waste',
        'help_pune_clean': 'Help Pune stay clean & green',
        'area_sector': 'Area (Pune Sector)',
        'detailed_address': 'Detailed Address',
        'street_placeholder': 'Street no, landmark, sector...',
        'description': 'Description',
        'desc_placeholder': 'Describe the issue...',
        'upload_evidence': 'Upload Evidence',
        'click_upload': 'Click to Upload Image',
        'submit_verified': 'Submit Verified Report',
        'urban_solutions': 'Urban Solutions',
        'master_craft': 'Master the craft of urban cleanliness. Learn how to transform waste into environmental assets for Pune\'s legacy.',
        'bio_gold': 'Bio-Gold',
        'poly_cycle': 'Poly-Cycle',
        'e_intel': 'E-Intel',
        'metal_flow': 'Metal Flow',
        'disposal_guideline': 'Disposal Guideline',
        'success_path': 'The Success Path',
        'inspect_identify': 'Inspect & Identify',
        'inspect_desc': 'Check for material symbols (PETE, HDPE, etc.). Separate wet organic waste from dry recyclables immediately.',
        'sanitize_dry': 'Sanitize & Dry',
        'sanitize_desc': 'Rinse food containers and let them air dry. Moisture/residue are reasons recyclables end up in landfills.',
        'seal_segregate': 'Seal & Segregate',
        'seal_desc': 'Deposit items into color-coded bins. Ensure hazardous items like glass or masks are sealed separately.',
        'dispatch_track': 'Dispatch & Track',
        'dispatch_desc': 'Sync with local pickup schedules. Use the app to verify that your waste reached the correct facility.',
        'citizen_dos': 'Citizen DOs',
        'citizen_donts': "Citizen DON'Ts",
        'do_item_1': 'Rinse dairy & juice packets before disposal.',
        'do_item_2': 'Compress plastic bottles & boxes to save space.',
        'do_item_3': 'Wrap sharp edges/glass in thick kraft paper.',
        'do_item_4': 'Maintain a dedicated bin for batteries & e-waste.',
        'dont_item_1': "Don't mix sanitary waste with recyclables.",
        'dont_item_2': "Don't throw liquid chemicals down common drains.",
        'dont_item_3': "Don't leave food containers unwashed inside bins.",
        'dont_item_4': "Don't mix batteries with wet/organic waste.",
        'join_circle': 'Join the Circle.',
        'sustainable_pune': 'Sustainable Pune starts with your segregation.',
        'schedule_col': 'Schedule Professional Collection',
        'join_comm_drive': 'Join a Community Drive',
        'citizen_hub': 'Citizen Hub',
        'elite_sector': 'Elite Sector 04 • Pune Central',
        'verified_id': 'Verified Identity',
        'sustainability_level': 'Sustainability Level 4',
        'impact_score': 'Impact Score',
        'impact_score_desc': 'Verified environment impact points earned through civic action.',
        'sites_cleansed': 'Sites Cleansed',
        'sites_cleansed_desc': 'Community reports successfully resolved via your coordination.',
        'local_aqi_hub': 'Local AQI Hub',
        'aqi_desc_prefix': 'Air quality index in your immediate vicinity is currently',
        'excellent': 'Excellent',
        'comm_totalizer': 'Community Totalizer',
        'live_citizen_support': 'Live Citizen Support Progress',
        'masks_provided': 'Masks Provided',
        'total_raised': 'Total Raised',
        'priority_ops': 'Priority Operations',
        'report_issue': 'Report Issue',
        'geospatial_intel': 'Geospatial waste intel',
        'comm_drives': 'Community Drives',
        'civic_mob': 'Civic mobilization',
        'redeem_coins': 'Redeem Swachh-Coins',
        'buy_mask': 'Buy us a Mask',
        'citizen_support_hub': 'Citizen Support Hub',
        'activity_log': 'Activity Log',
        'view_full_archive': 'View Full Archive',
        'zero_waste_verified': 'Zero-Waste Verified',
        'zero_waste_desc': 'Successfully segregated 2kg of organic Bio-Gold in Kothrud Sector.',
        'grid_synced': 'Grid Synced',
        'grid_synced_desc': 'Registered environmental identification in the SwachhaCity database.',
        'buy_us_mask': 'Buy Us A Mask',
        'support_frontline': 'Directly support front-line sanitation workers. Your contribution provides essential protective gear.',
        'custom_amt_inr': 'Custom Amount (INR)',
        'enter_amt_placeholder': 'Enter amount...',
        'fund_approx': 'This will fund approximately',
        'protective_masks': 'protective masks.',
        'initiate_contrib': 'Initiate Secure Contribution',
        'secure_trans': 'Secure encrypted transmission • No data stored per PRD',
        'redemption_portal': 'Redemption Portal • Sector 04',
        'eco_market': 'Eco Market',
        'popular': 'Popular',
        'compost_kit': 'Home Composting Kit',
        'compost_kit_desc': 'Turn your organic waste into bio-gold at home. Includes starter mix & aerated bin.',
        'bus_pass': 'Public Transport Pass',
        'bus_pass_desc': 'PMPML Monthly City Pass valid for all eco-electric bus routes in Pune.',
        'tree_legacy': 'Plant a Tree Legacy',
        'tree_legacy_desc': 'We plant a native tree in your name at Vetal Hill. Includes digital certificate.',
        'redeem': 'Redeem',
        'syncing_ledger': 'Syncing Ledger...',
        'immutable_ledger': 'Transactions are immutable on the SwachhaCity Ledger',
        'available_balance': 'Available Balance',
        'activity_history': 'Activity History',
        'rewards_market': 'Rewards Market',
        'convert_impact': 'Convert your environmental impact into exclusive items and sustainable experiences.',
        'current_balance': 'Current Balance',
        'organize_action': 'Organize Action',
        'drive_params_desc': 'Define the parameters for your environmental cleanup mobilization.',
        'drive_title_label': 'Drive Title',
        'banner_url': 'Banner Image URL',
        'mission_intel': 'Mission Intelligence (Description)',
        'mission_placeholder': 'Describe the goals, meeting point, and what participants should bring...',
        'date_label': 'Date',
        'time_label': 'Time',
        'max_limit': 'Max Participants',
        'target_coords': 'Target Coordinates (Map Pick)',
        'move_pin_desc': 'Move pin to select location',
        'launch_mob': 'Launch Mobilization',
        'manual_loc': 'Manually name the location (e.g., Sector 4 Entrance)',
        'op_launched_success': 'Operation Launched Successfully.',
        'sync_coord': 'Sync',
        'mission_briefing': 'Mission Briefing',
        'loc_intel': 'Location Intelligence',
        'target_site': 'Target Site',
        'mob_status': 'Mobilization Status',
        'filled_label': 'Filled',
        'joined_op': 'Joined Operation',
        'sync_join': 'Synchronize & Join',
        'agree_protocols': 'By joining, you agree to follow environmental safety protocols during the drive.',
        'id_synced': 'Identity Synced',
        'added_to_list': 'You have been successfully added to the participant list. Prepare for environmental action.',
        'understood': 'Understood',
        'cont_google': 'Continue with Google',
        'or_continue': 'OR CONTINUE WITH',
        'email_tab': 'Email',
        'mobile_tab': 'Mobile OTP',
        'user_email_label': 'Username / Email',
        'password_label': 'Password',
        'remember_me': 'Remember Me',
        'forgot_key': 'Forgot Key?',
        'phone_desc': 'Enter your registered mobile number attached to your citizenship.',
        'mobile_number': 'Mobile Number',
        'send_secure_code': 'Send Secure Code',
        'verif_sent_to': 'Verification sent to',
        'back_btn': 'Back',
        'verify_identity': 'Verify Identity',
        'resend_code': 'Resend Code',
        'verifying_msg': 'Verifying...',
        'authorized_msg': 'Authorized.',
        'sending_msg': 'Sending...',
        'verif_fail_msg': 'Verification failed. Denying access.',
        'elite_id': 'Elite Identification',
        'sync_grid_desc': 'Synchronize your identity with the SwachhaCity grid.',
        'full_name': 'Full Name',
        'unique_user': 'Unique Username',
        'mobile_no': 'Mobile No.',
        'email_addr': 'Email Address',
        'acc_type': 'Account Type',
        'citizen_role': 'Citizen',
        'impact_maker': 'Impact Maker',
        'ngo_role': 'NGO',
        'auth_hub': 'Authorized Hub',
        'verify_via': 'Verify via:',
        'mobile_sms': 'Mobile SMS',
        'email_otp': 'Email OTP',
        'grid_verif': 'Grid Verification',
        'auth_trans_desc': 'Authenticating your transmission...',
        'abort_edit': 'Abort & Edit Details',
        'master_key': 'Master Key',
        'secure_hub_desc': 'Secure your environmental intelligence hub.',
        'set_key': 'Set Password',
        'confirm_key': 'Confirm Password',
        'complete_reg': 'Complete Registration',
        'identify_full': 'Identify yourself fully.',
        'otp_sent_to_msg': 'OTP sent to your',
        'keys_not_match': 'Keys do not match.',
        'grid_access_granted': 'Grid Access Granted. Welcome, Citizen.',
        'already_have_acc': "ALREADY HAVE AN ACCOUNT?",
        'login_now': "LOGIN NOW",
        'sc_available': 'SC Available',
        'recent_trans': 'Recent Transactions',
        'sc_unit': 'SC',
        'pune_satellite': 'Pune Satellite',
        'aqi_intel': 'AQI Intelligence',
        'map_desc': 'Monitoring live atmospheric conditions across Pune sectors via high-resolution satellite imagery and IoT sensors.',
        'sat_feed_active': 'Satellite Feed: Active',
        'iot_network_live': 'IoT Network: Live',
        'who_guidelines': 'WHO AQI Guidelines',
        'back_to_dashboard': 'Back to Dashboard',
        'who_standards': 'WHO Standards',
        'aq_guidelines_2021': 'Global Air Quality Guidelines (2021)',
        'pm25_desc': 'Fine particulate matter',
        'pm10_desc': 'Coarse particulate matter',
        'o3_desc': 'Ozone (8-hour)',
        'no2_desc': 'Nitrogen Dioxide (24-h)',
        'guidelines_note': '*Guidelines represent the 24-hour mean concentrations for key pollutants as defined by the World Health Organization.',
        'status_label': 'Status',
        'realtime_stream': 'Real-time Stream',
        'org_new_drive': 'Organize New Drive',
        'upcoming_drives': 'Upcoming Drives',
        'completed': 'Completed',
        'my_participations': 'My Participations',
        'joined_label': 'Joined',
        'view_details_join': 'View Details & Join',
        'create_drive_title': 'Organize Impact Drive',
        'create_drive_subtitle': 'Mobilize citizens for a cleaner Pune',
        'drive_name': 'Drive Name',
        'ngo_name_field': 'NGO Name',
        'target_sector': 'Target Sector',
        'meeting_point': 'Meeting Point',
        'drive_date': 'Drive Date',
        'participant_limit': 'Participant Limit',
        'drive_image_url': 'Drive Image URL',
        'initiate_mission': 'Initiate Mission',
        'operation_briefing': 'Operation Briefing',
        'participants_enrolled': 'Participants Enrolled',
        'meeting_hq': 'Meeting HQ',
        'target_sector_label': 'Target Sector',
        'comm_ngo': 'Community NGO',
        'mission_brief': 'Mission Brief',
        'recon_data': 'Reconnaissance Data',
        'join_mission': 'Join Mission',
        'mission_full': 'Mission Full',
        'login_to_join': 'Login to Join Mission',
        'welcome_back': 'Welcome Back',
        'eco_desc': 'Access your eco-dashboard',
        'authenticate': 'Authenticate',
        'dont_have_acc': "Don't have an account?",
        'register_now': 'Register Now',
        'already_have_acc': 'Already have an account?',
        'login_now': 'Login now',
        'master': 'Master',
        'key': 'Key',
        'set_password': 'Set Password',
        'confirm_key': 'Confirm Key',
        'secure_hub': 'Secure your environmental intelligence hub.',
        'complete_registration': 'Activate Account',
        'systems_operational': 'SYSTEMS OPERATIONAL',
        'directives': 'Our Directives',
        'integrity': 'Integrity',
        'communications': 'Communications',
        'aqi_improvement': 'AQI Improvement',
        'zero_waste_ops': 'Zero-Waste Operations',
        'comm_action': 'Community Action',
        'agent_sign_in': 'Agent Sign In',
        'privacy_protocol': 'Privacy Protocol',
        'terms_service': 'Terms of Service',
        'data_transparency': 'Data Transparency',
        'civic_intel': 'Civic Intel',
        'intel_desc': 'Every report is a point of verified environmental action.',
        'transmitting': 'TRANSMITTING...',
        'transmit_intel': 'Transmit Intel',
        'cat_label': '1. Category',
        'area_label': '2. Area (Pune Sector)',
        'addr_label': '3. Detailed Address',
        'desc_label': '4. Intelligence Description',
        'proof_label': '5. Photo/Video Proof',
        'waste_acc': 'Waste Accumulation',
        'req_cleanup': 'Request Community Cleanup',
        'air_viol': 'Air Quality Violation',
        'water_dis': 'Industrial Water Discharge',
        'plastic_viol': 'Single-Use Plastic Violation',
        'pune_sectors': 'Pune Sectors',
        'pune_west': 'Pune West',
        'pune_east': 'Pune East',
        'pune_south': 'Pune South',
        'pcmc': 'PCMC (Pimpri-Chinchwad)',
        'organize': 'Organize',
        'feedback_support': 'Feedback & Support',
        'bug_report': 'Bug Report',
        'feature_suggestion': 'Feature Suggestion',
        'general_praise': 'General Praise',
        'other_feedback': 'Other',
        'feedback_placeholder': 'How can we make Pune cleaner?',
        'submit_feedback': 'Submit Feedback',
        'thank_you_feedback': 'Thank you! Your feedback helps us build a cleaner city.',
        'back_to_settings': 'Back to Settings'
    },
    'hi': {
        'home': 'होम',
        'dashboard': 'डैशबोर्ड',
        'map': 'लाइव मैप',
        'rewards': 'पुरस्कार',
        'solutions': 'समाधान',
        'drives': 'मोहीम',
        'login': 'लॉगिन',
        'signup': 'साइन अप',
        'signout': 'साइन आउट',
        'lang': 'भाषा',
        'hero_title': 'स्वच्छ शहर।',
        'hero_subtitle': 'बेहतर भविष्य।',
        'hero_subtext': 'पुणे को एक स्मार्ट, स्वच्छ और हरित शहरी पारिस्थितिकी तंत्र में बदलने के आंदोलन में शामिल हों।',
        'get_started': 'शुरू करें',
        'explore_map': 'नक्शा देखें',
        'env_core': 'पर्यावरण कोर',
        'four_pillars': 'प्रभाव के चार स्तंभ',
        'sat_intel': 'सैटेलाइट इंटेल',
        'sat_intel_desc': 'प्रत्येक पुणे सेक्टर में लाइव एक्यूआई डेटा के साथ हाई-रिजॉल्यूशन सैटेलाइट इमेजरी एक्सेस करें।',
        'live_tracking': 'लाइव ट्रैकिंग',
        'live_tracking_desc': 'वास्तविक समय में अपनी रिपोर्ट की प्रगति की निगरानी करें। स्थानीय अधिकारियों द्वारा पारदर्शी समाधान।',
        'aqi_monitor': 'एक्यूआई मॉनिटर',
        'aqi_monitor_desc': 'अपने पड़ोस की लाइव हवा की गुणवत्ता की जांच करें। उच्च प्रदूषण स्तर के लिए अलर्ट प्राप्त करें।',
        'impact_drive': 'प्रभाव अभियान',
        'impact_drive_desc': 'इको-स्वयंसेवकों के साथ सहयोग करें और अपने सामुदायिक योगदान के लिए स्वच्छ अंक अर्जित करें।',
        'env_intel_hub': 'पर्यावरण इंटेलिजेंस हब',
        'intel_hub_desc': "हमारे हाई-रिजॉल्यूशन सैटेलाइट इकोसिस्टम तक पहुँचें। लाइव एक्यूआई की निगरानी करें और अंतरिक्ष से पुणे के स्वास्थ्य का पता लगाएं।",
        'launch_map': 'लाइव सैटेलाइट मैप लॉन्च करें',
        'preview_data': 'लाइव डेटा पूर्वावलोकन',
        'regional_ops': 'क्षेत्रीय प्रभाव संचालन',
        'citizen_intervention': 'प्रत्यक्ष नागरिक हस्तक्षेप',
        'view_all_ops': 'सभी संचालन देखें',
        'join_op': 'अभियान में शामिल हों',
        'ready_action': 'कार्रवाई के लिए तैयार हैं?',
        'submit_report_cta': "आज ही अपनी पहली रिपोर्ट सबमिट करें और पुणे की स्वच्छता को ट्रैक करने में हमारी मदद करें।",
        'submit_report_btn': 'अपशिष्ट रिपोर्ट सबमिट करें',
        'report_waste': 'कचरे की रिपोर्ट करें',
        'help_pune_clean': 'पुणे को स्वच्छ और हरा-भरा रखने में मदद करें',
        'area_sector': 'क्षेत्र (पुणे सेक्टर)',
        'detailed_address': 'विस्तृत पता',
        'street_placeholder': 'सड़क संख्या, मील का पत्थर, सेक्टर...',
        'description': 'विवरण',
        'desc_placeholder': 'समस्या का वर्णन करें...',
        'upload_evidence': 'सबूत अपलोड करें',
        'click_upload': 'चित्र अपलोड करने के लिए क्लिक करें',
        'submit_verified': 'सत्यापित रिपोर्ट सबमिट करें',
        'urban_solutions': 'शहरी समाधान',
        'master_craft': 'शहरी स्वच्छता की कला में महारत हासिल करें। जानें कि पुणे की विरासत के लिए कचरे को पर्यावरणीय संपत्ति में कैसे बदला जाए।',
        'bio_gold': 'बायो-गोल्ड',
        'poly_cycle': 'पॉली-साइकिल',
        'e_intel': 'ई-इंटेल',
        'metal_flow': 'मेटल फ्लो',
        'disposal_guideline': 'निपटान दिशानिर्देश',
        'success_path': 'सफलता का मार्ग',
        'inspect_identify': 'निरीक्षण और पहचान करें',
        'inspect_desc': 'सामग्री प्रतीकों (PETE, HDPE, आदि) की जाँच करें। गीले कचरे को सूखे कचरे से तुरंत अलग करें।',
        'sanitize_dry': 'स्वच्छ और सुखाएं',
        'sanitize_desc': 'खाद्य कंटेनरों को धो लें और उन्हें हवा में सूखने दें। नमी/अवशेष लैंडफिल में जाने के मुख्य कारण हैं।',
        'seal_segregate': 'सील और अलग करें',
        'seal_desc': 'रंग-कोडित डिब्बों में आइटम जमा करें। सुनिश्चित करें कि कांच या मास्क जैसे खतरनाक सामान अलग से सील किए गए हैं।',
        'dispatch_track': 'भेजें और ट्रैक करें',
        'dispatch_desc': 'स्थानीय पिकअप शेड्यूल के साथ सिंक करें। यह सत्यापित करने के लिए ऐप का उपयोग करें कि आपका कचरा सही सुविधा तक पहुँचा है।',
        'citizen_dos': 'नागरिक क्या करें',
        'citizen_donts': "नागरिक क्या न करें",
        'do_item_1': 'निपटान से पहले डेयरी और जूस के पैकेट धो लें।',
        'do_item_2': 'जगह बचाने के लिए प्लास्टिक की बोतलों और बक्सों को दबाएं।',
        'do_item_3': 'नुकीले किनारों/कांच को मोटे क्राफ्ट पेपर में लपेटें।',
        'do_item_4': 'बैटरी और ई-कचरे के लिए एक समर्पित बिन बनाए रखें।',
        'dont_item_1': 'सेनेटरी कचरे को रिसाइकिल योग्य कचरे के साथ न मिलाएं।',
        'dont_item_2': 'सामान्य नालियों में तरल रसायन न फेंकें।',
        'dont_item_3': 'डिब्बों के अंदर बिना धुले भोजन के डिब्बे न छोड़ें।',
        'dont_item_4': 'गीले/ऑर्गेनिक कचरे के साथ बैटरी न मिलाएं।',
        'join_circle': 'मंडली में शामिल हों।',
        'sustainable_pune': 'सतत पुणे आपके अलगाव से शुरू होता है।',
        'schedule_col': 'पेशेवर संग्रह निर्धारित करें',
        'join_comm_drive': 'सामुदायिक अभियान में शामिल हों',
        'citizen_hub': 'नागरिक हब',
        'elite_sector': 'एलीट सेक्टर 04 • पुणे सेंट्रल',
        'verified_id': 'सत्यापित पहचान',
        'sustainability_level': 'स्थिरता स्तर 4',
        'impact_score': 'प्रभाव स्कोर',
        'impact_score_desc': 'नागरिक कार्रवाई के माध्यम से अर्जित सत्यापित पर्यावरण प्रभाव अंक।',
        'sites_cleansed': 'साफ की गई साइटें',
        'sites_cleansed_desc': 'आपके समन्वय के माध्यम से सामुदायिक रिपोर्ट सफलतापूर्वक हल की गई।',
        'local_aqi_hub': 'स्थानीय एक्यूआई हब',
        'aqi_desc_prefix': 'आपके तत्काल आसपास की हवा की गुणवत्ता वर्तमान में',
        'excellent': 'उत्कृष्ट',
        'comm_totalizer': 'सामुदायिक टोटललाइज़र',
        'live_citizen_support': 'लाइव नागरिक सहायता प्रगति',
        'masks_provided': 'दिए गए मास्क',
        'total_raised': 'कुल जुटाया गया',
        'priority_ops': 'प्राथमिकता संचालन',
        'report_issue': 'समस्या की रिपोर्ट करें',
        'geospatial_intel': 'भू-स्थानिक कचरा इंटेल',
        'comm_drives': 'सामुदायिक अभियान',
        'civic_mob': 'नागरिक लामबंदी',
        'redeem_coins': 'स्वच्छ-सिक्के भुनाएं',
        'buy_mask': 'हमें मास्क खरीदें',
        'citizen_support_hub': 'नागरिक सहायता हब',
        'activity_log': 'गतिविधि लॉग',
        'view_full_archive': 'पूरा संग्रह देखें',
        'buy_us_mask': 'हमें एक मास्क खरीदें',
        'support_frontline': 'सीधे अग्रिम पंक्ति के स्वच्छता कार्यकर्ताओं का समर्थन करें। आपका योगदान आवश्यक सुरक्षा उपकरण प्रदान करता।',
        'custom_amt_inr': 'कस्टम राशि (INR)',
        'enter_amt_placeholder': 'राशि दर्ज करें...',
        'fund_approx': 'यह लगभग इतने फंड देगा',
        'protective_masks': 'सुरक्षात्मक मास्क।',
        'initiate_contrib': 'सुरक्षित योगदान शुरू करें',
        'secure_trans': 'सुरक्षित एन्क्रिप्टेड ट्रांसमिशन • पीआरडी के अनुसार कोई डेटा संग्रहीत नहीं',
        'rewards_market': 'पुरस्कार बाजार',
        'convert_impact': 'अपने पर्यावरणीय प्रभाव को विशेष वस्तुओं और अनुभवों में बदलें।',
        'current_balance': 'वर्तमान संतुलन',
        'sc_available': 'एसटी उपलब्ध',
        'recent_trans': 'हाल के लेन-देन',
        'sc_unit': 'एसटी',
        'pune_satellite': 'पुणे सैटेलाइट',
        'aqi_intel': 'एक्यूआई इंटेलिजेंस',
        'map_desc': 'हाई-रिजॉल्यूशन सैटेलाइट इमेजरी और IoT सेंसर के माध्यम से पुणे सेक्टरों में लाइव वायुमंडलीय स्थितियों की निगरानी।',
        'sat_feed_active': 'सैटेलाइट फीड: सक्रिय',
        'iot_network_live': 'IoT नेटवर्क: लाइव',
        'who_guidelines': 'WHO एक्यूआई दिशानिर्देश',
        'back_to_dashboard': 'डैशबोर्ड पर वापस जाएं',
        'who_standards': 'WHO मानक',
        'aq_guidelines_2021': 'वैश्विक वायु गुणवत्ता दिशानिर्देश (2021)',
        'pm25_desc': 'महीन कण पदार्थ',
        'pm10_desc': 'मोटे कण पदार्थ',
        'o3_desc': 'ओजोन (8 घंटे)',
        'no2_desc': 'नाइट्रोजन डाइऑक्साइड (24-घंटे)',
        'guidelines_note': '*दिशानिर्देश विश्व स्वास्थ्य संगठन द्वारा परिभाषित प्रदूषकों के लिए 24 घंटे की औसत सांद्रता का प्रतिनिधित्व करते हैं।',
        'status_label': 'स्थिति',
        'realtime_stream': 'वास्तविक समय स्ट्रीम',
        'org_new_drive': 'नया अभियान आयोजित करें',
        'upcoming_drives': 'आगामी अभियान',
        'completed': 'पूरा हुआ',
        'my_participations': 'मेरी भागीदारी',
        'joined_label': 'शामिल हुए',
        'view_details_join': 'विवरण देखें और शामिल हों',
        'create_drive_title': 'प्रभाव अभियान आयोजित करें',
        'create_drive_subtitle': 'स्वच्छ पुणे के लिए नागरिकों को लामबंद करें',
        'drive_name': 'अभियान का नाम',
        'ngo_name_field': 'एनजीओ का नाम',
        'target_sector': 'लक्ष्य क्षेत्र',
        'meeting_point': 'मिलने का स्थान',
        'drive_date': 'अभियान की तिथि',
        'participant_limit': 'प्रतिभागी सीमा',
        'drive_image_url': 'अभियान छवि URL',
        'initiate_mission': 'मिशन शुरू करें',
        'operation_briefing': 'ऑपरेशन ब्रीफिंग',
        'participants_enrolled': 'प्रतिभागी नामांकित',
        'meeting_hq': 'मुख्यालय मिलन',
        'target_sector_label': 'लक्ष्य क्षेत्र',
        'comm_ngo': 'सामुदायिक एनजीओ',
        'mission_brief': 'मिशन संक्षिप्त',
        'recon_data': 'टोही डेटा',
        'join_mission': 'मिशन में शामिल हों',
        'mission_full': 'मिशन पूर्ण',
        'login_to_join': 'मिशन में शामिल होने के लिए लॉगिन करें',
        'welcome_back': 'स्वागत है',
        'eco_desc': 'अपने डैशबोर्ड तक पहुँचें',
        'authenticate': 'प्रमाणित करें',
        'dont_have_acc': "खाता नहीं है?",
        'register_now': 'अभी पंजीकरण करें',
        'already_have_acc': 'क्या आपके पास पहले से खाता है?',
        'login_now': 'अभी लॉगिन करें',
        'master': 'मास्टर',
        'key': 'कुंजी',
        'set_password': 'पासवर्ड सेट करें',
        'confirm_key': 'कुंजी की पुष्टि करें',
        'secure_hub': 'अपने पर्यावरणीय इंटेलिजेंस हब को सुरक्षित करें।',
        'complete_registration': 'खाता सक्रिय करें',
        'systems_operational': 'सिस्टम क्रियाशील',
        'directives': 'हमारे निर्देश',
        'integrity': 'अखंडता',
        'communications': 'संचार',
        'aqi_improvement': 'एक्यूआई सुधार',
        'zero_waste_ops': 'शून्य-अपशिष्ट संचालन',
        'comm_action': 'सामुदायिक कार्रवाई',
        'agent_sign_in': 'एजेंट साइन इन',
        'privacy_protocol': 'गोपनीयता प्रोटोकॉल',
        'terms_service': 'सेवा की शर्तें',
        'data_transparency': 'डेटा पारदर्शिता',
        'civic_intel': 'नागरिक इंटेल',
        'intel_desc': 'प्रत्येक रिपोर्ट सत्यापित पर्यावरणीय कार्रवाई का एक बिंदु है।',
        'transmitting': 'प्रसारित हो रहा है...',
        'transmit_intel': 'इंटेल प्रसारित करें',
        'cat_label': '1. श्रेणी',
        'area_label': '2. क्षेत्र (पुणे सेक्टर)',
        'addr_label': '3. विस्तृत पता',
        'desc_label': '4. इंटेलिजेंस विवरण',
        'proof_label': '5. फोटो/वीडियो प्रमाण',
        'waste_acc': 'कचरा संचय',
        'req_cleanup': 'सामुदायिक सफाई का अनुरोध करें',
        'air_viol': 'वायु गुणवत्ता उल्लंघन',
        'water_dis': 'औद्योगिक जल निर्वहन',
        'plastic_viol': 'एकल-उपयोग प्लास्टिक उल्लंघन',
        'pune_sectors': 'पुणे सेक्टर',
        'pune_west': 'पुणे पश्चिम',
        'pune_east': 'पुणे पूर्व',
        'pune_south': 'पुणे दक्षिण',
        'pcmc': 'पिंपरी-चिंचवड़ (PCMC)',
        'organize': 'संगठित करें',
        'feedback_support': 'प्रतिक्रिया और सहायता',
        'bug_report': 'बग रिपोर्ट',
        'feature_suggestion': 'सुविधा सुझाव',
        'general_praise': 'सामान्य प्रशंसा',
        'other_feedback': 'अन्य',
        'feedback_placeholder': 'हम पुणे को और अधिक स्वच्छ कैसे बना सकते हैं?',
        'submit_feedback': 'प्रतिक्रिया भेजें',
        'thank_you_feedback': 'धन्यवाद! आपकी प्रतिक्रिया हमें एक स्वच्छ शहर बनाने में मदद करती है।',
        'back_to_settings': 'सेटिंग्स पर वापस जाएं'
    },
    'mr': {
        'home': 'होम',
        'dashboard': 'डॅशबोर्ड',
        'map': 'थेट नकाशा',
        'rewards': 'बक्षिसे',
        'solutions': 'उपाय',
        'drives': 'मोहीम',
        'login': 'लॉगिन',
        'signup': 'साइन अप',
        'signout': 'साइन आउट',
        'lang': 'भाषा',
        'hero_title': 'स्वच्छ शहर।',
        'hero_subtitle': 'उत्तम भविष्य।',
        'hero_subtext': 'पुण्याला स्मार्ट, स्वच्छ आणि हरित शहरी परिसंस्थेत बदलण्याच्या चळवळीत सहभागी व्हा.',
        'get_started': 'सुरू करा',
        'explore_map': 'नकाशा पहा',
        'env_core': 'पर्यावरण गाभा',
        'four_pillars': 'प्रभावाचे चार स्तंभ',
        'sat_intel': 'सॅटेलाइट इंटेल',
        'sat_intel_desc': 'पुण्यातील प्रत्येक सेक्टरमधील थेट एक्यूआई डेटासह हाय-रिझोल्यूशन सॅटेलाइट इमेजरी पहा.',
        'live_tracking': 'थेट मागोवा',
        'live_tracking_desc': 'तुमच्या अहवालाच्या प्रगतीचे रिअल-टाइममध्ये निरीक्षण करा. स्थानिक प्राधिकरणांद्वारे पारदर्शक निराकरण.',
        'aqi_monitor': 'एक्यूआई मॉनिटर',
        'aqi_monitor_desc': 'तुमच्या परिसरातील हवेच्या गुणवत्तेची तपासणी करा. उच्च प्रदूषण पातळीसाठी सूचना मिळवा.',
        'impact_drive': 'प्रभाव मोहीम',
        'impact_drive_desc': 'इको-स्वयंसेवकांशी सहयोग करा आणि तुमच्या सामुदायिक योगदानासाठी स्वच्छ पॉइंट्स मिळवा.',
        'env_intel_hub': 'पर्यावरण इंटेलिजेंस हब',
        'intel_hub_desc': "आमच्या हाय-रिझोल्यूशन सॅटेलाइट इकोसिस्टममध्ये प्रवेश करा. थेट एक्यूआईचे निरीक्षण करा आणि अवकाशातून पुण्याच्या आरोग्याचा शोध घ्या.",
        'launch_map': 'थेट सॅटेलाइट नकाशा लाँच करा',
        'preview_data': 'थेट डेटा पूर्वावलोकन',
        'regional_ops': 'प्रादेशिक प्रभाव ऑपरेशन्स',
        'citizen_intervention': 'प्रत्यक्ष नागरिक हस्तक्षेप',
        'view_all_ops': 'सर्व ऑपरेशन्स पहा',
        'join_op': 'मोहिमेत सहभागी व्हा',
        'ready_action': 'कृतीसाठी तयार आहात का?',
        'submit_report_cta': "आजच तुमचा पहिला अहवाल सबमिट करा आणि पुण्याची स्वच्छता राखण्यात आम्हाला मदत करा.",
        'submit_report_btn': 'कचरा अहवाल सबमिट करा',
        'report_waste': 'कचऱ्याची तक्रार करा',
        'help_pune_clean': 'पुणे स्वच्छ आणि हरित ठेवण्यास मदत करा',
        'area_sector': 'क्षेत्र (पुणे सेक्टर)',
        'detailed_address': 'तपशीलवार पत्ता',
        'street_placeholder': 'रस्ता क्र, महत्त्वाची खूण, सेक्टर...',
        'description': 'वर्णन',
        'desc_placeholder': 'समस्येचे वर्णन करा...',
        'upload_evidence': 'पुरावा अपलोड करा',
        'click_upload': 'फोटो अपलोड करण्यासाठी क्लिक करा',
        'submit_verified': 'सत्यापित अहवाल सबमिट करा',
        'urban_solutions': 'शहरी उपाय',
        'master_craft': 'शहरी स्वच्छतेच्या कलेत प्रभुत्व मिळवा. पुण्याच्या वारशासाठी कचऱ्याचे पर्यावरणीय मालमत्तेत रूपांतर कसे करायचे ते शिका.',
        'bio_gold': 'बायो-गोल्ड',
        'poly_cycle': 'पॉली-सायकल',
        'e_intel': 'ई-इंटेल',
        'metal_flow': 'मेटल फ्लो',
        'disposal_guideline': 'विल्हेवाट मार्गदर्शक तत्त्वे',
        'success_path': 'यशस्वी मार्ग',
        'inspect_identify': 'निरीक्षण आणि ओळख करा',
        'inspect_desc': 'साहित्य चिन्हे (PETE, HDPE, इ.) तपासा. ओला कचरा सुक्या कचऱ्यापासून त्वरित वेगळा करा.',
        'sanitize_dry': 'स्वच्छ आणि सुकवा',
        'sanitize_desc': 'खाद्यपदार्थांचे डबे धुवा आणि हवेत सुकू द्या. ओलावा/अवशेष कचरा डेपोत जाण्याचे मुख्य कारण आहेत.',
        'seal_segregate': 'सील आणि वेगळे करा',
        'seal_desc': 'रंग-कोड केलेल्या डब्यांमध्ये वस्तू टाका. काच किंवा मास्क यांसारख्या घातक वस्तू स्वतंत्रपणे सील केल्या आहेत याची खात्री करा.',
        'dispatch_track': 'पाठवा आणि ट्रॅक करा',
        'dispatch_desc': 'स्थानिक पिकअप शेड्यूलशी जुळवून घ्या. तुमचा कचरा योग्य सुविधेत पोहोचला आहे हे तपासण्यासाठी अ‍ॅप वापरा.',
        'citizen_dos': 'नागरिकांनी काय करावे',
        'citizen_donts': "नागरिकांनी काय करू नये",
        'do_item_1': 'विल्हेवाट लावण्यापूर्वी दुग्धजन्य पदार्थ आणि ज्यूसची पाकिटे धुवून घ्या.',
        'do_item_2': 'जागा वाचवण्यासाठी प्लास्टिकच्या बाटल्या आणि बॉक्स दाबून ठेवा.',
        'do_item_3': 'तीक्ष्ण कडा/काच जाड क्राफ्ट पेपरमध्ये गुंडाळून ठेवा.',
        'do_item_4': 'बॅटरी आणि ई-कचऱ्यासाठी स्वतंत्र कचरापेटी ठेवा.',
        'dont_item_1': 'सॅनिटरी कचरा रिसायकल करण्यायोग्य कचऱ्यात मिसळू नका.',
        'dont_item_2': 'सामान्य गटारात द्रव रसायने टाकू नका.',
        'dont_item_3': 'कचरापेटीत न धुवलेले खाण्याचे डबे सोडू नका.',
        'dont_item_4': 'ओल्या/सेंद्रिय कचऱ्यात बॅटरी मिसळू नका.',
        'join_circle': 'मंडळात सामील व्हा.',
        'sustainable_pune': 'शाश्वत पुणे तुमच्या विलगिकरणापासून सुरू होते.',
        'schedule_col': 'व्यावसायिक संकलन शेड्यूल करा',
        'join_comm_drive': 'सामुदायिक मोहिमेत सामील व्हा',
        'citizen_hub': 'नागरिक हब',
        'elite_sector': 'एलीट सेक्टर ०४ • पुणे सेंट्रल',
        'verified_id': 'सत्यापित ओळख',
        'sustainability_level': 'शाश्वतता पातळी ४',
        'impact_score': 'प्रभाव स्कोअर',
        'impact_score_desc': 'नागरिक कृतीद्वारे मिळवलेले सत्यापित पर्यावरण प्रभाव पॉइंट्स.',
        'sites_cleansed': 'स्वच्छ केलेल्या जागा',
        'sites_cleansed_desc': 'तुमच्या समन्वयाद्वारे यशस्वीरित्या सोडवलेले सामुदायिक अहवाल.',
        'local_aqi_hub': 'स्थानिक एक्यूआई हब',
        'aqi_desc_prefix': 'तुमच्या परिसरातील हवेची गुणवत्ता सध्या',
        'excellent': 'उत्कृष्ट',
        'comm_totalizer': 'सामुदायिक टोटललायझर',
        'live_citizen_support': 'थेट नागरिक मदत प्रगती',
        'masks_provided': 'पुरवलेले मास्क',
        'total_raised': 'एकूण निधी',
        'priority_ops': 'प्राधान्य ऑपरेशन्स',
        'report_issue': 'समस्येची तक्रार करा',
        'geospatial_intel': 'भू-स्थानिक कचरा इंटेल',
        'comm_drives': 'सामुदायिक मोहीम',
        'civic_mob': 'नागरिक एकत्रिकरण',
        'redeem_coins': 'स्वच्छ-कॉइन्स रिडीम करा',
        'buy_mask': 'आम्हाला मास्क खरेदी करा',
        'citizen_support_hub': 'नागरिक मदत हब',
        'activity_log': 'कृती नोंद',
        'view_full_archive': 'पूर्ण संग्रहण पहा',
        'zero_waste_verified': 'शून्य-कचरा सत्यापित',
        'zero_waste_desc': 'कोथरुड सेक्टरमध्ये २ किलो सेंद्रिय बायो-गोल्ड यशस्वीरित्या वेगळे केले.',
        'grid_synced': 'ग्रीड सिंक झाले',
        'grid_synced_desc': 'स्वच्छसिटी डेटाबेसमध्ये पर्यावरणीय ओळख नोंदणीकृत केली.',
        'buy_us_mask': 'आम्हाला मास्क खरेदी करा',
        'support_frontline': 'थेट स्वच्छता कर्मचाऱ्यांना मदत करा. तुमचे योगदान आवश्यक संरक्षणात्मक साधने पुरवते.',
        'custom_amt_inr': 'सानुकूल रक्कम (INR)',
        'enter_amt_placeholder': 'रक्कम टाका...',
        'fund_approx': 'यामधून साधारणपणे इतकी मदत होईल',
        'protective_masks': 'संरक्षणात्मक मास्क.',
        'initiate_contrib': 'सुरक्षित योगदान सुरू करा',
        'secure_trans': 'सुरक्षित एनक्रिप्टेड ट्रान्समिशन • PRD नुसार कोणताही डेटा साठवला जात नाही',
        'redemption_portal': 'रिडेम्पशन पोर्टल • सेक्टर ०४',
        'eco_market': 'इको मार्केट',
        'popular': 'लोकप्रिय',
        'compost_kit': 'होम कंपोस्टिंग किट',
        'compost_kit_desc': 'तुमच्या सेंद्रिय कचऱ्याचे घरी बायो-गोल्डमध्ये रूपांतर करा. स्टार्टर मिक्स आणि डबा समाविष्ट आहे.',
        'bus_pass': 'सार्वजनिक वाहतूक पास',
        'bus_pass_desc': 'पुण्यातील सर्व इको-इलेक्ट्रिक बस मार्गांसाठी वैध PMPML मासिक सिटी पास.',
        'tree_legacy': 'वृक्षारोपण वारसा',
        'tree_legacy_desc': 'आम्ही वेताळ टेकडीवर तुमच्या नावाने एक देशी झाड लावतो. डिजिटल प्रमाणपत्र समाविष्ट आहे.',
        'redeem': 'रिडीम करा',
        'syncing_ledger': 'लेजर सिंक होत आहे...',
        'immutable_ledger': 'स्वच्छसिटी लेजरवर व्यवहार अपरिवर्तनीय आहेत',
        'available_balance': 'उपलब्ध शिल्लक',
        'activity_history': 'कृती इतिहास',
        'rewards_market': 'रिवॉर्ड्स मार्केट',
        'convert_impact': 'तुमचा पर्यावरणीय प्रभाव विशेष वस्तू आणि अनुभवांमध्ये बदला.',
        'current_balance': 'सध्याची शिल्लक',
        'organize_action': 'कार्य आयोजित करा',
        'drive_params_desc': 'तुमच्या पर्यावरणीय स्वच्छता एकत्रिकरणासाठी पॅरामीटर्स परिभाषित करा.',
        'drive_title_label': 'मोहिमेचे नाव',
        'banner_url': 'बॅनर इमेज URL',
        'mission_intel': 'मिशन इंटेलिजन्स (वर्णन)',
        'mission_placeholder': 'ध्येय, भेटण्याचे ठिकाण आणि सहभागींनी काय आणावे याचे वर्णन करा...',
        'date_label': 'तारीख',
        'time_label': 'वेळ',
        'max_limit': 'सहभागी मर्यादा',
        'target_coords': 'लक्ष्य निर्देशांक (नकाशा निवड)',
        'move_pin_desc': 'स्थान निवडण्यासाठी पिन हलवा',
        'launch_mob': 'एकत्रीकरण लाँच करा',
        'manual_loc': 'ठिकाणाला मॅन्युअली नाव द्या (उदा. सेक्टर ४ प्रवेशद्वार)',
        'op_launched_success': 'ऑपरेशन यशस्वीरित्या लाँच झाले.',
        'sync_coord': 'सिंक',
        'mission_briefing': 'मिशन ब्रिफिंग',
        'loc_intel': 'स्थान इंटेलिजन्स',
        'target_site': 'लक्ष्य ठिकाण',
        'mob_status': 'एकत्रीकरण स्थिती',
        'filled_label': 'भरले',
        'joined_op': 'मोहिमेमध्य सहभागी झाले',
        'sync_join': 'सिंक आणि सहभागी व्हा',
        'agree_protocols': 'सहभागी होऊन, तुम्ही मोहिमेदरम्यान पर्यावरणीय सुरक्षा नियमांचे पालन करण्यास सहमत आहात.',
        'id_synced': 'ओळख सिंक झाली',
        'added_to_list': 'तुम्हाला सहभागींच्या यादीत यशस्वीरित्या जोडले गेले आहे. पर्यावरणीय कृतीसाठी तयार रहा.',
        'understood': 'समजले',
        'cont_google': 'गूगलसह सुरू ठेवा',
        'or_continue': 'किंवा याद्वारे सुरू ठेवा',
        'email_tab': 'ईमेल',
        'mobile_tab': 'मोबाईल ओटीपी',
        'user_email_label': 'युजरनेम / ईमेल',
        'password_label': 'पासवर्ड',
        'remember_me': 'लक्षात ठेवा',
        'forgot_key': 'किल्ली विसरलात?',
        'phone_desc': 'तुमच्या नागरिकत्वाशी जोडलेला नोंदणीकृत मोबाईल नंबर टाका.',
        'mobile_number': 'मोबाईल नंबर',
        'send_secure_code': 'सुरक्षित कोड पाठवा',
        'verif_sent_to': 'सत्यापन पाठवले',
        'back_btn': 'मागे',
        'verify_identity': 'ओळख सत्यापित करा',
        'resend_code': 'कोड पुन्हा पाठवा',
        'verifying_msg': 'सत्यापित करत आहे...',
        'authorized_msg': 'अधिकृत.',
        'sending_msg': 'पाठवत आहे...',
        'verif_fail_msg': 'सत्यापन अयशस्वी. प्रवेश नाकारला.',
        'elite_id': 'अभिजात वर्ग ओळख',
        'sync_grid_desc': 'स्वच्छसिटी ग्रिडसह तुमची ओळख सिंक करा.',
        'full_name': 'पूर्ण नाव',
        'unique_user': 'विशिष्ट युजरनेम',
        'mobile_no': 'मोबाईल नंबर',
        'email_addr': 'ईमेल पत्ता',
        'acc_type': 'खात्याचा प्रकार',
        'citizen_role': 'नागरिक',
        'impact_maker': 'प्रभाव निर्माता',
        'ngo_role': 'एनजीओ',
        'auth_hub': 'अधिकृत हब',
        'verify_via': 'याद्वारे सत्यापित करा:',
        'mobile_sms': 'मोबाईल एसएमएस',
        'email_otp': 'ईमेल ओटीपी',
        'grid_verif': 'ग्रिड सत्यापन',
        'auth_trans_desc': 'तुमचे ट्रान्समिशन प्रमाणित करत आहे...',
        'abort_edit': 'रद्द करा आणि तपशील संपादित करा',
        'master_key': 'मास्टर की',
        'secure_hub_desc': 'तुमचे पर्यावरणीय इंटेलिजन्स हब सुरक्षित करा.',
        'set_key': 'पासवर्ड सेट करा',
        'confirm_key': 'पासवर्डची पुष्टी करा',
        'complete_reg': 'नोंदणी पूर्ण करा',
        'identify_full': 'स्वतःची पूर्ण ओळख करून द्या.',
        'otp_sent_to_msg': 'ओटीपी तुमच्याकडे पाठवला ',
        'keys_not_match': 'की जुळत नाहीत.',
        'grid_access_granted': 'ग्रिड प्रवेश मंजूर. स्वागत आहे, नागरिक.',
        'already_have_acc': "तुमच्याकडे आधीच खाते आहे का?",
        'login_now': "आताच लॉगिन करा",
        'sc_available': 'एससी उपलब्ध',
        'recent_trans': 'अलीकडील व्यवहार',
        'sc_unit': 'एससी',
        'pune_satellite': 'पुणे सॅटेलाइट',
        'aqi_intel': 'एक्यूआई इंटेलिजन्स',
        'map_desc': 'हाय-रिझोल्यूशन सॅटेलाइट इमेजरी आणि IoT सेन्सरद्वारे पुण्यातील सेक्टरमधील थेट वातावरणीय स्थितीचे निरीक्षण.',
        'sat_feed_active': 'सॅटेलाइट फीड: सक्रिय',
        'iot_network_live': 'IoT नेटवर्क: थेट',
        'who_guidelines': 'WHO एक्यूआई मार्गदर्शक तत्त्वे',
        'back_to_dashboard': 'डॅशबोर्डवर परत जा',
        'who_standards': 'WHO मानके',
        'aq_guidelines_2021': 'जागतिक हवा गुणवत्ता मार्गदर्शक तत्त्वे (२०२१)',
        'pm25_desc': 'सूक्ष्म कण पदार्थ',
        'pm10_desc': 'जाड कण पदार्थ',
        'o3_desc': 'ओझोन (८-तास)',
        'no2_desc': 'नायट्रोजन डायऑक्साइड (२४-तास)',
        'guidelines_note': '*मार्गदर्शक तत्त्वे जागतिक आरोग्य संघटनेने परिभाषित केलेल्या प्रदूषकांसाठी २४ तासांच्या सरासरी एकाग्रतेचे प्रतिनिधित्व करतात.',
        'status_label': 'स्थिती',
        'realtime_stream': 'रिअल-टाइम स्ट्रीम',
        'org_new_drive': 'नवीन मोहीम आयोजित करा',
        'upcoming_drives': 'येणाऱ्या मोहीम',
        'completed': 'पूर्ण झाले',
        'my_participations': 'माझा सहभाग',
        'joined_label': 'सहभागी',
        'view_details_join': 'तपशील पहा आणि सहभागी व्हा',
        'create_drive_title': 'प्रभाव मोहीम आयोजित करा',
        'create_drive_subtitle': 'स्वच्छ पुण्यासाठी नागरिकांना एकत्र करा',
        'drive_name': 'मोहिमेचे नाव',
        'ngo_name_field': 'एनजीओचे नाव',
        'target_sector': 'लक्ष्य क्षेत्र',
        'meeting_point': 'मिलण्याचे ठिकाण',
        'drive_date': 'मोहिमेची तारीख',
        'participant_limit': 'सहभागी मर्यादा',
        'drive_image_url': 'मोहीम फोटो URL',
        'initiate_mission': 'मिशन सुरू करा',
        'operation_briefing': 'ऑपरेशन ब्रीफिंग',
        'participants_enrolled': 'सहभागी नोंदणीकृत',
        'meeting_hq': 'मुख्यालय भेट',
        'target_sector_label': 'लक्ष्य क्षेत्र',
        'comm_ngo': 'सामुदायिक एनजीओ',
        'mission_brief': 'मिशन ब्रीफ',
        'recon_data': 'टोही डेटा',
        'join_mission': 'मिशनमध्ये सहभागी व्हा',
        'mission_full': 'मिशन पूर्ण',
        'login_to_join': 'सहभागी होण्यासाठी लॉग इन करा',
        'welcome_back': 'पुन्हा स्वागत आहे',
        'eco_desc': 'तुमच्या डॅशबोर्डमध्ये प्रवेश करा',
        'authenticate': 'प्रमाणित करा',
        'dont_have_acc': "खाते नाही का?",
        'register_now': 'आता नोंदणी करा',
        'already_have_acc': 'आधीच खाते आहे का?',
        'login_now': 'आता लॉगिन करा',
        'master': 'मास्टर',
        'key': 'की',
        'set_password': 'पासवर्ड सेट करा',
        'confirm_key': 'कीची पुष्टी करा',
        'secure_hub': 'तुमचे पर्यावरणीय इंटेलिजेंस हब सुरक्षित करा.',
        'complete_registration': 'खाते सक्रिय करा',
        'systems_operational': 'सिस्टम कार्यान्वित',
        'directives': 'आमचे निदेश',
        'integrity': 'अखंडता',
        'communications': 'संपर्क',
        'aqi_improvement': 'एक्यूआई सुधारणा',
        'zero_waste_ops': 'शून्य-कचरा ऑपरेशन्स',
        'comm_action': 'सामुदायिक कृती',
        'agent_sign_in': 'एजंट साइन इन',
        'privacy_protocol': 'गोपनीयता प्रोटोकॉल',
        'terms_service': 'अटी आणि शर्ती',
        'data_transparency': 'डेटा पारदर्शकता',
        'civic_intel': 'नागरिक इंटेल',
        'intel_desc': 'प्रत्येक अहवाल ही सत्यापित पर्यावरणीय कारवाईची एक नोंद आहे.',
        'transmitting': 'प्रसारित होत आहे...',
        'transmit_intel': 'इंटेल प्रसारित करा',
        'cat_label': '१. श्रेणी',
        'area_label': '२. क्षेत्र (पुणे सेक्टर)',
        'addr_label': '३. तपशीलवार पत्ता',
        'desc_label': '४. इंटेलिजेंस वर्णन',
        'proof_label': '५. फोटो/व्हिडिओ पुरावा',
        'waste_acc': 'कचरा संचय',
        'req_cleanup': 'सामुदायिक स्वच्छतेची विनंती करा',
        'air_viol': 'हवा गुणवत्ता उल्लंघन',
        'water_dis': 'औद्योगिक पाणी विसर्ग',
        'plastic_viol': 'सिंगल-युज प्लास्टिक उल्लंघन',
        'pune_sectors': 'पुणे सेक्टर्स',
        'pune_west': 'पुणे पश्चिम',
        'pune_east': 'पुणे पूर्व',
        'pune_south': 'पुणे दक्षिण',
        'pcmc': 'पिंपरी-चिंचवड (PCMC)',
        'organize': 'आयोजित करा',
        'feedback_support': 'अभिप्राय आणि समर्थन',
        'bug_report': 'बग रिपोर्ट',
        'feature_suggestion': 'सुविधा सूचना',
        'general_praise': 'सामान्य प्रशंसा',
        'other_feedback': 'इतर',
        'feedback_placeholder': 'आम्ही पुण्याला अधिक स्वच्छ कसे बनवू शकतो?',
        'submit_feedback': 'अभिप्राय सबमिट करा',
        'thank_you_feedback': 'धन्यवाद! तुमचा अभिप्राय आम्हाला स्वच्छ शहर निर्माण करण्यात मदत करतो.',
        'back_to_settings': 'सेटिंग्जवर परत जा'
    }
}

@app.context_processor
def inject_translations():
    lang = session.get('lang', 'en')
    return {
        'lang': lang,
        't': lambda key: TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
    }

@app.route('/set_language/<lang_code>')
def set_language(lang_code):
    if lang_code in TRANSLATIONS:
        session['lang'] = lang_code
    return redirect(request.referrer or url_for('home'))

class PostgresConnectionWrapper:
    """Wrapper for psycopg connection to mimic sqlite3 connection behavior for Flask app."""
    def __init__(self, pg_conn):
        self.pg_conn = pg_conn

    def cursor(self):
        return PostgresCursorWrapper(self.pg_conn.cursor(), self.pg_conn)

    def execute(self, sql, parameters=None):
        cursor = self.cursor()
        return cursor.execute(sql, parameters)

    def commit(self):
        self.pg_conn.commit()

    def rollback(self):
        self.pg_conn.rollback()

    def close(self):
        self.pg_conn.close()

class PostgresCursorWrapper:
    def __init__(self, pg_cursor, pg_conn):
        self.pg_cursor = pg_cursor
        self.pg_conn = pg_conn
        self.lastrowid = None

    def execute(self, sql, parameters=None):
        # 1. Translate INSERT OR REPLACE into PostgreSQL ON CONFLICT UPSERT
        if "INSERT OR REPLACE INTO pending_registrations" in sql:
            sql = """
                INSERT INTO pending_registrations (username, name, mobile, email, role, otp)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (username) DO UPDATE SET
                    name = EXCLUDED.name,
                    mobile = EXCLUDED.mobile,
                    email = EXCLUDED.email,
                    role = EXCLUDED.role,
                    otp = EXCLUDED.otp,
                    created_at = CURRENT_TIMESTAMP
            """
        
        # 2. Handle INSERT queries that need lastrowid / RETURNING id
        is_insert = sql.strip().upper().startswith("INSERT")
        needs_returning = is_insert and ("INTO drives" in sql or "INTO reports" in sql) and "RETURNING" not in sql.upper()
        
        if needs_returning:
            sql = sql.rstrip().rstrip(';') + " RETURNING id"

        # 3. Convert sqlite ? placeholders to psycopg %s placeholders safely
        sql = self._convert_placeholders(sql)

        if parameters is not None:
            self.pg_cursor.execute(sql, parameters)
        else:
            self.pg_cursor.execute(sql)

        if needs_returning:
            row = self.pg_cursor.fetchone()
            if row:
                if isinstance(row, dict):
                    self.lastrowid = row.get('id')
                else:
                    self.lastrowid = row[0]

        return self

    def executemany(self, sql, seq_of_parameters):
        sql = self._convert_placeholders(sql)
        self.pg_cursor.executemany(sql, seq_of_parameters)
        return self

    def fetchone(self):
        return self.pg_cursor.fetchone()

    def fetchall(self):
        return self.pg_cursor.fetchall()

    def _convert_placeholders(self, sql):
        parts = []
        in_quote = False
        quote_char = ''
        i = 0
        while i < len(sql):
            char = sql[i]
            if not in_quote and char in ('\'', '"'):
                in_quote = True
                quote_char = char
                parts.append(char)
            elif in_quote and char == quote_char:
                if i > 0 and sql[i-1] == '\\':
                    parts.append(char)
                else:
                    in_quote = False
                    parts.append(char)
            elif not in_quote and char == '?':
                parts.append('%s')
            else:
                parts.append(char)
            i += 1
        return "".join(parts)
def get_db_connection():
    database_url = os.environ.get('DATABASE_URL')
    if database_url and psycopg:
        try:
            pg_conn = psycopg.connect(database_url, row_factory=psycopg.rows.dict_row)
            return PostgresConnectionWrapper(pg_conn)
        except Exception as e:
            print(f"WARNING: Failed to connect to Supabase PostgreSQL, falling back to SQLite: {e}")
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def is_drive_ended(drive_date, drive_time, db_status=None):
    """Checks if more than 48 hours have passed OR if manually completed."""
    if db_status == 'completed':
        return True
    try:
        full_dt_str = f"{drive_date} {drive_time}"
        start_dt = datetime.strptime(full_dt_str, "%Y-%m-%d %I:%M %p")
        end_dt = start_dt + timedelta(hours=48)
        return datetime.now() > end_dt
    except Exception as e:
        print(f"DEBUG: Error calculating drive expiry: {e}")
        return False

def verify_email_quality(email):
    """Verify email quality using Abstract API."""
    if not ABSTRACT_API_KEY: return True
    try:
        url = f"https://emailvalidation.abstractapi.com/v1/?api_key={ABSTRACT_API_KEY}&email={email}"
        response = requests.get(url, timeout=10)
        data = response.json()
        if not data.get('is_valid_format', {}).get('value', True): return False, "Invalid format"
        if data.get('is_disposable_email', {}).get('value', False): return False, "Disposable email blocked"
        if data.get('deliverability') == 'UNDELIVERABLE': return False, "Email undeliverable"
        if float(data.get('quality_score', 0.5)) < 0.3: return False, "Low quality email"
        return True, "Valid"
    except:
        return True, "Check skipped"

def send_otp_email(target_email, otp):
    """Sends OTP via SMTP."""
    if SMTP_USER == "your-email@gmail.com":
        print(f"⚠️ SMTP not configured. OTP for {target_email} is {otp} (Terminal fallback)")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_FROM
        msg['To'] = target_email
        msg['Subject'] = f"Your Swachha City Verification Code: {otp}"

        body = f"""
        <h2>Welcome to Swachha City!</h2>
        <p>Your verification code is: <strong>{otp}</strong></p>
        <p>This code will expire in 10 minutes. Please do not share it with anyone.</p>
        <br>
        <p>Best Regards,<br>The Swachha City Team</p>
        """
        msg.attach(MIMEText(body, 'html'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ OTP email sent successfully to {target_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send OTP email: {e}")
        return False

@app.route('/')
def home():
    from flask import session
    logged_in = 'username' in session
    return render_template('index.html', logged_in=logged_in)

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/logout')
def logout():
    from flask import session, redirect, url_for
    session.clear()
    return redirect(url_for('home'))

@app.route('/map')
def live_map():
    return render_template('map.html')

# Removed global PENDING_REGISTRATIONS dict for DB-based persistence

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user and check_password_hash(user['password'], password):
        session.permanent = True
        session['username'] = username
        session['role'] = user['role']
        return jsonify({"success": True, "redirect": "/dashboard"})
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/api/auth/firebase', methods=['POST'])
def api_auth_firebase():
    data = request.json
    id_token = data.get('idToken')
    phone = data.get('phone')

    if not id_token or not phone:
        return jsonify({"success": False, "message": "Missing authentication data"}), 400

    # In a real production app with Firebase Admin SDK, we would verify the token:
    # try:
    #     decoded_token = auth.verify_id_token(id_token)
    #     uid = decoded_token['uid']
    #     phone = decoded_token.get('phone_number', phone)
    # except Exception as e:
    #     return jsonify({"success": False, "message": "Invalid token"}), 401

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE phone = ?', (phone,)).fetchone()
    
    if not user:
        # Generate new user profile for phone auth
        import uuid
        username = f"citizen_{uuid.uuid4().hex[:8]}"
        dummy_pass = generate_password_hash(str(uuid.uuid4()))
        name = f"Citizen {phone[-4:]}" if phone else "Verified Citizen"
        
        conn.execute(
            'INSERT INTO users (username, password, name, phone, role, points) VALUES (?, ?, ?, ?, ?, ?)',
            (username, dummy_pass, name, phone, 'citizen', 0)
        )
        conn.commit()
        
        # Mock Firestore Document Creation as per PRD
        print(f"FIREBASE MOCK: Created Firestore document in 'users' collection for {phone} with reward_balance: 0")
        
        user = conn.execute('SELECT * FROM users WHERE phone = ?', (phone,)).fetchone()
    else:
        print(f"FIREBASE MOCK: Retrieved existing user {phone} with reward_balance: {user['points']}")

    conn.close()

    session.permanent = True
    session['username'] = user['username']
    session['role'] = user['role']
    
    return jsonify({"success": True, "redirect": "/dashboard"})

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT points FROM users WHERE username = ?', (session['username'],)).fetchone()
    conn.close()
    
    return render_template('dashboard.html', 
                          role=session.get('role', 'citizen'),
                          user_points=user['points'] if user else 0)

@app.route('/settings')
def settings():
    user = None
    if 'username' in session:
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (session['username'],)).fetchone()
        conn.close()
    
    # Default panel: profile if logged in, otherwise preferences
    default_panel = 'profile' if 'username' in session else 'preferences'
    active_panel = request.args.get('panel', default_panel)
    
    return render_template('settings.html', user_data=user, active_panel=active_panel)

@app.route('/feedback')
def feedback_redirect():
    return redirect('/settings?panel=feedback')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/api/settings/profile', methods=['POST'])
def api_settings_profile():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    name = data.get('name', '')
    email = data.get('email', '')
    phone = data.get('phone', '')
    
    conn = get_db_connection()
    try:
        conn.execute('UPDATE users SET name = ?, email = ?, phone = ? WHERE username = ?', 
                     (name, email, phone, session['username']))
        conn.commit()
        return jsonify({"success": True, "message": "Profile updated"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        conn.close()

@app.route('/api/settings/password', methods=['POST'])
def api_settings_password():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    current_password = data.get('current_password', '')
    new_password = data.get('new_password', '')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (session['username'],)).fetchone()
    
# --- Supabase Email OTP Authentication Routes ---

@app.route('/api/auth/supabase-send-otp', methods=['POST'])
def supabase_send_otp():
    data = request.json or {}
    email = data.get('email', '').strip().lower()
    if not email or '@' not in email:
        return jsonify({"success": False, "message": "Valid email required"}), 400

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return jsonify({"success": False, "message": "Supabase Auth is not configured on this server."}), 500

    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "email": email,
        "data": {}
    }

    try:
        url = f"{SUPABASE_URL.rstrip('/')}/auth/v1/otp"
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        res_data = response.json()

        if response.status_code in (200, 201):
            return jsonify({"success": True, "message": "OTP sent successfully to your email."})
        else:
            msg = res_data.get('msg') or res_data.get('message') or 'Failed to send OTP via Supabase'
            return jsonify({"success": False, "message": msg}), 400
    except Exception as e:
        print(f"Supabase send OTP error: {e}")
        return jsonify({"success": False, "message": "Connection error communicating with Supabase Auth."}), 500
    # Dynamically select redirect URL based on request environment
    host = request.host
    if 'swachha-city.vercel.app' in host or request.headers.get('X-Forwarded-Proto') == 'https':
        redirect_to = "https://swachha-city.vercel.app/auth/callback"
    else:
        redirect_to = "http://127.0.0.1:5000/auth/callback"

    payload = {
        "email": email,
        "data": {},
        "options": {
            "email_redirect_to": redirect_to
        }
    }

    # Optional rate limiting / resend cooldown check in session can be added if needed



@app.route('/api/auth/supabase-verify-otp', methods=['POST'])
def supabase_verify_otp():
    data = request.json or {}
    email = data.get('email', '').strip().lower()
    token = data.get('token', '').strip()

    if not email or not token or len(token) != 6:
        return jsonify({"success": False, "message": "Valid email and 6-digit OTP required"}), 400

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return jsonify({"success": False, "message": "Supabase Auth is not configured on this server."}), 500

    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "email": email,
        "token": token,
        "type": "email"
    }

    try:
        url = f"{SUPABASE_URL.rstrip('/')}/auth/v1/verify"
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        res_data = response.json()

        if response.status_code in (200, 201) and 'access_token' in res_data:
            access_token = res_data['access_token']
            user_info = res_data.get('user', {})
            user_id_sb = user_info.get('id')

            # Link or create user profile in EcoNova PostgreSQL / SQLite users table
            conn = get_db_connection()
            user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
            
            if not user:
                # Create default user profile for verified email
                username = email.split('@')[0]
                # Ensure unique username
                base_uname = username
                counter = 1
                while conn.execute('SELECT 1 FROM users WHERE username = ?', (username,)).fetchone():
                    username = f"{base_uname}{counter}"
                    counter += 1

                name = user_info.get('user_metadata', {}).get('name') or username.capitalize()
                dummy_pass = generate_password_hash(str(uuid.uuid4()))
                
                try:
                    conn.execute(
                        'INSERT INTO users (username, password, name, email, role, points) VALUES (?, ?, ?, ?, ?, ?)',
                        (username, dummy_pass, name, email, 'citizen', 0)
                    )
                    conn.commit()
                    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
                except Exception as db_err:
                    print(f"Error creating user profile after Supabase verification: {db_err}")
            
            conn.close()

            if user:
                session['username'] = user['username']
                session['role'] = user['role']
                session['name'] = user['name']
                return jsonify({
                    "success": True, 
                    "message": "Authentication successful",
                    "redirect": url_for('admin_dashboard') if user['role'] == 'admin' else url_for('dashboard')
                })
        else:
            msg = res_data.get('msg') or res_data.get('message') or 'Invalid or expired OTP'
            return jsonify({"success": False, "message": msg}), 400
    except Exception as e:
        print(f"Supabase verify OTP error: {e}")
        return jsonify({"success": False, "message": "Connection error verifying OTP with Supabase."}), 500


@app.route('/auth/callback', methods=['GET', 'POST'])
def auth_callback():
    """Handles Supabase Auth PKCE / Magic Link callback."""
    return render_template('auth_callback.html')

@app.route('/api/auth/supabase-token-login', methods=['POST'])
def supabase_token_login():
    data = request.json or {}
    access_token = data.get('access_token')
    if not access_token:
        return jsonify({"success": False, "message": "Access token required"}), 400

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return jsonify({"success": False, "message": "Supabase not configured"}), 500

    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Authorization": f"Bearer {access_token}"
    }

    try:
        url = f"{SUPABASE_URL.rstrip('/')}/auth/v1/user"
        response = requests.get(url, headers=headers, timeout=10)
        res_data = response.json()

        if response.status_code == 200 and 'email' in res_data:
            email = res_data['email'].lower()
            conn = get_db_connection()
            user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
            
            if not user:
                username = email.split('@')[0]
                base_uname = username
                counter = 1
                while conn.execute('SELECT 1 FROM users WHERE username = ?', (username,)).fetchone():
                    username = f"{base_uname}{counter}"
                    counter += 1

                name = res_data.get('user_metadata', {}).get('name') or username.capitalize()
                dummy_pass = generate_password_hash(str(uuid.uuid4()))
                
                try:
                    conn.execute(
                        'INSERT INTO users (username, password, name, email, role, points) VALUES (?, ?, ?, ?, ?, ?)',
                        (username, dummy_pass, name, email, 'citizen', 0)
                    )
                    conn.commit()
                    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
                except Exception as db_err:
                    print(f"Error creating user profile in token login: {db_err}")
            
            conn.close()

            if user:
                session['username'] = user['username']
                session['role'] = user['role']
                session['name'] = user['name']
                return jsonify({
                    "success": True, 
                    "redirect": url_for('admin_dashboard') if user['role'] == 'admin' else url_for('dashboard')
                })
        return jsonify({"success": False, "message": "Invalid token or user not found"}), 400
    except Exception as e:
        print(f"Token login error: {e}")
        return jsonify({"success": False, "message": "Authentication error"}), 500

@app.route('/api/auth/google-login', methods=['GET'])
def google_login():
    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return jsonify({"success": False, "message": "Supabase not configured"}), 500
    host = request.host
    if 'swachha-city.vercel.app' in host or request.headers.get('X-Forwarded-Proto') == 'https':
        redirect_to = "https://swachha-city.vercel.app/auth/callback"
    else:
        redirect_to = "http://127.0.0.1:5000/auth/callback"
    amp = chr(38)
    url = f"{SUPABASE_URL.rstrip('/')}/auth/v1/authorize?provider=google{amp}redirect_to=" + redirect_to
    return redirect(url)


    if not user or not check_password_hash(user['password'], current_password):
        conn.close()
        return jsonify({"success": False, "message": "Current password is incorrect"}), 400
    
    hashed_pw = generate_password_hash(new_password)
    conn.execute('UPDATE users SET password = ? WHERE username = ?', (hashed_pw, session['username']))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Password changed successfully"})

@app.route('/api/feedback', methods=['POST'])
def submit_feedback():
    if 'username' not in session:
        user_id = None
    else:
        conn = get_db_connection()
        user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
        user_id = user['id'] if user else None
        conn.close()
        
    data = request.json
    category = data.get('category')
    content = data.get('content')
    
    if not category or not content:
        return jsonify({"success": False, "message": "Missing category or content"}), 400
        
    conn = get_db_connection()
    conn.execute('INSERT INTO feedback (user_id, category, content) VALUES (?, ?, ?)',
                 (user_id, category, content))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Feedback submitted successfully!"})

@app.route('/api/signup/step1', methods=['POST'])
def signup_step1():
    data = request.json
    username = data.get('username')
    email = data.get('email', '').lower()
    method = data.get('method')
    
    # Step 0: Email Verification (only if email method)
    if method == 'email':
        is_valid, msg = verify_email_quality(email)
        if not is_valid:
            return jsonify({"success": False, "message": f"Email Check Failed: {msg}"}), 400
    
    conn = get_db_connection()
    user = conn.execute('SELECT 1 FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user:
        return jsonify({"success": False, "message": "Username already exists"}), 400
    
    otp = str(random.randint(100000, 999999)) if method != 'firebase_mobile' else 'FIREBASE'
    
    # Send actual email
    if method == 'email':
        send_otp_email(email, otp)
    
    conn = get_db_connection()
    conn.execute('''
        INSERT OR REPLACE INTO pending_registrations (username, name, mobile, email, role, otp)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (username, data.get('name'), data.get('mobile'), data.get('email'), data.get('role', 'citizen'), otp))
    conn.commit()
    conn.close()
    
    if method != 'firebase_mobile':
        print(f"DEBUG: OTP for {username} is {otp}")
        
    return jsonify({"success": True, "message": "OTP sent", "method": method})

@app.route('/api/signup/verify', methods=['POST'])
def signup_verify():
    data = request.json
    username = data.get('username')
    otp_guess = data.get('otp')
    
    conn = get_db_connection()
    pending = conn.execute('SELECT * FROM pending_registrations WHERE username = ?', (username,)).fetchone()
    
    if not pending or pending['otp'] != otp_guess:
        conn.close()
        return jsonify({"success": False, "message": "Invalid OTP"}), 400
    
    conn.close()
    return jsonify({"success": True, "message": "OTP verified"})

@app.route('/api/signup/finalize', methods=['POST'])
def signup_finalize():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    pending = conn.execute('SELECT * FROM pending_registrations WHERE username = ?', (username,)).fetchone()
    
    if not pending:
        conn.close()
        return jsonify({"success": False, "message": "Registration session expired"}), 400
        
    hashed_pw = generate_password_hash(password)
    
    conn.execute('INSERT INTO users (username, password, name, role, email, phone) VALUES (?, ?, ?, ?, ?, ?)',
                 (username, hashed_pw, pending['name'], pending['role'], pending['email'], pending['mobile']))
    
    # Clean up pending registration
    conn.execute('DELETE FROM pending_registrations WHERE username = ?', (username,))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Account created successfully!"})

# Community Drives Routes
@app.route('/drives')
def community_drives():
    logged_in = 'username' in session
    conn = get_db_connection()
    drives_rows = conn.execute('SELECT * FROM drives').fetchall()
    
    # Convert rows to serializable format and fetch participant count
    drives = []
    for row in drives_rows:
        drive = dict(row)
        p_count = conn.execute('SELECT COUNT(*) FROM participations WHERE drive_id = ?', (drive['id'],)).fetchone()[0]
        drive['participant_count'] = p_count
        drive['is_ended'] = is_drive_ended(drive['date'], drive['time'], drive['status'])
        drives.append(drive)
    
    conn.close()
    return render_template('community_drives.html', logged_in=logged_in, role=session.get('role'), drives=drives)

@app.route('/drives/create')
def create_drive_page():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('create_drive.html')

@app.route('/drives/<drive_id>')
def drive_details(drive_id):
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM drives WHERE id = ?', (drive_id,)).fetchone()
    if not row:
        conn.close()
        return "Drive not found", 404
        
    drive = dict(row)
    # Fetch participant counts and check if current user joined
    p_rows = conn.execute('SELECT u.username FROM users u JOIN participations p ON u.id = p.user_id WHERE p.drive_id = ?', (drive_id,)).fetchall()
    drive['participants'] = [p['username'] for p in p_rows]
    drive['is_ended'] = is_drive_ended(drive['date'], drive['time'], drive['status'])
    
    # Check if current user is the organizing NGO
    drive['is_organizer'] = False
    if 'username' in session:
        user = conn.execute('SELECT name FROM users WHERE username = ?', (session['username'],)).fetchone()
        if user and user['name'] == drive['ngo_name']:
            drive['is_organizer'] = True
            
    conn.close()
    return render_template('drive_details.html', drive=drive, username=session.get('username'))

@app.route('/drives/<drive_id>/report')
def drive_report_page(drive_id):
    if 'username' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM drives WHERE id = ?', (drive_id,)).fetchone()
    
    if not row:
        conn.close()
        return "Drive not found", 404
        
    drive = dict(row)
    
    # Security: Only the organizer can report
    user = conn.execute('SELECT name FROM users WHERE username = ?', (session['username'],)).fetchone()
    if not user or user['name'] != drive['ngo_name']:
        conn.close()
        return "Unauthorized", 403
        
    conn.close()
    return render_template('drive_report.html', drive=drive)

@app.route('/api/drives/end', methods=['POST'])
def end_drive_manually():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    drive_id = data.get('drive_id')
    status = data.get('status', 'completed') # 'completed' or 'failed'
    reason = data.get('failure_reason', "No specific reason provided")
    
    conn = get_db_connection()
    drive = conn.execute('SELECT title, ngo_name FROM drives WHERE id = ?', (drive_id,)).fetchone()
    
    if not drive:
        conn.close()
        return jsonify({"success": False, "message": "Drive not found"}), 404
        
    # Only the organizer can end it
    user = conn.execute('SELECT name FROM users WHERE username = ?', (session['username'],)).fetchone()
    if not user or user['name'] != drive['ngo_name']:
        conn.close()
        return jsonify({"success": False, "message": "Unauthorized"}), 403
        
    if status == 'failed':
        # Get all participants to notify them
        participants = conn.execute('''
            SELECT u.email, u.name 
            FROM users u 
            JOIN participations p ON u.id = p.user_id 
            WHERE p.drive_id = ?
        ''', (drive_id,)).fetchall()
        
        # Log/Mock notification sending
        print(f"NOTIFYING PARTICIPANTS OF DRIVE FAILURE: {drive['title']}")
        for p in participants:
            print(f"To: {p['email']} | Message: Hello {p['name']}, unfortunately the drive '{drive['title']}' has been cancelled. Reason: {reason}")
        
        # Delete the drive and associated participation records
        conn.execute('DELETE FROM participations WHERE drive_id = ?', (drive_id,))
        conn.execute('DELETE FROM drives WHERE id = ?', (drive_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Drive failed and deleted. Participants have been notified."})
    else:
        # Standard completion flow
        conn.execute('UPDATE drives SET status = ? WHERE id = ?', (status, drive_id))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": f"Drive marked as {status}!"})

@app.route('/api/drives/upload-proof', methods=['POST'])
def upload_drive_proof():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    drive_id = data.get('drive_id')
    proof_image = data.get('proof_image')
    
    conn = get_db_connection()
    drive = conn.execute('SELECT ngo_name FROM drives WHERE id = ?', (drive_id,)).fetchone()
    
    if not drive:
        conn.close()
        return jsonify({"success": False, "message": "Drive not found"}), 404
        
    # Check authorization
    user = conn.execute('SELECT name FROM users WHERE username = ?', (session['username'],)).fetchone()
    if not user or user['name'] != drive['ngo_name']:
        conn.close()
        return jsonify({"success": False, "message": "Unauthorized"}), 403
        
    conn.execute('UPDATE drives SET proof_image = ?, status = ? WHERE id = ?', 
                 (proof_image, 'completed', drive_id))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Proof uploaded!"})

@app.route('/api/drives', methods=['GET'])
def api_get_drives():
    conn = get_db_connection()
    drives = [dict(row) for row in conn.execute('SELECT * FROM drives').fetchall()]
    conn.close()
    return jsonify(drives)

@app.route('/api/drives/create', methods=['POST'])
def api_create_drive():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    conn = get_db_connection()
    # Get NGO real name
    ngo = conn.execute('SELECT name FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    image_url = data.get('image')
    if not image_url or image_url.strip() == "":
        image_url = "/static/images/default_drive_banner.png"

    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO drives (title, description, location, lat, lng, date, time, ngo_name, image, max_participants)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data.get('title'), data.get('description'), data.get('location'), 
          data.get('lat'), data.get('lng'), data.get('date'), data.get('time'), 
          ngo['name'], image_url, int(data.get('max_participants', 50))))
    
    drive_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "drive_id": drive_id})

@app.route('/api/drives/join', methods=['POST'])
def api_join_drive():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    drive_id = request.json.get('drive_id')
    
    conn = get_db_connection()
    user_id_row = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    drive = conn.execute('SELECT max_participants FROM drives WHERE id = ?', (drive_id,)).fetchone()
    
    if not drive:
        conn.close()
        return jsonify({"success": False, "message": "Drive not found"}), 404
        
    curr_count = conn.execute('SELECT COUNT(*) FROM participations WHERE drive_id = ?', (drive_id,)).fetchone()[0]
    
    if curr_count >= drive['max_participants']:
        conn.close()
        return jsonify({"success": False, "message": "Drive is full"}), 400
        
    try:
        conn.execute('INSERT INTO participations (user_id, drive_id) VALUES (?, ?)', (user_id_row['id'], drive_id))
        conn.commit()
        
        # Add points to user for participating
        amount = 10
        conn.execute('UPDATE users SET points = points + ? WHERE id = ?', (amount, user_id_row['id']))
        # Record transaction
        conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                     (user_id_row['id'], amount, 'earn', 'drive_joined'))
        conn.commit()
        
        success = True
        message = "Successfully joined the drive!"
    except (sqlite3.IntegrityError, psycopg.IntegrityError):
        success = False
        message = "Already joined"
    
    conn.close()
    return jsonify({"success": success, "message": message})

# Rewards & Reporting Engine
@app.route('/rewards')
def rewards_page():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('rewards.html')

@app.route('/api/user/rewards', methods=['GET'])
def get_user_rewards():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    conn = get_db_connection()
    user = conn.execute('SELECT id, points FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    if not user:
        conn.close()
        return jsonify({"success": False, "message": "User not found"}), 404
        
    transactions = [dict(row) for row in conn.execute(
        'SELECT * FROM transactions WHERE user_id = ? ORDER BY timestamp DESC', (user['id'],)
    ).fetchall()]

    reports = [dict(row) for row in conn.execute(
        'SELECT * FROM reports WHERE user_id = ? ORDER BY timestamp DESC', (user['id'],)
    ).fetchall()]
    
    conn.close()
    return jsonify({
        "success": True, 
        "points": user['points'],
        "transactions": transactions,
        "reports": reports
    })

@app.route('/api/reports', methods=['POST'])
def submit_report():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO reports (user_id, category, area, address, description, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user['id'], data.get('category'), data.get('area'), data.get('address'), data.get('description'), 'under_review'))
    
    report_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({
        "success": True, 
        "message": "Intelligence Transmitted. Verification ID: #SW-" + str(report_id), 
        "report_id": report_id
    })

# Secret Master Key Access
# Only known to authorized operatives
@app.route('/sector-04-override-access')
@app.route('/secret-master-key') # Emergency bypass
def admin_panel():
    # If the user tries to access directly without role, return 404 to hide existence
    if 'username' not in session or session.get('role') != 'admin':
        # Masking: return 404 to appear non-existent
        return render_template('index.html'), 404
    return render_template('admin.html')

@app.route('/api/admin/reports', methods=['GET'])
def api_admin_reports():
    if 'username' not in session or session.get('role') != 'admin':
        return jsonify({"success": False, "message": "Unauthorized"}), 403
    
    conn = get_db_connection()
    # Join with users to get username
    query = '''
        SELECT r.*, u.username as reporter 
        FROM reports r 
        JOIN users u ON r.user_id = u.id 
        ORDER BY r.timestamp DESC
    '''
    reports = [dict(row) for row in conn.execute(query).fetchall()]
    conn.close()
    
    return jsonify(reports)

@app.route('/api/admin/report/<int:report_id>/action', methods=['POST'])
def api_admin_report_action(report_id):
    if 'username' not in session or session.get('role') != 'admin':
        return jsonify({"success": False, "message": "Unauthorized"}), 403
    
    data = request.json
    action = data.get('action') # 'accept', 'reject', 'solve'
    
    conn = get_db_connection()
    report = conn.execute('SELECT * FROM reports WHERE id = ?', (report_id,)).fetchone()
    
    if not report:
        conn.close()
        return jsonify({"success": False, "message": "Report not found"}), 404
    
    new_status = report['status']
    points_awarded = 0
    
    if action == 'accept':
        new_status = 'accepted'
    elif action == 'reject':
        new_status = 'rejected'
    elif action == 'solve':
        if report['status'] == 'accepted':
            new_status = 'solved'
            # Award points upon solving
            points_awarded = 50
            conn.execute('UPDATE users SET points = points + ? WHERE id = ?', (points_awarded, report['user_id']))
            conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                         (report['user_id'], points_awarded, 'earn', 'report_verified'))
        else:
            conn.close()
            return jsonify({"success": False, "message": "Only accepted reports can be marked as solved"}), 400
            
    conn.execute('UPDATE reports SET status = ? WHERE id = ?', (new_status, report_id))
    conn.commit()
    conn.close()
    
    return jsonify({
        "success": True, 
        "message": f"Report {action}ed successfully!", 
        "new_status": new_status,
        "points_awarded": points_awarded
    })

@app.route('/api/redeem', methods=['POST'])
def redeem_reward():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    item_id = data.get('item_id')
    cost = data.get('cost', 0)
    
    conn = get_db_connection()
    user = conn.execute('SELECT id, points FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    if user['points'] < cost:
        conn.close()
        return jsonify({"success": False, "message": "Insufficient Swachh-Coins"}), 400
        
    conn.execute('UPDATE users SET points = points - ? WHERE id = ?', (cost, user['id']))
    conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                 (user['id'], cost, 'redeem', f'redeemed_{item_id}'))
    
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Reward redeemed successfully!"})

# Donation Engine ("Buy Us a Mask")
@app.route('/api/donate/initiate', methods=['POST'])
def initiate_donation():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    amount = float(data.get('amount', 0))
    if amount <= 0:
        return jsonify({"success": False, "message": "Invalid amount"}), 400
    
    transaction_id = str(uuid.uuid4())
    
    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    conn.execute('INSERT INTO donations (user_id, amount, transaction_id, status) VALUES (?, ?, ?, ?)',
                 (user['id'], amount, transaction_id, 'pending'))
    conn.commit()
    conn.close()
    
    # Mocking a payment gateway URL or token
    return jsonify({
        "success": True, 
        "transaction_id": transaction_id,
        "payment_token": f"PAY-{transaction_id[:8]}"
    })

@app.route('/api/donate/verify', methods=['POST'])
def verify_donation():
    data = request.json
    transaction_id = data.get('transaction_id')
    
    conn = get_db_connection()
    donation = conn.execute('SELECT * FROM donations WHERE transaction_id = ?', (transaction_id,)).fetchone()
    
    if not donation:
        conn.close()
        return jsonify({"success": False, "message": "Transaction not found"}), 404
    
    # Simulated payment verification
    conn.execute('UPDATE donations SET status = ? WHERE transaction_id = ?', ('success', transaction_id))
    
    # Impact Calculation (1 mask = 20 INR)
    masks_funded = int(donation['amount'] // 20)
    
    # Record as a transaction for user history too
    conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                 (donation['user_id'], donation['amount'], 'donate', 'buy_a_mask'))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        "success": True, 
        "message": f"Successfully funded {masks_funded} masks!",
        "masks_funded": masks_funded
    })

@app.route('/api/donations/stats', methods=['GET'])
def get_donation_stats():
    conn = get_db_connection()
    total_row = conn.execute("SELECT SUM(amount) FROM donations WHERE status = 'success'").fetchone()
    total_raised = total_row[0] if total_row[0] else 0
    total_masks = int(total_raised // 20)
    conn.close()
    
    return jsonify({
        "total_raised": total_raised,
        "total_masks": total_masks
    })

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    """Rank NGOs by number of drives hosted, and then by total participation managed."""
    conn = get_db_connection()
    # Complex query to get leaderboard stats
    query = '''
        SELECT ngo_name, COUNT(*) as total_drives, 
        (SELECT COUNT(*) FROM participations p WHERE p.drive_id IN (SELECT d2.id FROM drives d2 WHERE d2.ngo_name = d.ngo_name)) as impact_score
        FROM drives d
        GROUP BY ngo_name
        ORDER BY total_drives DESC, impact_score DESC
        LIMIT 10
    '''
    leaderboard = [dict(row) for row in conn.execute(query).fetchall()]
    conn.close()
    return jsonify(leaderboard)

@app.route('/solutions')
def solutions():
    return render_template('solutions.html')

@app.route('/api/aqi')
def get_aqi():
    """Mock API endpoint for Pune areas"""
    # Main Sectors for AQI Map (Reduced for clarity)
    areas = [
        {"name": "Shivajinagar", "lat": 18.5306, "lng": 73.8474},
        {"name": "Deccan Gymkhana", "lat": 18.5133, "lng": 73.8415},
        {"name": "Camp", "lat": 18.5204, "lng": 73.8767},
        {"name": "Kothrud", "lat": 18.5074, "lng": 73.8077},
        {"name": "Viman Nagar", "lat": 18.5679, "lng": 73.9143},
        {"name": "Koregaon Park", "lat": 18.5362, "lng": 73.8940},
        {"name": "Hinjewadi", "lat": 18.5913, "lng": 73.7389},
        {"name": "Baner", "lat": 18.5597, "lng": 73.7799},
        {"name": "Aundh", "lat": 18.5626, "lng": 73.8087},
        {"name": "Kharadi", "lat": 18.5510, "lng": 73.9350},
        {"name": "Hadapsar", "lat": 18.4995, "lng": 73.9256},
        {"name": "Swargate", "lat": 18.5018, "lng": 73.8636},
        {"name": "Katraj", "lat": 18.4529, "lng": 73.8554},
        {"name": "Pimpri", "lat": 18.6298, "lng": 73.7997},
        {"name": "Chinchwad", "lat": 18.6276, "lng": 73.7831},
        {"name": "Wakad", "lat": 18.5993, "lng": 73.7625}
    ]
    
    data = []
    for area in areas:
        # Random data for demonstration
        aqi_value = random.randint(30, 250)
        temp = random.randint(24, 38)
        humidity = random.randint(40, 85)
        wind_speed = round(random.uniform(5, 25), 1)
        
        # Determine status/color
        if aqi_value <= 50:
            status = "Good"
            color = "#10B981"
        elif aqi_value <= 100:
            status = "Satisfactory"
            color = "#84CC16"
        elif aqi_value <= 200:
            status = "Moderate"
            color = "#F59E0B"
        else:
            status = "Poor"
            color = "#EF4444"
            
        data.append({
            "name": area["name"],
            "lat": area["lat"],
            "lng": area["lng"],
            "aqi": aqi_value,
            "status": status,
            "color": color,
            "temp": temp,
            "humidity": humidity,
            "wind": wind_speed
        })
        
    return jsonify(data)

# Community Priority & Action Drives
@app.route('/verified-issues')
def verified_issues():
    conn = get_db_connection()
    
    # Fetch verified (or accepted) reports and calculate their vote count
    # Since the PRD states 'admin-approved reports', we'll use status='accepted' or 'verified'
    query = '''
        SELECT r.id, r.category, r.area, r.description,
               (SELECT COUNT(*) FROM report_votes rv WHERE rv.report_id = r.id) as vote_count
        FROM reports r
        WHERE r.status = 'accepted' OR r.status = 'verified'
        ORDER BY vote_count DESC, r.created_at DESC
    '''
    reports = [dict(row) for row in conn.execute(query).fetchall()]
    
    # Add a flag to indicate if the current user has voted for a report
    user_voted = []
    if 'username' in session:
        user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
        if user:
            user_votes = conn.execute('SELECT report_id FROM report_votes WHERE user_id = ?', (user['id'],)).fetchall()
            user_voted = [v['report_id'] for v in user_votes]
            
    conn.close()
    
    # We will need a verified_issues.html template for this
    return render_template('verified_issues.html', reports=reports, user_voted=user_voted)

@app.route('/api/vote/<int:report_id>', methods=['POST'])
def vote_report(report_id):
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
        
    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    if not user:
        conn.close()
        return jsonify({"success": False, "message": "User not found"}), 404
        
    try:
        conn.execute('INSERT INTO report_votes (report_id, user_id) VALUES (?, ?)', (report_id, user['id']))
        conn.commit()
        
        vote_count = conn.execute('SELECT COUNT(*) FROM report_votes WHERE report_id = ?', (report_id,)).fetchone()[0]
        conn.close()
        return jsonify({"success": True, "vote_count": vote_count})
        
    except (sqlite3.IntegrityError, psycopg.IntegrityError):
        conn.close()
        return jsonify({"success": False, "message": "Already voted"}), 400

@app.route('/api/propose-drive/<int:report_id>', methods=['POST'])
def propose_drive(report_id):
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
        
    data = request.json
    date = data.get('date')
    time = data.get('time')
    
    if not date or not time:
        return jsonify({"success": False, "message": "Date and time required"}), 400
        
    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    conn.execute('''
        INSERT INTO drive_proposals (report_id, proposed_by, proposed_date, proposed_time, status)
        VALUES (?, ?, ?, ?, 'pending')
    ''', (report_id, user['id'], date, time))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Drive proposal submitted for approval."})

@app.route('/api/admin/proposals', methods=['GET'])
def get_admin_proposals():
    if 'username' not in session or session.get('role') != 'admin':
        return jsonify({"success": False, "message": "Unauthorized"}), 403
        
    conn = get_db_connection()
    query = '''
        SELECT dp.*, r.category, r.area, r.description, u.username as proposer
        FROM drive_proposals dp
        JOIN reports r ON dp.report_id = r.id
        JOIN users u ON dp.proposed_by = u.id
        ORDER BY dp.timestamp DESC
    '''
    proposals = [dict(row) for row in conn.execute(query).fetchall()]
    conn.close()
    return jsonify(proposals)

@app.route('/api/admin/proposals/<int:proposal_id>/action', methods=['POST'])
def action_admin_proposal(proposal_id):
    if 'username' not in session or session.get('role') != 'admin':
        return jsonify({"success": False, "message": "Unauthorized"}), 403
        
    data = request.json
    action = data.get('action') # 'approve' or 'reject'
    
    conn = get_db_connection()
    proposal = conn.execute('''
        SELECT dp.*, r.area, r.description
        FROM drive_proposals dp
        JOIN reports r ON dp.report_id = r.id
        WHERE dp.id = ?
    ''', (proposal_id,)).fetchone()
    
    if not proposal:
        conn.close()
        return jsonify({"success": False, "message": "Proposal not found"}), 404
        
    if action == 'approve':
        conn.execute("UPDATE drive_proposals SET status = 'approved' WHERE id = ?", (proposal_id,))
        
        # Admin approval creates a live drive. We'll set ngo_name to 'Admin / Swachha City'
        title = f"Community Drive: {proposal['area']}"
        description = f"Approved Community Clean-up for: {proposal['description']}"
        location = proposal['area']
        lat = 18.5204 # Placeholder logic for lat
        lng = 73.8567 # Placeholder logic for lng
        date = proposal['proposed_date']
        time = proposal['proposed_time']
        ngo_name = "Swachha City Admin"
        image = "/static/images/default_drive_banner.png"
        
        conn.execute('''
            INSERT INTO drives (title, description, location, lat, lng, date, time, ngo_name, image, status, max_participants)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'upcoming', 50)
        ''', (title, description, location, lat, lng, date, time, ngo_name, image))
        
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Proposal approved and drive created."})
        
    elif action == 'reject':
        conn.execute("UPDATE drive_proposals SET status = 'rejected' WHERE id = ?", (proposal_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Proposal rejected."})

    conn.close()
    return jsonify({"success": False, "message": "Invalid action"}), 400


@app.route('/api/auth/supabase-code-exchange', methods=['POST'])
def supabase_code_exchange():
    data = request.json or {}
    code = data.get('code')
    if not code:
        return jsonify({"success": False, "message": "Authorization code required"}), 400

    if not SUPABASE_URL or not SUPABASE_ANON_KEY:
        return jsonify({"success": False, "message": "Supabase not configured"}), 500

    host = request.host
    if 'swachha-city.vercel.app' in host or request.headers.get('X-Forwarded-Proto') == 'https':
        redirect_to = "https://swachha-city.vercel.app/auth/callback"
    else:
        redirect_to = "http://127.0.0.1:5000/auth/callback"

    verifier = session.pop('pkce_verifier', None)
    if not verifier:
        return jsonify({"success": False, "message": "PKCE session verification failed or expired."}), 400

    headers = {
        "apikey": SUPABASE_ANON_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": verifier,
        "redirect_uri": redirect_to
    }

    try:
        url = f"{SUPABASE_URL.rstrip('/')}/auth/v1/token"
        response = requests.post(url, headers=headers, json=payload, timeout=15)
        res_data = response.json()

        if response.status_code in (200, 201) and 'access_token' in res_data:
            user_info = res_data.get('user', {})
            email = user_info.get('email')
            if not email:
                return jsonify({"success": False, "message": "Email not found in Supabase user profile."}), 400
            email = email.lower()

            conn = get_db_connection()
            user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()

            if not user:
                username = email.split('@')[0]
                base_uname = username
                counter = 1
                while conn.execute('SELECT 1 FROM users WHERE username = ?', (username,)).fetchone():
                    username = f"{base_uname}{counter}"
                    counter += 1

                name = user_info.get('user_metadata', {}).get('name') or username.capitalize()
                dummy_pass = generate_password_hash(str(uuid.uuid4()))

                try:
                    conn.execute(
                        'INSERT INTO users (username, password, name, email, role, points) VALUES (?, ?, ?, ?, ?, ?)',
                        (username, dummy_pass, name, email, 'citizen', 0)
                    )
                    conn.commit()
                    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
                except Exception as db_err:
                    print(f"Error creating new Google OAuth user profile: {db_err}")

            conn.close()

            if user:
                session['username'] = user['username']
                session['role'] = user['role']
                session['name'] = user['name']
                redirect_url = url_for('admin_dashboard') if user['role'] == 'admin' else url_for('dashboard')
                return jsonify({"success": True, "redirect": redirect_url})

        msg = res_data.get('error_description') or res_data.get('msg') or res_data.get('message') or 'Code exchange failed'
        return jsonify({"success": False, "message": msg}), 400
    except Exception as e:
        print(f"Supabase code exchange exception: {e}")
        return jsonify({"success": False, "message": "Connection error communicating with Supabase Auth."}), 500


if __name__ == '__main__':
    # Auto-initialize database to ensure all tables (including donations) exist
    from init_db import init_db
    init_db()
    # Explicitly bind to localhost so the terminal link says http://localhost:5000
    app.run(host='localhost', debug=True, port=5000)
