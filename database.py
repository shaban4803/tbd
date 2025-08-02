import re
from contextlib import contextmanager
from database.connectionfile import get_connection

def get_database_cursor():
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield conn, cur
        conn.commit()
    finally:
        cur.close()
        conn.close()

def get_unprocessed_linkedin_profiles(limit=5):
    with get_database_cursor() as (conn, cur):
        cur.execute('''
            SELECT "Id", "LinkedIn"
            FROM "Staging"."People"
            WHERE "Status" = FALSE AND "LinkedIn" IS NOT NULL
            ORDER BY "CreatedAt" ASC
            LIMIT %s
        ''', (limit,))
        return cur.fetchall()

def save_email_to_database(email, people_id):
    if not is_valid_email(email):
        return
    
    if email_already_exists(email, people_id):
        return
        
    company_id = get_company_id_for_person(people_id)
    
    with get_database_cursor() as (conn, cur):
        cur.execute('''
            INSERT INTO "Staging"."Email"
            ("Email", "PeopleId", "CompanyId", "UUID", "CreatedAt", "UpdatedAt")
            VALUES (%s, %s, %s, uuid_generate_v4(), CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ''', (email, people_id, company_id))

def save_phone_to_database(phone, people_id):
    if not is_valid_phone(phone):
        return
    
    phone = phone.strip()
    if phone_already_exists(phone, people_id):
        return
        
    company_id = get_company_id_for_person(people_id)
    
    with get_database_cursor() as (conn, cur):
        cur.execute('''
            INSERT INTO "Staging"."Contact"
            ("ContactNumber", "PeopleId", "CompanyId", "UUID", "CreatedAt", "UpdatedAt")
            VALUES (%s, %s, %s, uuid_generate_v4(), CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ''', (phone, people_id, company_id))

def mark_profile_as_processed(people_id):
    with get_database_cursor() as (conn, cur):
        cur.execute('UPDATE "Staging"."People" SET "Status" = TRUE WHERE "Id" = %s', (people_id,))

def is_valid_email(email):
    if not email:
        return False
    return bool(re.match(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", email))

def is_valid_phone(phone):
    if not phone:
        return False
    return len(phone.strip()) >= 7

def email_already_exists(email, people_id):
    with get_database_cursor() as (conn, cur):
        cur.execute('''
            SELECT COUNT(*) FROM "Staging"."Email"
            WHERE "Email" = %s AND "PeopleId" = %s
        ''', (email, people_id))
        return cur.fetchone()[0] > 0

def phone_already_exists(phone, people_id):
    with get_database_cursor() as (conn, cur):
        cur.execute('''
            SELECT COUNT(*) FROM "Staging"."Contact"
            WHERE "ContactNumber" = %s AND "PeopleId" = %s
        ''', (phone, people_id))
        return cur.fetchone()[0] > 0

def get_company_id_for_person(people_id):
    with get_database_cursor() as (conn, cur):
        cur.execute('SELECT "CompanyId" FROM "Staging"."People" WHERE "Id" = %s', (people_id,))
        result = cur.fetchone()
        return result[0] if result else None