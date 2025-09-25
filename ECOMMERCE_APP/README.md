# Mini E-Commerce (Excel-based)

## Overview
Flask demo e-commerce app using Excel as a simple datastore.

## Setup
1. Create virtual env: `python -m venv venv`
2. Activate: Windows `venv\Scripts\activate`, mac/linux `source venv/bin/activate`
3. Install: `pip install -r requirements.txt`
4. Run: `python app.py` (or `flask run` after `set FLASK_APP=app.py`)
5. On first run `data_new.xlsx` will be created with example admin and seller accounts.

## Default accounts
- admin / adminpass (Admin)
- seller / sellerpass (Seller)

## Notes
- Excel is not suitable for concurrent production workloads.
- This demo supports password hashing for user registrations; default accounts are plaintext for quick testing.
