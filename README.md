
# Blood Bank Management System

![Maintained By](https://img.shields.io/badge/Maintained%20By-Sahana%20B%20S-red)

**Developed and customized by Sahana B S**

Original project reference: Sumit Kumar.

---

## Screenshots

### Homepage
![Homepage](static/screenshot/homepage.png)

### Admin Dashboard
![Admin Dashboard](static/screenshot/admindashboard.png)

### Blood Donation
![Blood Donation](static/screenshot/blooddonation.png)

### Blood Request
![Blood Request](static/screenshot/bloodrequest.png)

### Logout
![Logout](static/screenshot/logout.png)

---

## Functions

### Admin
- Create an admin account using the following command:
```bash
py manage.py createsuperuser
```
- View blood units available for each blood group.
- View the number of donors and blood requests.
- View, update and delete donor details.
- View, update and delete patient details.
- Approve or reject blood donation requests.
- Approved donations are added to the blood stock.
- Approve or reject blood requests.
- Approved blood requests reduce the available blood stock.
- View blood request history.
- Update the units of individual blood groups.

### Donor
- Create an account by providing basic details.
- Donate blood after registration.
- Blood is added to stock only after admin approval.
- View donation history and request status.
- Request blood from available stock.
- View blood request history.
- View pending, approved and rejected requests on the dashboard.

**Note:** Donors can both donate blood and request blood.

### Patient
- Create an account without admin approval.
- Log in after successful registration.
- View blood request statistics on the dashboard.
- Request a specific blood group and quantity.
- View blood request history and status.

---

## Technologies Used

- Python
- Django
- HTML
- CSS
- JavaScript
- SQLite

---

## How to Run This Project

### 1. Install Python

Install Python and select the **Add Python to PATH** option during installation.

### 2. Download the project

Clone the repository:

```bash
git clone https://github.com/sahanabs1918/Blood-Bank-Management-System.git
```

### 3. Open the project folder

```bash
cd Blood-Bank-Management-System
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Create an administrator account

```bash
python manage.py createsuperuser
```

### 7. Run the server

```bash
python manage.py runserver
```

### 8. Open the application

Visit this URL in your browser:

```text
http://127.0.0.1:8000/
```

---

## Feedback

Suggestions and feedback are welcome.

---

**Project maintained and customized by Sahana B S.**
