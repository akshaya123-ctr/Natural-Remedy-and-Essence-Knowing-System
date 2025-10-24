from data_base import get_cursor, init_db
import maskpass
from tabulate import tabulate

init_db()

admin_email = "naturals@gmail.com"
admin_password = "naturals12"

def admin_login():
    email = input("Enter email: ")
    password = maskpass.askpass(prompt="Enter password: ", mask="*")
    if email == admin_email and password == admin_password:
        print("Login Successful")
        admin_menu()
    else:
        print("Access Denied")

def admin_module():
    admin_login()

def admin_menu():
    while True:
        print("1: Remedies Field")
        print("2: Experts Field")
        print("3: User Field")
        print("4: Logout")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            remedy()
        elif choice == "2":
            expert()
        elif choice == "3":
            user()
        elif choice == "4":
            break
        else:
            print("Invalid option.")


def remedy():
    while True:
        print("1: View All Remedies")
        print("2: View Pending Remedies")
        print("3: Approve Remedy")
        print("4: View Approved Remedies")
        print("5: Delete Remedy")
        print("6: Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            view_remedy()
        elif choice == "2":
            view_pending_remedies()
        elif choice == "3":
            approve_remedy()
        elif choice == "4":
            approved_remedies()
        elif choice == "5":
            delete_remedy()
        elif choice == "6":
            break
        else:
            print("Invalid option.")

def view_remedy():
    print("\nSelect category:")
    print("1: Food")
    print("2: Plants")
    print("3: SkinCare")
    print("4: HairCare")
    print("5: Illness")
    print("6: Exit")

    categories = {1: 'Food', 2: 'Plants', 3: 'Skin', 4: 'Hair', 5: 'Illness'}
    try:
        select = int(input("Enter choice: "))
    except ValueError:
        return
    if select == 6:
        return
    if select not in categories:
        return

    chosen_category = categories[select]
    with get_cursor() as cur:
        cur.execute("SELECT * FROM remedies WHERE category = %s", (chosen_category,))
        remedies = cur.fetchall()
    if not remedies:
        print(f"No remedies found in {chosen_category}")
        return

    table, headers = [], []
    for r in remedies:
        cat = r['category']
        if cat == 'Food':
            headers = ["Remedy ID", "Name", "Description", "Ingredients", "Benefits", "Preparation", "Status"]
            table.append([str(r['id']), r['name'], r['description'], r['ingredients'],
                          r['benefits'], r['preparation'], r['status']])
        elif cat == 'Plants':
            headers = ["Remedy ID", "Name", "Description", "How to Grow", "Benefits", "Status"]
            table.append([str(r['id']), r['name'], r['description'],
                          r['how_to_grow'], r['benefits'], r['status']])
        else:
            headers = ["Remedy ID", "Name", "Description", "Ingredients", "Benefits",
                       "Preparation", "How to Use", "Status"]
            table.append([str(r['id']), r['name'], r['description'], r['ingredients'],
                          r['benefits'], r['preparation'], r['how_to_use'], r['status']])
    print(tabulate(table, headers=headers, tablefmt='fancy_grid'))

def view_pending_remedies():
    with get_cursor() as cur:
        cur.execute("SELECT id, name, category FROM remedies WHERE status = 'pending'")
        remedies = cur.fetchall()
    if not remedies:
        print("No pending remedies.")
        return
    table = [[str(r['id']), r['name'], r['category']] for r in remedies]
    print(tabulate(table, headers=["Remedy ID", "Name", "Category"], tablefmt='fancy_grid'))

def approve_remedy():
    view_pending_remedies()
    rid = input("Enter Remedy ID to approve (or cancel): ").strip()
    if rid.lower() == "cancel":
        return
    try:
        rid = int(rid)
    except ValueError:
        print("Invalid Remedy ID format.")
        return
    with get_cursor(commit=True) as cur:
        cur.execute("UPDATE remedies SET status = 'approved' WHERE id = %s", (rid,))
        if cur.rowcount:
            print('Remedy approved.')
        else:
            print('No remedy found.')

def approved_remedies():
    with get_cursor() as cur:
        cur.execute("SELECT id, name, category FROM remedies WHERE status = 'approved'")
        remedies = cur.fetchall()
    if not remedies:
        print("No approved remedies.")
        return
    table = [[str(r['id']), r['name'], r['category']] for r in remedies]
    print(tabulate(table, headers=["Remedy ID", "Name", "Category"], tablefmt='grid'))

def delete_remedy():
    view_remedy()
    rid = input("Enter Remedy ID to delete (or cancel): ").strip()
    if rid.lower() == "cancel":
        return
    try:
        rid = int(rid)
    except ValueError:
        print("Invalid Remedy ID format.")
        return
    with get_cursor(commit=True) as cur:
        cur.execute("DELETE FROM remedies WHERE id = %s", (rid,))
        if cur.rowcount:
            print('Remedy deleted.')
        else:
            print('No remedy found.')


def expert():
    while True:
        print("1: View Experts")
        print("2: Approve Expert")
        print("3: Remove Expert")
        print("4: Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            view_experts()
        elif choice == "2":
            approve_expert()
        elif choice == "3":
            remove_expert()
        elif choice == "4":
            break
        else:
            print("Invalid option.")

def view_experts():
    with get_cursor() as cur:
        cur.execute("SELECT id, name, username, email, is_verified, is_approved FROM experts")
        experts = cur.fetchall()
    if not experts:
        print("No experts found.")
        return
    table = [[str(e['id']), e.get('name','N/A'), e.get('username'), e.get('email','N/A'),
              e.get('is_verified'), e.get('is_approved')] for e in experts]
    print(tabulate(table, headers=["Expert ID", "Name","Username","Email","Verified","Approved"], tablefmt='fancy_grid'))

def approve_expert():
    with get_cursor() as cur:
        cur.execute("SELECT id, name, username, email, is_verified, is_approved FROM experts WHERE is_approved = FALSE")
        experts = cur.fetchall()
    if not experts:
        print("No experts found.")
        return
    table = [[str(e['id']), e.get('name','N/A'), e.get('username','N/A'), e.get('email','N/A'),
             e.get('is_verified', False), e.get('is_approved', False)] for e in experts]
    print(tabulate(table, headers=["Expert ID", "Name", "Username", "Email", "Verified", "Approved"], tablefmt='fancy_grid'))

    eid = input("Enter Expert ID to approve (or cancel): ").strip()
    if eid.lower() == "cancel":
        return
    try:
        eid = int(eid)
    except ValueError:
        print("Invalid Expert ID format.")
        return
    with get_cursor(commit=True) as cur:
        cur.execute("UPDATE experts SET is_approved = TRUE WHERE id = %s", (eid,))
        if cur.rowcount:
            print('Expert approved successfully.')
        else:
            print('No expert found with that ID or already approved.')

def remove_expert():
    view_experts()
    eid = input("Enter Expert ID to remove (or cancel): ").strip()
    if eid.lower() == "cancel":
        return
    try:
        eid = int(eid)
    except ValueError:
        print("Invalid Expert ID format.")
        return
    with get_cursor(commit=True) as cur:
        cur.execute("DELETE FROM experts WHERE id = %s", (eid,))
        if cur.rowcount:
            print('Expert removed.')
        else:
            print('No expert found.')

def user():
    while True:
        print("1: View Users")
        print("2: Remove User")
        print("3: View Feedbacks")
        print("4: Back")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            view_users()
        elif choice == "2":
            remove_user()
        elif choice == "3":
            view_feedbacks()
        elif choice == "4":
            break
        else:
            print("Invalid option.")

def view_users():
    with get_cursor() as cur:
        cur.execute("SELECT id, name, username, email FROM users")
        users = cur.fetchall()
    if not users:
        print("No users found.")
        return
    table = [[str(u['id']), u.get('name','N/A'), u.get('username','N/A'), u.get('email','N/A')] for u in users]
    print(tabulate(table, headers=["User ID", "Name", "Username", "Email"], tablefmt='fancy_grid'))

def remove_user():
    view_users()
    uid = input("Enter User ID to remove (or cancel): ").strip()
    if uid.lower() == "cancel":
        return
    try:
        uid = int(uid)
    except ValueError:
        print("Invalid User ID format.")
        return
    with get_cursor(commit=True) as cur:
        cur.execute("DELETE FROM users WHERE id = %s", (uid,))
        if cur.rowcount:
            print('User removed.')
        else:
            print('No user found.')

def view_feedbacks():
    with get_cursor() as cur:
        cur.execute("SELECT id, username, feedback FROM feedback")
        feedbacks = cur.fetchall()
    if not feedbacks:
        print("No feedbacks found.")
        return
    table = [[str(f['id']), f.get('username','N/A'), f.get('feedback','N/A')] for f in feedbacks]
    print(tabulate(table, headers=["Feedback ID", "Username", "Feedback"], tablefmt='fancy_grid'))
