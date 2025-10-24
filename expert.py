from data_base import get_cursor, init_db
import maskpass
import smtplib, ssl, random, re
from tabulate import tabulate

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

def expert_module():
    while True:
        print("1: Register")
        print("2: Login")
        print("3: Exit")
        choice = int(input("Enter your choice: "))
        if choice == 1:
            expert_register()
        elif choice == 2:
            expert_login()
        elif choice == 3:
            print("Exiting...")
            return
        else:
            print("Enter a valid choice")

def expert_register():
    name = input("Enter your name : ")
    username = input("Enter a username : ")
    with get_cursor() as cur:
        cur.execute("SELECT 1 FROM experts WHERE username = %s", (username,))
        if cur.fetchone():
            print("Username already exists! Please choose another one.")
            return
    while True:
        email = input("Enter your email : ")
        if not is_valid_email(email):
            print("Invalid email format. Try again.")
            continue
        with get_cursor() as cur:
            cur.execute("SELECT 1 FROM experts WHERE email = %s", (email,))
            if cur.fetchone():
                print("Email already exists! Please choose another one.")
                continue
        break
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
            INSERT INTO experts (name, username, email, password, is_verified, is_approved)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (name, username, email, password, True, False))
        expert_id = cur.fetchone()['id']
    print(f"Successfully Registered. Your Expert ID is {expert_id}. Waiting for admin approval.")

def expert_login():
    print("Login")
    username = input("Enter your username: ")
    password = maskpass.askpass(prompt="Enter the password: ", mask="*")
    with get_cursor() as cur:
        cur.execute("SELECT * FROM experts WHERE username = %s", (username,))
        expert = cur.fetchone()
    if not expert or expert['password'] != password:
        print("Invalid username or password")
        return
    if not expert.get('is_approved'):
        print("Your account is pending admin approval. You cannot login yet.")
        return
    print(f"Welcome {expert['name']}")
    expert_menu(expert['id'])

def expert_menu(expert_id):
    while True:
        print("Share your remedies")
        print("1: Add Essence or Remedy")
        print("2: View remedy")
        print("3: Delete Remedy")
        print("4: Edit remedy")
        print("5: Exit")
        select = int(input("Enter the choice: "))
        if select == 1:
            add_remedy(expert_id)
        elif select == 2:
            view_remedy(expert_id)
        elif select == 3:
            delete_remedy(expert_id)
        elif select == 4:
            edit_remedy(expert_id)
        elif select == 5:
            print("Exiting expert menu...")
            break
        else:
            print("Enter a valid choice")

def add_remedy(expert_id):
    print("\nAdd Essence or Remedy")
    catnum = int(input("1: Skin Care \n2: Hair Care \n3: Illness \n4: Food \n5: Plants\nEnter category number: "))
    if catnum == 1:
        category = "Skin"
    elif catnum == 2:
        category = "Hair"
    elif catnum == 3:
        category = "Illness"
    elif catnum == 4:
        category = "Food"
    elif catnum == 5:
        category = "Plants"
    else:
        print("Invalid category")
        return
    name = input("Enter name of the remedy or essence: ")
    description = input("Write a small description or use of this product: ")

    if category == "Food":
        ingredients = input("Enter ingredients (comma-separated): ")
        benefits = input("Enter health benefits: ")
        preparation = input("Enter preparation steps: ")
        how_to_use = None
        how_to_grow = None
    elif category == "Plants":
        how_to_grow = input("How to grow the plant: ")
        benefits = input("Enter the benefit of this plant: ")
        ingredients = None
        preparation = None
        how_to_use = None
    else:
        ingredients = input("Enter ingredients (comma-separated): ")
        benefits = input("Enter benefits: ")
        preparation = input("Enter preparation steps: ")
        how_to_use = input("How to use: ")
        how_to_grow = None

    with get_cursor(commit=True) as cur:
        cur.execute("""
            INSERT INTO remedies (expert_id, category, name, description, ingredients, benefits, preparation, how_to_use, how_to_grow, status)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            RETURNING id
        """, (expert_id, category, name, description, ingredients, benefits, preparation, how_to_use, how_to_grow, 'pending'))
        remedy_id = cur.fetchone()['id']
    print(f"Remedy added with ID {remedy_id} and waiting for admin approval.")

def view_remedy(expert_id):
    with get_cursor() as cur:
        cur.execute("SELECT * FROM remedies WHERE expert_id = %s", (expert_id,))
        remedies = cur.fetchall()
    found = False
    for r in remedies:
        found = True
        category = r.get('category')
        if category == 'Food':
            table = [
                ['Remedy ID', r['id']],
                ['Name', r['name']],
                ['Category', r['category']],
                ['Description', r['description']],
                ['Ingredients', r['ingredients']],
                ['Benefits', r['benefits']],
                ['Preparation', r['preparation']],
                ['Status', r['status']]
            ]
        elif category == 'Plants':
            table = [
                ['Remedy ID', r['id']],
                ['Name', r['name']],
                ['Category', r['category']],
                ['Description', r['description']],
                ['How to Grow', r['how_to_grow']],
                ['Benefits', r['benefits']],
                ['Status', r['status']]
            ]
        else:
            table = [
                ['Remedy ID', r['id']],
                ['Name', r['name']],
                ['Category', r['category']],
                ['Description', r['description']],
                ['Ingredients', r['ingredients']],
                ['Benefits', r['benefits']],
                ['Preparation', r['preparation']],
                ['How to Use', r['how_to_use']],
                ['Status', r['status']]
            ]
        print(tabulate(table, tablefmt='fancy_grid', stralign='left'))
    if not found:
        print("You haven't added any remedies yet.")
    return found

def delete_remedy(expert_id):
    print("Enter the Remedy ID to delete (or 'cancel'):")
    rid = input().strip()
    if rid.lower() == 'cancel':
        return
    try:
        rid = int(rid)
    except ValueError:
        print('Invalid Remedy ID format.')
        return
    with get_cursor(commit=True) as cur:
        cur.execute("DELETE FROM remedies WHERE id = %s AND expert_id = %s", (rid, expert_id))
        if cur.rowcount:
            print('Remedy deleted.')
        else:
            print('No remedy found or not yours.')

def edit_remedy(expert_id):
    print('Enter the Remedy ID to edit (or cancel):')
    try:
        remedy_id = int(input().strip())
    except Exception:
        print('Invalid input.')
        return
    with get_cursor() as cur:
        cur.execute('SELECT * FROM remedies WHERE id = %s AND expert_id = %s', (remedy_id, expert_id))
        r = cur.fetchone()
    if not r:
        print('Remedy not found or not yours.')
        return
    category = r['category']
    if category == 'Food':
        fields = [('name','Name'),('description','Description'),('ingredients','Ingredients'),('benefits','Benefits'),('preparation','Preparation')]
    elif category == 'Plants':
        fields = [('name','Name'),('description','Description'),('how_to_grow','How to Grow'),('benefits','Benefits')]
    else:
        fields = [('name','Name'),('description','Description'),('ingredients','Ingredients'),('benefits','Benefits'),('preparation','Preparation'),('how_to_use','How to Use')]
    for i,(field,label) in enumerate(fields, start=1):
        print(f"{i}: {label}")
    print(f"{len(fields)+1}: exit")
    try:
        select_edit = int(input('Enter the field to edit: '))
    except ValueError:
        print('Invalid selection.')
        return
    if select_edit == len(fields)+1:
        return
    if not (1 <= select_edit <= len(fields)):
        print('Invalid selection.')
        return
    field_key = fields[select_edit-1][0]
    new_val = input(f'Enter the new {fields[select_edit-1][1]}: ')
    with get_cursor(commit=True) as cur:
        cur.execute(f"UPDATE remedies SET {field_key} = %s, status = 'pending' WHERE id = %s", (new_val, remedy_id))
    print('Updated Successfully')

if __name__ == '__main__':
    expert_module()
