# Project Title
E-Court Case Scraper for all High courts of India.

# Overview 
This project is a Flask-based web application that allows users to fetch and view case details of all the high courts from the official eCourt portal of India.
It automates the retrieval of case information using Selenium WebDriver, parses relevant details, stores the results in a SQLite database, and displays them on a clean UI.

# Objectives 
- Build an interactive web interface for case lookup.
- Fetch and parse case details like:
- Parties’ names
- Filing date
- Next hearing date
- Case status
- Judgement/order links
- Store queries and results in a database.
- Handle invalid or unavailable cases via try catch block.

# Installation & Setup

## Clone the Repository
```
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```
## Create a Virtual Environment
```
python -m venv venv
venv\Scripts\activate 
```
## Install Dependencies
```
pip install -r requirements.txt
```
## Run the Application
```
python main.py
```
