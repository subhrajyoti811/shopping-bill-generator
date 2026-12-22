import json
import os

# ==========================================
#          CUSTOMER DATABASE (JSON)
# ==========================================

DATABASE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "customers.json")

def load_customers():
    try:
        with open(DATABASE_FILE, "r") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, TypeError):
        print("Customer database is damaged. Starting with an empty database.")
        return []
   
customers = load_customers()

def save_customers():
    with open(DATABASE_FILE, "w") as file:
        json.dump(customers, file, indent=4)

# ==========================================
#              PRODUCT LIST
#   Product names and prices are unchanged.
# ==========================================

def prepare_products():

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "products.json"
    )

    with open(file_path, "r") as file:
        products = json.load(file)

    return products

# ==========================================
#             MENU FUNCTIONS
# ==========================================

def display_menu(menu):
    for number, item in enumerate(menu, start=1):
        print(f"{number}. {item}")

def read_menu_choice(prompt, maximum):
    choice = input(prompt).strip()
    if not choice.isdigit():
        print("Please enter a valid number.")
        return None

    choice = int(choice)
    if choice < 1 or choice > maximum:
        print("Invalid choice. Please try again.")
        return None

    return choice

# ==========================================
#             CUSTOMER FUNCTIONS              
# ==========================================

def customer_details():
    name = input("\nEnter Customer Name: ").strip()

    while True:
        mobile = input("Enter Mobile Number: ").strip()
        if mobile.isdigit() and len(mobile) == 10:
            break
        print("Invalid mobile number. Enter a 10-digit number.")

    for customer in customers:
        if customer["mobile"] == mobile:
            print(f"\nWelcome back, {customer['name']}!")
            print("Your current reward points:", customer["points"] )
            return customer, False

    new_customer = {
        "name": name,
        "mobile": mobile,
        "points": 0
    }
    customers.append(new_customer)
    save_customers()

    print(f"\nNew customer registered. Welcome, {name}!")
    print("You have received a welcome offer of Rs. 100.")
    return new_customer, True

def redeem_points(customer, amount_available, cart_total):
    points = customer["points"]
    print("\n========== REWARD POINT REDEMPTION ==========")
    print(f"Total cart amount: Rs. {cart_total:.2f}")
    print(f"Amount after other discounts: Rs. {amount_available:.2f}")

    print("Available reward points:", points)
    print("Reward point value: 10 points = Rs. 1")
    print(f"Your current points are worth: Rs. {points / 10:.2f}")

    if points < 10 or amount_available <= 0:
        print("You do not have enough points to redeem.")
        return 0

    answer = input("Would you like to redeem reward points? (yes/no): ").strip().lower()
    if answer not in ("yes", "y"):
        return 0

    maximum_redeemable_points = min(points, int(amount_available) * 10)
    maximum_redeemable_points = (maximum_redeemable_points // 10) * 10

    if maximum_redeemable_points < 10:
        print("There is not enough bill value to redeem points.")
        return 0

    print("You can redeem up to", maximum_redeemable_points, "points.")
    while True:
        entry = input("Enter points to redeem (multiple of 10): ").strip()
        if not entry.isdigit():
            print("Please enter a valid whole number.")
            continue

        redeem = int(entry)
        if redeem < 10 or redeem % 10 != 0 or redeem > maximum_redeemable_points:
            print("Invalid points. Enter a multiple of 10 within the allowed limit.")
            continue

        customer["points"] -= redeem
        discount = redeem // 10
        print("Points redeemed:", redeem)
        print(f"Reward discount: Rs. {discount:.2f}")
        print(f"Cart amount after using points (before GST): Rs. {amount_available - discount:.2f}")
        return discount

def add_reward_points(customer, subtotal):
    earned_points = int(subtotal // 100) * 10
    customer["points"] += earned_points
    return earned_points

# ==========================================
#              INVOICE FUNCTION
# ==========================================

def generate_invoice(cart):
    if not cart:
        print("\nYour cart is empty. Add products before generating an invoice.")
        return

    customer, is_new_customer = customer_details()

    subtotal = sum(item[2] for item in cart)
    stationery_total = sum(
        item[2] for item in cart if item[3].strip().lower() == "stationery"
    )

    # New customers receive a one-time Rs. 100 welcome discount.
    welcome_discount = min(100, subtotal) if is_new_customer else 0

    # 5% discount when the full purchase subtotal is Rs. 500 or more.
    shopping_discount = subtotal * 0.05 if subtotal >= 500 else 0

    # Extra 3% discount on stationery items only.
    stationery_discount = stationery_total * 0.03

    amount_after_discounts = max(
        0, subtotal - welcome_discount - shopping_discount - stationery_discount
    )
    # Existing customers may redeem previously earned points.
    points_discount = 0
    if not is_new_customer:
        points_discount = redeem_points(customer, amount_after_discounts, subtotal)

    total_discount = welcome_discount + shopping_discount + stationery_discount + points_discount
    taxable_amount = max(0, subtotal - total_discount)

    # GST: CGST 2.5% + SGST 2.5%.
    cgst = taxable_amount * 0.025
    sgst = taxable_amount * 0.025
    final_total = taxable_amount + cgst + sgst

    # Award 10 points for every complete Rs. 100 purchased.
    # Points earned now can be redeemed on a later purchase.
    points_earned = add_reward_points(customer, subtotal)
    save_customers()

    print("\n")
    print("=" * 68)
    print("                         TAX INVOICE")
    print("=" * 68)
    print("Customer Name :", customer["name"])
    print("Mobile Number :", customer["mobile"])
    print("-" * 68)
    print(f"{'Product':30} {'Qty':>6} {'Unit Price':>12} {'Amount':>12}")
    print("-" * 68)

    for item in cart:
        product_name, quantity, line_amount, category, subcategory = item
        unit_price = line_amount / quantity
        print(f"{product_name[:30]:30} {quantity:>6} {unit_price:>12.2f} {line_amount:>12.2f}")

    print("-" * 68)
    print(f"{'Subtotal':50} Rs. {subtotal:>12.2f}")
    if is_new_customer:
        print(f"{'New Customer Welcome Discount':50} -Rs. {welcome_discount:>11.2f}")
    if shopping_discount:
        print(f"{'Shopping Discount (5% on Rs. 500+)':50} -Rs. {shopping_discount:>11.2f}")
    if stationery_discount:
        print(f"{'Stationery Discount (3%)':50} -Rs. {stationery_discount:>11.2f}")
    if points_discount:
        print(f"{'Reward Points Discount':50} -Rs. {points_discount:>11.2f}")
    print(f"{'Total Discount':50} -Rs. {total_discount:>11.2f}")
    print("-" * 68)
    print(f"{'Taxable Amount':50} Rs. {taxable_amount:>12.2f}")
    print(f"{'CGST (2.5%)':50} Rs. {cgst:>12.2f}")
    print(f"{'SGST (2.5%)':50} Rs. {sgst:>12.2f}")
    print("-" * 68)
    print(f"{'FINAL AMOUNT PAYABLE':50} Rs. {final_total:>12.2f}")
    print("=" * 68)
    print("Reward Points Earned :", points_earned)
    print("Available Reward Points:", customer["points"])
    print("=" * 68)
    print("                 THANK YOU FOR SHOPPING!")
    print("=" * 68)

# ==========================================
#             MAIN BILLING PROGRAM
# ==========================================

def main():
    products = prepare_products()
    cart = []
    while True:

        print("\n========== MAIN BILLING MENU ==========")
        categories = list(products.keys())
        display_menu(categories)
        print("0. Exit")

        main_choice = input("\nEnter your choice: ").strip()

        if main_choice == "0":
            print("\nBilling system closed. Thank you!")
            break

        if not main_choice.isdigit() or not (1 <= int(main_choice) <= len(categories)):
            print("Invalid choice. Please try again.")
            continue

        category = categories[int(main_choice) - 1]
        return_to_main = False

        # Second-level menu: subcategories.
        while True:
            print(f"\n========== {category.upper()} ==========")
            subcategories = list(products[category].keys())
            display_menu(subcategories)
            print("9. Go Back")
            print("0. Exit")

            section_choice = input("\nEnter your choice: ").strip()

            if section_choice == "0":
                print("\nBilling system closed. Thank you!")
                return
            if section_choice == "9":
                break
            if not section_choice.isdigit() or not (1 <= int(section_choice) <= len(subcategories)):
                print("Invalid choice. Please try again.")
                continue
            subcategory = subcategories[int(section_choice) - 1]
            items = products[category][subcategory]

            # Third-level menu: individual products.
            while True:
                print(f"\n========== {subcategory.upper()} ==========")
                for number, product in enumerate(items, start=1):
                    print(f"{number}. {product[0]} - Rs. {product[1]}")

                print("\n8. Generate Invoice")
                print("9. Go Back")
                print("0. Exit")

                product_choice = input("\nEnter your choice: ").strip()

                if product_choice == "0":
                    print("\nBilling system closed. Thank you!")
                    return
                if product_choice == "9":
                    break
                if product_choice == "8":
                    if not cart:
                        print("\nYour cart is empty. Select at least one product first.")
                        continue

                    generate_invoice(cart)
                    print("\nReturning to the main billing menu...")
                    return_to_main = True
                    break

                if not product_choice.isdigit() or not (1 <= int(product_choice) <= len(items)):
                    print("Invalid product choice. Please try again.")
                    continue

                selected_product = items[int(product_choice) - 1]
                product_name = selected_product[0]
                price = selected_product[1]
                print("\nSelected Product:", product_name)
                print("Price: Rs.", price)
                quantity_input = input("Enter Quantity: ").strip()

                if not quantity_input.isdigit() or int(quantity_input) <= 0:
                    print("Invalid quantity. Enter a positive whole number.")
                    continue

                quantity = int(quantity_input)
                line_amount = price * quantity

                 # Store both category and subcategory so stationery can be identified.
                cart.append([product_name, quantity, line_amount, category, subcategory])

                print("\nProduct added successfully!")
                print("Product:", product_name)
                print("Quantity:", quantity)
                print("Amount: Rs.", f"{line_amount:.2f}")
                print("\nCurrent Cart:")
                for cart_item in cart:
                    print(cart_item[0], "x", cart_item[1], "=", "Rs.", cart_item[2])
                print("Cart Total: Rs.", f"{sum(cart_item[2] for cart_item in cart):.2f}")

            if return_to_main:
                break

        # Once an invoice is generated, the outer loop starts a fresh bill.
        # If the user went back, the main menu is displayed again as well.

if __name__ == "__main__":
    main()

