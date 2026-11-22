# IT Services - Enterprise Web Application

A full-stack enterprise web application built with **Python**, **Django**, **Bootstrap 5**, **SQLite**, **Gmail SMTP**, and **Razorpay Payment Gateway**, implementing all requirements specified in the **360 IT Hub Task Round Assessment**.

---

## 🚀 Key Features & Requirements Matrix

| Requirement from Assessment PDF | Implementation Status & Details |
|---|---|
| **1. Django Project Setup** | Configured `IT Services` (`it_services`) project with modular apps: `accounts`, `services`, and `subscriptions`. |
| **2. Superuser & Admin Panel** | Default admin created (`admin` / `adminpassword123`) with registered models, custom list displays, filters, and actions. |
| **3. Home Page with HTML & Bootstrap** | Responsive, polished Bootstrap 5 home page showcasing hero section, active service catalog, and quick actions. |
| **4. Gmail SMTP Email Configuration** | Full SMTP configuration in `settings.py` via environment variables (`.env`). Sends HTML-formatted OTP emails with graceful fallback logging for testing environments. |
| **5. User Registration with Email OTP** | Anonymous users fill registration form -> 6-digit OTP generated & sent to email -> redirected to OTP verification page -> user registered upon valid OTP entry. |
| **6. User Authentication (Login/Logout/Session)** | Session-based authentication with dual login (username or email), session persistence, and secure logout. |
| **7. Restricted Home Page** | Unauthenticated visitors attempting to access the Home page (`/`) are automatically redirected to the Login page (`/login/`). |
| **8. Service Model** | Fields: `Service Name`, `Payment Terms`, `Service Price`, `Service Package`, `Service Tax` (GST %), `Service Image`, `Active` checkbox, and computed GST totals. |
| **9. Complete CRUD for Services** | **a.** Create Service (`/services/create/` with button on Home view)<br>**b.** Single Service view (`/services/<id>/`)<br>**c.** Update Service (`/services/<id>/update/` with button in Single view)<br>**d.** Delete Service (`/services/<id>/delete/` with button in Single view)<br>**e.** Services directory list view (`/services/`). |
| **10. Services Displayed on Home View** | Home page lists services with limited details (Image, Package, Payment Terms, Price, Net Price with GST). |
| **11. Active / Inactive Checkbox Toggle** | Only services with `Active = True` are displayed on the Home page. Inactive services are hidden from Home view. |
| **12. "Buy" Button on Home View** | Each active service features a prominent "Buy" button navigating directly to the Subscription page. |
| **13. Subscription Page with Address & GST** | Displays itemized Net Price, GST percentage, calculated GST amount, total price, and billing address form with a "Subscribe" button. |
| **14. Razorpay Test Payment API** | Integrated with Razorpay test keys (`rzp_test_e664V0FP0zQy7N` / `QdnuRxUHrPGeiJc9lDTXYPO7`). Creates orders via Razorpay API and triggers the Checkout modal. |
| **15. Payment Callback Function** | Configured callback view (`/payment/callback/`) that verifies payment signatures using the Razorpay SDK and handles success/failure states. |
| **16. Subscription Model & Order Tracking** | Persists order ID, payment ID, signature, billing address, net amount, GST, and full transaction payload in the database. |

---

## 🛠️ Technology Stack

- **Backend:** Python 3.14+, Django 6.1.x
- **Database:** SQLite 3
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons
- **Email Service:** Django Mail API + Gmail SMTP (TLS 587)
- **Payment Processing:** Official Razorpay Python SDK & Razorpay Checkout.js
- **Environment Management:** `python-dotenv`

---

## 📂 Project Structure

```
IT_Services/
├── .env                         # Environment variables (Razorpay keys, Gmail SMTP, Secret Key)
├── .env.example                 # Example configuration template
├── manage.py                    # Django management script
├── requirements.txt             # Project dependencies
├── create_superuser.py          # Automated superuser initialization script
├── populate_services.py         # Seed script with realistic services & sample images
├── it_services/                 # Project core configuration
│   ├── settings.py              # Settings with .env loading & SMTP/Razorpay config
│   ├── urls.py                  # Root URL dispatcher
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                    # User authentication & Email OTP verification app
│   ├── models.py                # EmailOTP model
│   ├── forms.py                 # Registration, OTP verification & Login forms
│   ├── views.py                 # register, verify_otp, resend_otp, login, logout views
│   ├── utils.py                 # OTP generation & email dispatching
│   ├── admin.py                 # Admin registration for EmailOTP
│   ├── urls.py
│   └── tests.py
├── services/                    # Service catalog & CRUD management app
│   ├── models.py                # Service model with Active checkbox & GST calculations
│   ├── forms.py                 # ServiceForm
│   ├── views.py                 # home_view, list, detail, create, update, delete views
│   ├── admin.py                 # ServiceAdmin with list_editable for active status
│   ├── urls.py
│   └── tests.py
├── subscriptions/               # Subscriptions & Razorpay payment integration app
│   ├── models.py                # Subscription model with order and transaction details
│   ├── forms.py                 # Billing address form
│   ├── views.py                 # subscribe_view, payment_callback, success, failure
│   ├── admin.py                 # SubscriptionAdmin
│   ├── urls.py
│   └── tests.py
├── templates/                   # Reusable Jinja/Django templates
│   ├── base.html                # Master layout
│   ├── includes/                # Navbar, footer, flash alerts
│   ├── accounts/                # login.html, register.html, verify_otp.html
│   ├── services/                # home.html, service_list.html, service_detail.html, etc.
│   └── subscriptions/           # subscribe.html, payment_checkout.html, payment_success.html, etc.
├── static/
│   └── css/style.css            # Custom CSS styles
└── media/
    └── services/                # Service images
```

---

## ⚡ Quick Start Guide

### 1. Configure Credentials (.env)
The `.env` file is already populated with the Razorpay test keys from the assignment PDF:
```env
# Gmail SMTP
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_16_char_google_app_password

# Razorpay Test Credentials (from 360 IT Hub PDF)
RAZORPAY_KEY_ID=rzp_test_e664V0FP0zQy7N
RAZORPAY_KEY_SECRET=QdnuRxUHrPGeiJc9lDTXYPO7
```
*(Note: If Gmail credentials are not set, the OTP is automatically logged to the terminal console so registration testing proceeds without interruption).*

### 2. Apply Migrations & Create Superuser
```powershell
python manage.py makemigrations
python manage.py migrate
python create_superuser.py
```
**Default Superuser Credentials:**
- **Username:** `admin`
- **Password:** `adminpassword123`
- **Email:** `admin@360ithub.com`

### 3. Seed Realistic Services Data
```powershell
python populate_services.py
```
This seeds 6 services (5 active and 1 inactive to test the active/inactive home page toggle).

### 4. Run Automated Test Suite
```powershell
python manage.py test
```
All 17 automated tests verify user registration, OTP generation, home page restriction, CRUD operations, Active toggle filtering, GST math, Razorpay order creation, callback handling, and database persistence.

### 5. Start Development Server
```powershell
python manage.py runserver
```
Visit:
- **Application Home:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Admin Panel:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## 🔍 How to Test Every Feature Step-by-Step

1. **Authentication Gate:**
   - Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in an incognito window. You will be redirected to `/login/`.
2. **Registration with Email OTP:**
   - Click "Register with Email OTP" or go to `/register/`.
   - Fill in your username, email, and password.
   - Click "Register & Send OTP". You are redirected to `/verify-otp/`.
   - Enter the 6-digit OTP sent to your email (or displayed in the server terminal log).
   - Upon successful verification, your user is created and automatically logged in!
3. **Home View & Active/Inactive Services:**
   - The Home page displays active services. Note that the seeded service *"Database Performance Tuning & DR Recovery"* has `Active` unchecked, so it is hidden from the Home page.
   - Go to "All Services" or `/services/` to view all services and verify the inactive badge.
4. **CRUD Operations:**
   - Click **"Create Service"** on the home page header to add a new service.
   - Click on any service to view its **Single Service View**.
   - Click the **"Update"** button in the single service view to edit pricing, package, or active toggle.
   - Click the **"Delete"** button to delete a service after confirmation.
5. **Subscription & GST Calculation:**
   - Click **"Buy Now"** on any service card.
   - The Subscription page displays the Net Price, GST %, GST amount, and Total Price.
   - Enter your billing address and click **"Subscribe & Pay"**.
6. **Razorpay Payment & Callback Verification:**
   - Razorpay Checkout modal appears with the exact amount in INR.
   - Complete the test payment (or use the simulated local callback button).
   - The callback verifies the signature, marks the subscription as `Success`, saves the transaction details, and displays an itemized tax invoice receipt!
#   I T - S E R V I C E _ M A N A G E M E N T  
 