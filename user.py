from data_base import get_cursor, init_db
import maskpass
from datetime import datetime
import tabulate
import smtplib, ssl, random, re


init_db()


def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def send_verification_email(receiver_email):
    otp = str(random.randint(100000, 999999))
    message = f"""Subject: Verify your account
              Your verification code is: {otp}"""

    sender_email = "naturalremedysystem@gmail.com"
    password = "yjlq ayph vgae fuwe"  

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, message)
    return otp


def user_module():
    while True:
        print("1: User Register")
        print("2: User Login")
        print("3: Exit")
        try:
            choice = int(input("Enter your choice (1-3): "))
            if choice == 1:
                user_register()
            elif choice == 2:
                user_login()
            elif choice == 3:
                print("Thank you for visiting Natural Remedies!")
                return
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")


def user_register():
    name = input("Enter your name : ")
    username = input("Enter a username : ")

    with get_cursor() as cur:
        cur.execute("SELECT 1 FROM users WHERE username = %s", (username,))
        if cur.fetchone():
            print("Username already exists! Please choose another one.")
            return

    while True:
        email = input("Enter your email : ")
        if is_valid_email(email):
            break
        else:
            print("Invalid email format. Try again.")

    with get_cursor() as cur:
        cur.execute("SELECT 1 FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            print("Email already exists! Please choose another one.")
            return

    while True:
        password = maskpass.askpass(prompt="Enter password (minimum 8 characters): ", mask="*")
        if len(password) < 8:
            print("Password must be at least 8 characters long.")
            continue
        re_password = maskpass.askpass(prompt="Enter the password again: ", mask="*")
        if password != re_password:
            print("Passwords do not match. Try again.")
            continue
        break

    otp_sent = send_verification_email(email)
    otp_entered = input("Enter the verification code sent to your email: ")
    if otp_sent != otp_entered:
        print("Verification failed. Registration aborted.")
        return

    with get_cursor(commit=True) as cur:
        cur.execute("""
            INSERT INTO users (name, username, email, password)
            VALUES (%s, %s, %s, %s)
            RETURNING id
        """, (name, username, email, password))
        user_id = cur.fetchone()['id']

    print(f"Successfully Registered! Your User ID is {user_id}")
    user_login()


def user_login():
    username = input("Enter username: ").strip()
    password = maskpass.askpass("Enter password: ", mask="*")

    with get_cursor() as cur:
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
    if user and user['password'] == password:
        print(f"\nWelcome back, {username}!")
        user_dashboard(user['id'], username)
    else:
        print("Invalid username or password!")


def user_dashboard(user_id, username):
    while True:
        print("\n=== User Dashboard ===")
        print("1: View Profile")
        print("2: Search Remedies")
        print("3: Back")
        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                view_profile(user_id, username)
            elif choice == 2:
                search_remedies(user_id, username)
            elif choice == 3:
                break
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")


def view_profile(user_id, username):
    with get_cursor() as cur:
        cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cur.fetchone()
    print("\n=== Profile Information ===")
    print(f"User ID: {user['id']}")
    print(f"Username: {user['username']}")
    print(f"Email: {user['email']}")

    while True:
        print("1: Favorites")
        print("2: Give Feedback")
        print("3: Return")
        print("4: Logout")
        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                favorites(user_id)
            elif choice == 2:
                give_feedback(username)
            elif choice == 3:
                return
            elif choice == 4:
                print("Logging out... \n")
                return
            else:
                print("Invalid choice. Please select 1-4.")
        except ValueError:
            print("Please enter a valid number.")


def give_feedback(username):
    print("\n=== Feedback Submission ===")
    feedback = input("Enter your feedback: ")

    with get_cursor(commit=True) as cur:
        cur.execute("""
            INSERT INTO feedback (username, feedback, date)
            VALUES (%s, %s, %s)
        """, (username, feedback, datetime.now()))

    print(f"Thank you {username}, for your feedback!")
    print("Feedback:", feedback)


def search_remedies(user_id, username):
    print("\n=== Search Remedies ===")
    print("1: Search by Category")
    print("2: Search by Name")
    print("3: Search by Remedy ID")
    print("4: Back to Main Menu")
    try:
        choice = int(input("Enter your choice (1-4): "))
        if choice == 1:
            search_by_category(user_id, username)
        elif choice == 2:
            search_by_name(user_id, username)
        elif choice == 3:
            search_by_id(user_id, username)
        elif choice == 4:
            return
        else:
            print("Invalid choice.")
    except ValueError:
        print("Please enter a valid number.")

def search_by_id(user_id, username):
    try:
        remedy_id = int(input("Enter Remedy ID to search: "))
    except ValueError:
        print("Invalid ID format.")
        return

    with get_cursor() as cur:
        cur.execute("SELECT * FROM remedies WHERE id = %s AND status = 'approved'", (remedy_id,))
        remedy = cur.fetchone()

    if not remedy:
        print("No remedy found with that ID.")
        return

    category = remedy['category']

    print(f"\n=== {category} Remedy Details ===")

    if category == 'Food':
        headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "Preparation"]
        table_data = [[
            str(remedy['id']),
            remedy['name'],
            (remedy['description'][:100] + '...') if remedy['description'] and len(remedy['description']) > 100 else remedy['description'],
            (remedy['ingredients'][:100] + '...') if remedy.get('ingredients') and len(remedy['ingredients']) > 100 else remedy.get('ingredients'),
            (remedy['benefits'][:100] + '...') if remedy['benefits'] and len(remedy['benefits']) > 100 else remedy['benefits'],
            (remedy['preparation'][:100] + '...') if remedy.get('preparation') and len(remedy['preparation']) > 100 else remedy.get('preparation')
        ]]
    elif category == 'Plants':
        headers = ["ID", "Name", "Description", "How to Grow", "Benefits"]
        table_data = [[
            str(remedy['id']),
            remedy['name'],
            (remedy['description'][:100] + '...') if remedy['description'] and len(remedy['description']) > 100 else remedy['description'],
            (remedy['how_to_grow'][:100] + '...') if remedy.get('how_to_grow') and len(remedy['how_to_grow']) > 100 else remedy.get('how_to_grow'),
            (remedy['benefits'][:100] + '...') if remedy['benefits'] and len(remedy['benefits']) > 100 else remedy['benefits']
        ]]
    else:  # Skin, Hair, Illness
        headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "How to Use"]
        table_data = [[
            str(remedy['id']),
            remedy['name'],
            (remedy['description'][:100] + '...') if remedy['description'] and len(remedy['description']) > 100 else remedy['description'],
            (remedy['ingredients'][:100] + '...') if remedy.get('ingredients') and len(remedy['ingredients']) > 100 else remedy.get('ingredients'),
            (remedy['benefits'][:100] + '...') if remedy['benefits'] and len(remedy['benefits']) > 100 else remedy['benefits'],
            (remedy['how_to_use'][:100] + '...') if remedy.get('how_to_use') and len(remedy['how_to_use']) > 100 else remedy.get('how_to_use')
        ]]

    print(tabulate.tabulate(table_data, headers=headers, tablefmt='fancy_grid'))

    with get_cursor() as cur:
        cur.execute("SELECT 1 FROM user_favorites WHERE user_id = %s AND remedy_id = %s", (user_id, remedy_id))
        is_favorited = cur.fetchone()

    if is_favorited:
        choice = input("This remedy is in your favorites. Do you want to unfavorite it? (y/n): ").strip().lower()
        if choice == "y":
            with get_cursor(commit=True) as cur:
                cur.execute("DELETE FROM user_favorites WHERE user_id = %s AND remedy_id = %s", (user_id, remedy_id))
            print("Removed from favorites.")
    else:
        choice = input("Do you want to add this remedy to favorites? (y/n): ").strip().lower()
        if choice == "y":
            with get_cursor(commit=True) as cur:
                cur.execute("INSERT INTO user_favorites (user_id, remedy_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (user_id, remedy_id))
            print("Added to favorites.")

def search_by_category(user_id, username):
    print("\nSelect Category:")
    print("1: Skin Care")
    print("2: Hair Care")
    print("3: Illness")
    print("4: Food")
    print("5: Plants")
    try:
        choice = int(input("Enter category number (1-5): "))
        categories = {1: 'Skin', 2: 'Hair', 3: 'Illness', 4: 'Food', 5: 'Plants'}
        if choice in categories:
            display_remedies({'category': categories[choice], 'status': 'approved'}, user_id, username)
        else:
            print("Invalid category number.")
    except ValueError:
        print("Please enter a valid number.")

def search_by_name(user_id, username):
    name = input("Enter remedy name to search: ")
    display_remedies({'name': name, 'status': 'approved'}, user_id, username)

def display_remedies(filters, user_id=None, username=None):
    sql = "SELECT * FROM remedies WHERE status = %s"
    params = [filters.get('status', 'approved')]
    if 'category' in filters:
        sql += " AND category = %s"
        params.append(filters['category'])
    if 'name' in filters:
        sql += " AND name ILIKE %s"
        params.append(f"%{filters['name']}%" )

    with get_cursor() as cur:
        cur.execute(sql, tuple(params))
        remedies_list = cur.fetchall()

    if not remedies_list:
        print("No remedies found.")
        return

    for category in ['Food', 'Plants', 'Skin', 'Hair', 'Illness']:
        category_remedies = [r for r in remedies_list if r['category'] == category]
        if category_remedies:
            print(f"\n=== {category} Remedies ===")
            if category == 'Food':
                headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "Preparation"]
                table_data = [[
                    str(r['id']),
                    r['name'],
                    (r['description'][:100] + '...') if r['description'] and len(r['description'])>100 else r['description'],
                    (r['ingredients'][:100] + '...') if r['ingredients'] and len(r['ingredients'])>100 else r['ingredients'],
                    (r['benefits'][:100] + '...') if r['benefits'] and len(r['benefits'])>100 else r['benefits'],
                    (r['preparation'][:100] + '...') if r['preparation'] and len(r['preparation'])>100 else r['preparation']
                ] for r in category_remedies]
            elif category == 'Plants':
                headers = ["ID", "Name", "Description", "How to Grow", "Benefits"]
                table_data = [[
                    str(r['id']),
                    r['name'],
                    (r['description'][:100] + '...') if r['description'] and len(r['description'])>100 else r['description'],
                    (r['how_to_grow'][:100] + '...') if r['how_to_grow'] and len(r['how_to_grow'])>100 else r['how_to_grow'],
                    (r['benefits'][:100] + '...') if r['benefits'] and len(r['benefits'])>100 else r['benefits']
                ] for r in category_remedies]
            else:
                headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "How to Use"]
                table_data = [[
                    str(r['id']),
                    r['name'],
                    (r['description'][:100] + '...') if r['description'] and len(r['description'])>100 else r['description'],
                    (r['ingredients'][:100] + '...') if r['ingredients'] and len(r['ingredients'])>100 else r['ingredients'],
                    (r['benefits'][:100] + '...') if r['benefits'] and len(r['benefits'])>100 else r['benefits'],
                    (r['how_to_use'][:100] + '...') if r['how_to_use'] and len(r['how_to_use'])>100 else r['how_to_use']
                ] for r in category_remedies]

            print(tabulate.tabulate(table_data, headers=headers, tablefmt='fancy_grid'))

    if user_id:
        remedy_id = input("\nEnter Remedy ID to favorite/unfavorite (or press Enter to skip): ").strip()
        if remedy_id:
            try:
                remedy_id = int(remedy_id)
                with get_cursor() as cur:
                    cur.execute("SELECT 1 FROM remedies WHERE id = %s", (remedy_id,))
                    if not cur.fetchone():
                        print("Invalid Remedy ID.")
                        return
                with get_cursor() as cur:
                    cur.execute("SELECT 1 FROM user_favorites WHERE user_id = %s AND remedy_id = %s", (user_id, remedy_id))
                    exists = cur.fetchone()
                if exists:
                    with get_cursor(commit=True) as cur:
                        cur.execute("DELETE FROM user_favorites WHERE user_id = %s AND remedy_id = %s", (user_id, remedy_id))
                    print("Removed from favorites.")
                else:
                    with get_cursor(commit=True) as cur:
                        cur.execute("INSERT INTO user_favorites (user_id, remedy_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (user_id, remedy_id))
                    print("Added to favorites.")
            except ValueError:
                print("Invalid Remedy ID format.")

def favorites(user_id):
    print("\n=== Your Favorite Remedies ===")
    with get_cursor() as cur:
        cur.execute("""
            SELECT r.id, r.name, r.category, r.benefits
            FROM remedies r
            JOIN user_favorites uf ON uf.remedy_id = r.id
            WHERE uf.user_id = %s
        """, (user_id,))
        remedies_list = cur.fetchall()

    if not remedies_list:
        print("You don't have any favorites yet.")
        return

    headers = ["ID", "Name", "Category", "Benefits"]
    table_data = [[
        str(r['id']),
        r['name'],
        r['category'],
        (r['benefits'][:80] + "...") if r['benefits'] and len(r['benefits']) > 80 else r['benefits']
    ] for r in remedies_list]
    print(tabulate.tabulate(table_data, headers=headers, tablefmt='fancy_grid'))
    remedy_id = input("\nEnter Remedy ID to unfavorite (or press Enter to skip): ").strip()
    if remedy_id:
        try:
            remedy_id = int(remedy_id)
            with get_cursor() as cur:
                cur.execute("SELECT 1 FROM user_favorites WHERE user_id = %s AND remedy_id = %s", (user_id, remedy_id))
                exists = cur.fetchone()
            if exists:
                with get_cursor(commit=True) as cur:
                    cur.execute("DELETE FROM user_favorites WHERE user_id = %s AND remedy_id = %s", (user_id, remedy_id))
                print("Removed from favorites.")
            else:
                print("That remedy is not in your favorites.")
        except ValueError:
            print("Invalid Remedy ID format.")


if __name__ == '__main__':
    user_module()
