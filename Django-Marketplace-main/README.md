# Django Marketplace App

This Repo contains a simple "Marketplace" application developed using the Django Framework.

this is a example image of the Main page and the Product page : 

<img src="imgs/main-page.png" alt="main-page Page" width="600px" />

<img src="imgs/view-item.png" alt="Product Page" width="600px" />

## Application Features :

### 1. **User Authentication and Profiles**
   - **User Registration and Login**: Allow users to sign up, log in, and manage their accounts.

  <img src="imgs/login.png" alt="Login Page" width="450px" /> <img src="imgs/registration.png" alt="Registration Page" width="450px" />

   - **Profile Management**: Users can be able to edit their profiles.

     <img src="imgs/edit-profile.png" alt="edit-profile Page" width="500px" />

### 2. **Product Management**
   - **Product Listings**: Sellers can create, update, and delete their product listings.

     <img src="imgs/new-item.png" alt="Product Listings Page" width="600px" />
     
   - **Product Categories**: Organize products into categories and subcategories for easier browsing.

### 3. **Search and Filtering**
   - **Search Bar**: Enable users to search for products by keywords.
   - **Filters by Categories**: Filter products by categories.

  <img src="imgs/browse.png" alt="Search and Filtering Page" width="600px" />

### 4. **Seller Management**
   - **Seller Dashboard**: Sellers can manage their listings, view sales, and track performance.

  <img src="imgs/dashboard.png" alt="dashboard Page" width="600px" />

### 5. **Messaging System**
   - **Buyer-Seller Communication**: Enable direct messaging between buyers and sellers.

<img src="imgs/inbox.png" alt="dashboard Page" width="500px" /> <img src="imgs/conversation.png" alt="dashboard Page" width="500px" />

## Upcoming Features :

### **Shopping Cart and Checkout**
   - **Add to Cart**: Allow users to add products to a shopping cart for later purchase.
   - **Cart Management**: Enable users to view and modify items in their cart.
   - **Checkout Process**: Streamlined process for users to purchase products.
   - **Payment Integration**: Integrate with payment gateways (e.g., Stripe, PayPal) for secure transactions.
   - **Order Confirmation**: Send order confirmation emails to users.

### **Order Management**
   - **Order Tracking**: Allow users to track the status of their orders.
   - **Order History**: Enable users to view their past orders and reorder items if desired.

### **User Reviews and Ratings**
   - **Product Reviews**: Allow buyers to leave reviews and ratings for products they've purchased.
   - **Seller Ratings**: Enable buyers to rate sellers based on their experience.

### **Wishlist**
   - **Save for Later**: Allow users to save products they’re interested in for future purchase.

### **Notifications**
   - **Email Notifications**: Notify users and sellers about important events, such as new messages, orders, or updates.
   - **In-app Notifications**: Real-time notifications for orders, messages, and seller updates.

### **Promotions and Discounts**
   - **Coupons and Discount Codes**: Offer promotional codes and discounts to encourage sales.
   - **Featured Products**: Highlight special deals or featured products on the homepage.

### **Advanced Search and Filtering**
   - **Search by Price Range**: Allow users to filter products within a specific price range.
   - **Search by Ratings**: Enable users to filter products based on customer ratings.
   - **Sort Options**: Add options to sort products by price, popularity, or newest first.


## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8+ installed on your machine
- Git for version control

### 1. Download and Setup

Clone the repository:
```bash
git clone https://github.com/drisskhattabi6/Django-Marketplace.git
cd Django-Marketplace
```

### 2. Install Dependencies

Install required packages:
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Copy the environment template and configure:
```bash
cp .env.example .env
```

Edit the `.env` file with your settings:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Email Configuration (Optional)
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
```

### 4. Database Setup

Apply migrations to set up the database:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Static Files

Collect static files:
```bash
python manage.py collectstatic
```

### 6. Create Admin User

Create a superuser account:
```bash
python manage.py createsuperuser
```

### 7. Run the Server

Start the development server:
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your web browser to access the marketplace.

## ✨ Recent Improvements

This codebase has been significantly enhanced with the following improvements:

### 🔒 Security Enhancements
- **Environment Variables**: Sensitive settings moved to `.env` file
- **CORS Support**: Added cross-origin resource sharing headers
- **Security Headers**: Enhanced security with HSTS, XSS protection
- **Input Validation**: Comprehensive form and model validation

### 🚀 Performance Optimizations
- **Database Optimization**: Added indexes and query optimizations
- **Caching**: Implemented page-level caching for better performance
- **Pagination**: Enhanced pagination with sorting options
- **Efficient Queries**: Reduced N+1 queries with select_related/prefetch_related

### 📝 Code Quality
- **Type Hints**: Added comprehensive type annotations
- **Documentation**: Enhanced docstrings and comments
- **Error Handling**: Robust error handling with logging
- **Code Structure**: Improved organization and maintainability

### 🎨 User Experience
- **Enhanced Forms**: Bootstrap 5 integration with Crispy Forms
- **Better Validation**: Client and server-side validation
- **User Feedback**: Improved messaging and error feedback
- **Modern UI**: Enhanced styling and responsive design

### 🛠️ Technical Improvements
- **Dependencies**: Updated requirements.txt with version pinning
- **Logging**: Structured logging configuration
- **Cross-Platform**: Fixed Windows compatibility issues
- **Model Enhancements**: Added new fields and constraints

For detailed information about all improvements, see [IMPROVEMENTS.md](IMPROVEMENTS.md).

## 🔧 Configuration Options

### Email Settings
Configure email in your `.env` file for password reset functionality:
```env
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Production Settings
For production deployment:
```env
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
SECRET_KEY=your-super-secret-production-key
```

## Contributing to the Project

You're welcome to contribute to this project! If you'd like to make changes or improvements, here's how you can do it:

1. **Fork the Repository:** Start by forking this repository to create your own copy.

2. **Make Your Changes:** Edit the project as needed. Whether it's fixing a bug, adding a feature, or improving documentation, your contributions are appreciated!

3. **Create a Pull Request:** Once you've made your changes, submit a pull request to merge your modifications into the main project. Please provide a brief description of what you've changed.

4. **Review and Merge:** After reviewing the pull request, it can be merged into the main project.

----

Feel free to explore the project and customize it according to your requirements. If you encounter any issues or have any questions, don't hesitate to reach out!
