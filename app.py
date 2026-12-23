
import streamlit as st
import mysql.connector
import bcrypt
from dotenv import load_dotenv
import os
from datetime import date

# ---------------- DATABASE CONNECTION ----------------

load_dotenv()

def get_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
    except mysql.connector.Error as e:
        st.error("Database connection error: " + str(e))
        return None


# ---------------- DATABASE QUERY FUNCTION ----------------

def run_query(query, values=None, fetch=False):
    conn = get_connection()

    if conn is None:
        return [] if fetch else False

    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(query, values or ())

        if fetch:
            result = cursor.fetchall()
            return result

        conn.commit()
        return cursor.lastrowid if cursor.lastrowid else True

    except mysql.connector.Error as e:
        st.error("Database Error: " + str(e))
        return [] if fetch else False

    finally:
        cursor.close()
        conn.close()


def show_table(query, values=None):
    data = run_query(query, values, fetch=True)

    if data:
        st.dataframe(data, use_container_width=True)
    else:
        st.info("No records found.")


# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Hotel Management System",
    page_icon="🏨",
    layout="wide"
)

# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""


# ==================================================
#                    ADMIN LOGIN
# ==================================================

if not st.session_state.logged_in:

    st.title("🏨 INTEGRATED HOTEL AND HOSPITALITY OPERATION MANAGEMENT SYSTEM")

    st.subheader("Admin Login")

    st.write("Please enter your admin login details.")

    username = st.text_input("Enter Username")
    password = st.text_input("Enter Password", type="password")

    if st.button("Login", use_container_width=True):

        if username == "" or password == "":
            st.warning("Please enter username and password.")

        else:
            result = run_query(
                "SELECT password_hash FROM admins WHERE username = %s",
                (username.strip(),),
                fetch=True
            )

            if result:
                stored_password = result[0]["password_hash"]

                if bcrypt.checkpw(
                    password.encode("utf-8"),
                    stored_password.encode("utf-8")
                ):
                    st.session_state.logged_in = True
                    st.session_state.username = username.strip()
                    st.success("Login successful!")
                    st.rerun()

                else:
                    st.error("Incorrect password!")

            else:
                st.error("Username not found!")


# ==================================================
#                 ADMIN DASHBOARD
# ==================================================

else:

    # Main project title
    st.title("🏨 INTEGRATED HOTEL AND HOSPITALITY OPERATION MANAGEMENT SYSTEM")

    st.subheader("Welcome, Admin!")

    st.write("Manage all hotel operations from one place.")

    # ---------------- SIDEBAR ----------------

    st.sidebar.title("🏨 Admin Panel")

    menu = st.sidebar.radio(
        "Select Feature",
        [
            "Dashboard",
            "Room Management",
            "Guest Management",
            "Room Reservation",
            "Check-in / Check-out",
            "Restaurant Billing",
            "Housekeeping",
            "Payment Management",
            "Revenue Reports",
            "Change Password"
        ]
    )

    st.sidebar.markdown("---")
    st.sidebar.write("Admin Account")

    # Separate Logout button
    if st.sidebar.button("🚪 Logout", use_container_width=True):

        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()


    # ==================================================
    #                    DASHBOARD
    # ==================================================

    if menu == "Dashboard":

        st.header("📊 Hotel Dashboard")

        st.write("Overview of hotel activities and performance.")

        total_rooms = run_query(
            "SELECT COUNT(*) AS total FROM rooms",
            fetch=True
        )

        total_guests = run_query(
            "SELECT COUNT(*) AS total FROM guests",
            fetch=True
        )

        total_bookings = run_query(
            "SELECT COUNT(*) AS total FROM bookings",
            fetch=True
        )

        available_rooms = run_query(
            "SELECT COUNT(*) AS total FROM rooms WHERE room_status = 'Available'",
            fetch=True
        )

        occupied_rooms = run_query(
            "SELECT COUNT(*) AS total FROM rooms WHERE room_status = 'Occupied'",
            fetch=True
        )

        total_revenue = run_query(
            "SELECT COALESCE(SUM(amount), 0) AS total FROM payments WHERE payment_status = 'Paid'",
            fetch=True
        )

        # Dashboard summary cards
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Rooms",
            total_rooms[0]["total"] if total_rooms else 0
        )

        col2.metric(
            "Total Guests",
            total_guests[0]["total"] if total_guests else 0
        )

        col3.metric(
            "Total Bookings",
            total_bookings[0]["total"] if total_bookings else 0
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Available Rooms",
            available_rooms[0]["total"] if available_rooms else 0
        )

        col5.metric(
            "Occupied Rooms",
            occupied_rooms[0]["total"] if occupied_rooms else 0
        )

        col6.metric(
            "Total Revenue",
            "₹ " + str(total_revenue[0]["total"]) if total_revenue else "₹ 0"
        )

        st.divider()

        st.subheader("🏠 Room Details")

        show_table("""
            SELECT r.room_id, r.room_number,
                   rt.type_name, r.ac_type,
                   r.price, r.room_status
            FROM rooms r
            LEFT JOIN room_types rt ON r.type_id = rt.type_id
            ORDER BY r.room_number
        """)

        st.subheader("📅 Recent Reservations")

        show_table("""
            SELECT b.booking_id, g.guest_name,
                   r.room_number, b.check_in_date,
                   b.check_out_date, b.total_amount,
                   b.booking_status
            FROM bookings b
            JOIN guests g ON b.guest_id = g.guest_id
            JOIN rooms r ON b.room_id = r.room_id
            ORDER BY b.booking_id DESC
            LIMIT 10
        """)

        st.subheader("💰 Recent Payments")

        show_table("""
            SELECT payment_id, booking_id,
                   payment_date, amount,
                   payment_method, payment_status
            FROM payments
            ORDER BY payment_id DESC
            LIMIT 10
        """)


    # ==================================================
    #                 ROOM MANAGEMENT
    # ==================================================

    elif menu == "Room Management":

        st.header("🏠 Room Management")

        operation = st.radio(
            "Select Operation",
            ["Add", "View", "Search", "Update", "Delete"],
            horizontal=True
        )

        if operation == "Add":

            st.subheader("Add New Room")

            room_number = st.text_input("Room Number")

            room_types = run_query(
                "SELECT type_id, type_name FROM room_types",
                fetch=True
            )

            if room_types:

                type_names = {
                    r["type_name"]: r["type_id"]
                    for r in room_types
                }

                type_name = st.selectbox(
                    "Room Type",
                    list(type_names.keys())
                )

                ac_type = st.selectbox(
                    "AC Type",
                    ["AC", "Non-AC"]
                )

                price = st.number_input(
                    "Room Price",
                    min_value=0.0
                )

                if st.button("Add Room"):

                    if room_number.strip() == "" or price <= 0:
                        st.warning("Enter valid room details.")

                    else:
                        result = run_query(
                            """INSERT INTO rooms
                            (room_number, type_id, ac_type, price, room_status)
                            VALUES (%s, %s, %s, %s, %s)""",
                            (
                                room_number,
                                type_names[type_name],
                                ac_type,
                                price,
                                "Available"
                            )
                        )

                        if result:
                            st.success("Room added successfully!")

            else:
                st.warning("Please add room types in MySQL first.")

        elif operation == "View":

            st.subheader("All Rooms")

            show_table("""
                SELECT r.room_id, r.room_number,
                       rt.type_name, r.ac_type,
                       r.price, r.room_status
                FROM rooms r
                LEFT JOIN room_types rt ON r.type_id = rt.type_id
                ORDER BY r.room_number
            """)

        elif operation == "Search":

            st.subheader("Search Room")

            room_number = st.text_input("Enter Room Number")

            if st.button("Search Room"):

                show_table("""
                    SELECT * FROM rooms
                    WHERE room_number = %s
                """, (room_number,))

        elif operation == "Update":

            st.subheader("Update Room")

            room_id = st.number_input(
                "Enter Room ID",
                min_value=1,
                step=1
            )

            price = st.number_input(
                "New Room Price",
                min_value=0.0
            )

            status = st.selectbox(
                "Room Status",
                ["Available", "Booked", "Occupied", "Maintenance"]
            )

            if st.button("Update Room"):

                result = run_query(
                    """UPDATE rooms
                    SET price = %s, room_status = %s
                    WHERE room_id = %s""",
                    (price, status, room_id)
                )

                if result:
                    st.success("Room updated successfully!")

        elif operation == "Delete":

            st.subheader("Delete Room")

            room_id = st.number_input(
                "Enter Room ID to Delete",
                min_value=1,
                step=1
            )

            if st.button("Delete Room"):

                result = run_query(
                    "DELETE FROM rooms WHERE room_id = %s",
                    (room_id,)
                )

                if result:
                    st.success("Room deleted successfully!")


    # ==================================================
    #                 GUEST MANAGEMENT
    # ==================================================

    elif menu == "Guest Management":

        st.header("👤 Guest Management")

        operation = st.radio(
            "Select Operation",
            ["Add", "View", "Search", "Update", "Delete"],
            horizontal=True
        )

        if operation == "Add":

            st.subheader("Add New Guest")

            name = st.text_input("Guest Name")
            phone = st.text_input("Phone Number")
            email = st.text_input("Email")
            address = st.text_area("Address")
            id_proof = st.selectbox(
                "ID Proof",
                ["Aadhaar", "Passport", "Driving License", "Voter ID"]
            )
            id_number = st.text_input("ID Number")

            if st.button("Add Guest"):

                if name.strip() == "" or phone.strip() == "":
                    st.warning("Enter guest name and phone number.")

                else:
                    result = run_query(
                        """INSERT INTO guests
                        (guest_name, phone, email, address, id_proof, id_number)
                        VALUES (%s, %s, %s, %s, %s, %s)""",
                        (name, phone, email, address, id_proof, id_number)
                    )

                    if result:
                        st.success("Guest added successfully!")

        elif operation == "View":

            st.subheader("All Guests")

            show_table("SELECT * FROM guests ORDER BY guest_id DESC")

        elif operation == "Search":

            st.subheader("Search Guest")

            guest_id = st.number_input(
                "Enter Guest ID",
                min_value=1,
                step=1
            )

            if st.button("Search Guest"):

                show_table(
                    "SELECT * FROM guests WHERE guest_id = %s",
                    (guest_id,)
                )

        elif operation == "Update":

            st.subheader("Update Guest")

            guest_id = st.number_input(
                "Guest ID",
                min_value=1,
                step=1
            )

            name = st.text_input("New Guest Name")
            phone = st.text_input("New Phone Number")
            email = st.text_input("New Email")
            address = st.text_area("New Address")

            if st.button("Update Guest"):

                result = run_query(
                    """UPDATE guests
                    SET guest_name = %s, phone = %s,
                        email = %s, address = %s
                    WHERE guest_id = %s""",
                    (name, phone, email, address, guest_id)
                )

                if result:
                    st.success("Guest updated successfully!")

        elif operation == "Delete":

            st.subheader("Delete Guest")

            guest_id = st.number_input(
                "Enter Guest ID",
                min_value=1,
                step=1
            )

            if st.button("Delete Guest"):

                result = run_query(
                    "DELETE FROM guests WHERE guest_id = %s",
                    (guest_id,)
                )

                if result:
                    st.success("Guest deleted successfully!")


    # ==================================================
    #                 ROOM RESERVATION
    # ==================================================

    elif menu == "Room Reservation":

        st.header("📅 Room Reservation")

        operation = st.radio(
            "Select Operation",
            ["Add Reservation", "View Reservations", "Search Reservation"],
            horizontal=True
        )

        if operation == "Add Reservation":

            st.subheader("New Room Reservation")

            guests = run_query(
                "SELECT guest_id, guest_name FROM guests",
                fetch=True
            )

            rooms = run_query(
                """SELECT room_id, room_number, price
                FROM rooms WHERE room_status = 'Available'""",
                fetch=True
            )

            if guests and rooms:

                guest_names = {
                    g["guest_name"] + " (ID " + str(g["guest_id"]) + ")": g["guest_id"]
                    for g in guests
                }

                room_names = {
                    str(r["room_number"]): r
                    for r in rooms
                }

                guest_name = st.selectbox(
                    "Select Guest",
                    list(guest_names.keys())
                )

                room_number = st.selectbox(
                    "Select Available Room",
                    list(room_names.keys())
                )

                room = room_names[room_number]

                st.write("Room Price: ₹", room["price"])

                check_in = st.date_input(
                    "Check-in Date",
                    value=date.today()
                )

                check_out = st.date_input(
                    "Check-out Date",
                    value=date.today()
                )

                adults = st.number_input(
                    "Number of Adults",
                    min_value=1,
                    step=1
                )

                children = st.number_input(
                    "Number of Children",
                    min_value=0,
                    step=1
                )

                if st.button("Book Room"):

                    if check_out <= check_in:
                        st.error("Check-out date must be after check-in date.")

                    else:

                        days = (check_out - check_in).days
                        total = float(room["price"]) * days

                        result = run_query(
                            """INSERT INTO bookings
                            (guest_id, room_id, check_in_date,
                            check_out_date, adults, children,
                            room_price, total_amount, booking_status)
                            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (
                                guest_names[guest_name],
                                room["room_id"],
                                check_in,
                                check_out,
                                adults,
                                children,
                                room["price"],
                                total,
                                "Booked"
                            )
                        )

                        if result:
                            run_query(
                                "UPDATE rooms SET room_status = 'Booked' WHERE room_id = %s",
                                (room["room_id"],)
                            )

                            st.success("Room reserved successfully!")
                            st.write("Total Amount: ₹", total)

            else:
                st.warning("Add guests and available rooms before making a reservation.")

        elif operation == "View Reservations":

            st.subheader("All Reservations")

            show_table("""
                SELECT b.booking_id, g.guest_name,
                       r.room_number, b.check_in_date,
                       b.check_out_date, b.adults,
                       b.children, b.total_amount,
                       b.booking_status
                FROM bookings b
                JOIN guests g ON b.guest_id = g.guest_id
                JOIN rooms r ON b.room_id = r.room_id
                ORDER BY b.booking_id DESC
            """)

        elif operation == "Search Reservation":

            st.subheader("Search Reservation")

            booking_id = st.number_input(
                "Enter Booking ID",
                min_value=1,
                step=1
            )

            if st.button("Search Reservation"):

                show_table("""
                    SELECT b.*, g.guest_name, r.room_number
                    FROM bookings b
                    JOIN guests g ON b.guest_id = g.guest_id
                    JOIN rooms r ON b.room_id = r.room_id
                    WHERE b.booking_id = %s
                """, (booking_id,))


    # ==================================================
    #                CHECK-IN / CHECK-OUT
    # ==================================================

    elif menu == "Check-in / Check-out":

        st.header("🛎️ Check-in and Check-out")

        operation = st.radio(
            "Select Operation",
            ["Check-in", "Check-out", "View Booking Status"],
            horizontal=True
        )

        if operation == "Check-in":

            st.subheader("Guest Check-in")

            booking_id = st.number_input(
                "Enter Booking ID",
                min_value=1,
                step=1
            )

            if st.button("Confirm Check-in"):

                booking = run_query(
                    """SELECT room_id, booking_status
                    FROM bookings WHERE booking_id = %s""",
                    (booking_id,),
                    fetch=True
                )

                if booking and booking[0]["booking_status"] == "Booked":

                    run_query(
                        """UPDATE bookings
                        SET booking_status = 'Checked-in'
                        WHERE booking_id = %s""",
                        (booking_id,)
                    )

                    run_query(
                        """UPDATE rooms
                        SET room_status = 'Occupied'
                        WHERE room_id = %s""",
                        (booking[0]["room_id"],)
                    )

                    st.success("Guest checked in successfully!")

                else:
                    st.error("Booking not found or guest already checked in.")

        elif operation == "Check-out":

            st.subheader("Guest Check-out")

            booking_id = st.number_input(
                "Enter Booking ID",
                min_value=1,
                step=1
            )

            if st.button("Confirm Check-out"):

                booking = run_query(
                    """SELECT room_id, booking_status
                    FROM bookings WHERE booking_id = %s""",
                    (booking_id,),
                    fetch=True
                )

                if booking and booking[0]["booking_status"] == "Checked-in":

                    run_query(
                        """UPDATE bookings
                        SET booking_status = 'Checked-out'
                        WHERE booking_id = %s""",
                        (booking_id,)
                    )

                    run_query(
                        """UPDATE rooms
                        SET room_status = 'Available'
                        WHERE room_id = %s""",
                        (booking[0]["room_id"],)
                    )

                    st.success("Guest checked out successfully!")

                else:
                    st.error("Booking not found or guest is not checked in.")

        elif operation == "View Booking Status":

            show_table("""
                SELECT b.booking_id, g.guest_name,
                       r.room_number, b.check_in_date,
                       b.check_out_date, b.booking_status
                FROM bookings b
                JOIN guests g ON b.guest_id = g.guest_id
                JOIN rooms r ON b.room_id = r.room_id
                ORDER BY b.booking_id DESC
            """)


    # ==================================================
    #                RESTAURANT BILLING
    # ==================================================

    elif menu == "Restaurant Billing":

        st.header("🍽️ Restaurant Billing")

        operation = st.radio(
            "Select Operation",
            ["Add Order", "View Orders", "Search Order"],
            horizontal=True
        )

        if operation == "Add Order":

            st.subheader("Create Restaurant Order")

            guests = run_query(
                "SELECT guest_id, guest_name FROM guests",
                fetch=True
            )

            foods = run_query(
                "SELECT food_id, food_name, price FROM food_menu",
                fetch=True
            )

            if guests and foods:

                guest_names = {
                    g["guest_name"] + " (ID " + str(g["guest_id"]) + ")": g["guest_id"]
                    for g in guests
                }

                food_names = {
                    f["food_name"]: f
                    for f in foods
                }

                guest_name = st.selectbox(
                    "Select Guest",
                    list(guest_names.keys())
                )

                food_name = st.selectbox(
                    "Select Food Item",
                    list(food_names.keys())
                )

                food = food_names[food_name]

                st.write("Food Price: ₹", food["price"])

                quantity = st.number_input(
                    "Quantity",
                    min_value=1,
                    step=1
                )

                total = float(food["price"]) * quantity

                st.write("Total Bill: ₹", total)

                if st.button("Save Restaurant Order"):

                    conn = get_connection()

                    if conn:

                        cursor = conn.cursor()

                        try:

                            cursor.execute(
                                """INSERT INTO restaurant_orders
                                (guest_id, order_date, total_amount, payment_status)
                                VALUES (%s, NOW(), %s, %s)""",
                                (
                                    guest_names[guest_name],
                                    total,
                                    "Pending"
                                )
                            )

                            order_id = cursor.lastrowid

                            cursor.execute(
                                """INSERT INTO order_items
                                (order_id, food_id, quantity, price, subtotal)
                                VALUES (%s,%s,%s,%s,%s)""",
                                (
                                    order_id,
                                    food["food_id"],
                                    quantity,
                                    food["price"],
                                    total
                                )
                            )

                            conn.commit()

                            st.success("Restaurant order added successfully!")
                            st.write("Order ID:", order_id)
                            st.write("Total Bill: ₹", total)

                        except mysql.connector.Error as e:

                            conn.rollback()
                            st.error("Order error: " + str(e))

                        finally:
                            cursor.close()
                            conn.close()

            else:
                st.warning("Add guests and food menu items first.")

        elif operation == "View Orders":

            st.subheader("All Restaurant Orders")

            show_table("""
                SELECT o.order_id, g.guest_name,
                       o.order_date, o.total_amount,
                       o.payment_status
                FROM restaurant_orders o
                JOIN guests g ON o.guest_id = g.guest_id
                ORDER BY o.order_id DESC
            """)

        elif operation == "Search Order":

            order_id = st.number_input(
                "Enter Order ID",
                min_value=1,
                step=1
            )

            if st.button("Search Order"):

                show_table("""
                    SELECT o.order_id, g.guest_name,
                           o.order_date, o.total_amount,
                           o.payment_status
                    FROM restaurant_orders o
                    JOIN guests g ON o.guest_id = g.guest_id
                    WHERE o.order_id = %s
                """, (order_id,))


    # ==================================================
    #                  HOUSEKEEPING
    # ==================================================

    elif menu == "Housekeeping":

        st.header("🧹 Housekeeping Management")

        operation = st.radio(
            "Select Operation",
            ["Add", "View", "Search", "Update", "Delete"],
            horizontal=True
        )

        if operation == "Add":

            st.subheader("Add Housekeeping Task")

            rooms = run_query(
                "SELECT room_id, room_number FROM rooms",
                fetch=True
            )

            if rooms:

                room_names = {
                    str(r["room_number"]): r["room_id"]
                    for r in rooms
                }

                room_number = st.selectbox(
                    "Select Room",
                    list(room_names.keys())
                )

                description = st.text_area("Task Description")
                staff = st.text_input("Assigned Staff")
                task_date = st.date_input("Task Date", value=date.today())

                status = st.selectbox(
                    "Task Status",
                    ["Pending", "In Progress", "Completed"]
                )

                if st.button("Add Task"):

                    result = run_query(
                        """INSERT INTO housekeeping
                        (room_id, task_description, assigned_staff,
                        task_date, task_status)
                        VALUES (%s,%s,%s,%s,%s)""",
                        (
                            room_names[room_number],
                            description,
                            staff,
                            task_date,
                            status
                        )
                    )

                    if result:
                        st.success("Housekeeping task added!")

        elif operation == "View":

            st.subheader("All Housekeeping Tasks")

            show_table("""
                SELECT h.task_id, r.room_number,
                       h.task_description, h.assigned_staff,
                       h.task_date, h.task_status
                FROM housekeeping h
                JOIN rooms r ON h.room_id = r.room_id
                ORDER BY h.task_id DESC
            """)

        elif operation == "Search":

            task_id = st.number_input(
                "Enter Task ID",
                min_value=1,
                step=1
            )

            if st.button("Search Task"):

                show_table(
                    "SELECT * FROM housekeeping WHERE task_id = %s",
                    (task_id,)
                )

        elif operation == "Update":

            task_id = st.number_input(
                "Enter Task ID",
                min_value=1,
                step=1
            )

            status = st.selectbox(
                "New Task Status",
                ["Pending", "In Progress", "Completed"]
            )

            staff = st.text_input("New Assigned Staff")

            if st.button("Update Task"):

                result = run_query(
                    """UPDATE housekeeping
                    SET task_status = %s, assigned_staff = %s
                    WHERE task_id = %s""",
                    (status, staff, task_id)
                )

                if result:
                    st.success("Task updated successfully!")

        elif operation == "Delete":

            task_id = st.number_input(
                "Enter Task ID to Delete",
                min_value=1,
                step=1
            )

            if st.button("Delete Task"):

                result = run_query(
                    "DELETE FROM housekeeping WHERE task_id = %s",
                    (task_id,)
                )

                if result:
                    st.success("Task deleted successfully!")


    # ==================================================
    #                 PAYMENT MANAGEMENT
    # ==================================================

    elif menu == "Payment Management":

        st.header("💳 Payment Management")

        operation = st.radio(
            "Select Operation",
            ["Add Payment", "View Payments", "Search Payment"],
            horizontal=True
        )

        if operation == "Add Payment":

            st.subheader("Add Guest Payment")

            bookings = run_query(
                "SELECT booking_id, total_amount FROM bookings",
                fetch=True
            )

            if bookings:

                booking_names = {
                    "Booking " + str(b["booking_id"]): b
                    for b in bookings
                }

                booking_name = st.selectbox(
                    "Select Booking",
                    list(booking_names.keys())
                )

                booking = booking_names[booking_name]

                amount = st.number_input(
                    "Payment Amount",
                    min_value=0.0
                )

                method = st.selectbox(
                    "Payment Method",
                    ["Cash", "Card", "UPI", "Net Banking"]
                )

                status = st.selectbox(
                    "Payment Status",
                    ["Paid", "Pending"]
                )

                if st.button("Save Payment"):

                    result = run_query(
                        """INSERT INTO payments
                        (booking_id, payment_date, amount,
                        payment_method, payment_status)
                        VALUES (%s, NOW(), %s, %s, %s)""",
                        (
                            booking["booking_id"],
                            amount,
                            method,
                            status
                        )
                    )

                    if result:
                        st.success("Payment added successfully!")

            else:
                st.warning("No bookings found. Create a reservation first.")

        elif operation == "View Payments":

            st.subheader("All Payments")

            show_table("""
                SELECT * FROM payments
                ORDER BY payment_id DESC
            """)

        elif operation == "Search Payment":

            payment_id = st.number_input(
                "Enter Payment ID",
                min_value=1,
                step=1
            )

            if st.button("Search Payment"):

                show_table(
                    "SELECT * FROM payments WHERE payment_id = %s",
                    (payment_id,)
                )


    # ==================================================
    #                   REVENUE REPORTS
    # ==================================================

    elif menu == "Revenue Reports":

        st.header("📈 Revenue Reports")

        st.subheader("Hotel Payment Revenue")

        hotel_revenue = run_query(
            """SELECT COALESCE(SUM(amount), 0) AS total
            FROM payments WHERE payment_status = 'Paid'""",
            fetch=True
        )

        total_hotel = hotel_revenue[0]["total"] if hotel_revenue else 0

        st.metric("Total Hotel Revenue", "₹ " + str(total_hotel))

        st.subheader("Restaurant Revenue")

        restaurant_revenue = run_query(
            """SELECT COALESCE(SUM(total_amount), 0) AS total
            FROM restaurant_orders
            WHERE payment_status = 'Paid'""",
            fetch=True
        )

        total_restaurant = (
            restaurant_revenue[0]["total"]
            if restaurant_revenue else 0
        )

        st.metric(
            "Total Restaurant Revenue",
            "₹ " + str(total_restaurant)
        )

        st.subheader("Total Revenue")

        total = float(total_hotel) + float(total_restaurant)

        st.metric("Overall Revenue", "₹ " + str(total))

        st.subheader("Payment Details")

        show_table("""
            SELECT payment_id, booking_id,
                   payment_date, amount,
                   payment_method, payment_status
            FROM payments
            ORDER BY payment_id DESC
        """)

        st.subheader("Restaurant Billing Details")

        show_table("""
            SELECT order_id, order_date,
                   total_amount, payment_status
            FROM restaurant_orders
            ORDER BY order_id DESC
        """)


    # ==================================================
    #                  CHANGE PASSWORD
    # ==================================================

    elif menu == "Change Password":

        st.header("🔐 Change Admin Password")

        old_password = st.text_input(
            "Enter Current Password",
            type="password"
        )

        new_password = st.text_input(
            "Enter New Password",
            type="password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password"
        )

        if st.button("Update Password"):

            if not old_password or not new_password or not confirm_password:

                st.warning("Please fill all fields.")

            elif new_password != confirm_password:

                st.error("New passwords do not match!")

            elif len(new_password) < 6:

                st.error("Password must contain at least 6 characters.")

            else:

                result = run_query(
                    "SELECT password_hash FROM admins WHERE username = %s",
                    (st.session_state.username,),
                    fetch=True
                )

                if result:

                    stored_password = result[0]["password_hash"]

                    if bcrypt.checkpw(
                        old_password.encode("utf-8"),
                        stored_password.encode("utf-8")
                    ):

                        new_hash = bcrypt.hashpw(
                            new_password.encode("utf-8"),
                            bcrypt.gensalt()
                        ).decode("utf-8")

                        updated = run_query(
                            """UPDATE admins
                            SET password_hash = %s
                            WHERE username = %s""",
                            (new_hash, st.session_state.username)
                        )

                        if updated:
                            st.success("Admin password changed successfully!")

                    else:
                        st.error("Current password is incorrect!")

                else:
                    st.error("Admin account not found!")
