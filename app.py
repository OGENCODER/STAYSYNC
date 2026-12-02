import os
from datetime import datetime, date

from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    session,
)
from flask_wtf.csrf import CSRFProtect
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from PIL import Image
from sqlalchemy import text

from config import Config
from extensions import db
from models import User, Room, Booking, Payment
from forms import RegistrationForm, LoginForm
from decorators import login_required, role_required


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def validate_image(file):
    try:
        file.stream.seek(0)

        image = Image.open(file.stream)
        image.verify()

        file.stream.seek(0)

        image = Image.open(file.stream)

        if image.format not in ["JPEG", "PNG"]:
            return False

        return True

    except Exception:
        return False

    finally:
        file.stream.seek(0)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.config["UPLOAD_FOLDER"] = os.path.join(
        app.root_path, "static", "uploads", "payments"
    )

    app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

    db.init_app(app)

    csrf = CSRFProtect()
    csrf.init_app(app)

    @app.route("/")
    def home():
        return "StaySync is running!"

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if session.get("user_id"):
            return redirect(url_for("home"))

        form = RegistrationForm()

        if form.validate_on_submit():
            existing_user = User.query.filter_by(
                email=form.email.data.strip().lower()
            ).first()

            if existing_user:
                flash("Email is already registered.", "danger")
                return render_template("register.html", form=form)

            new_user = User(
                full_name=form.full_name.data.strip(),
                email=form.email.data.strip().lower(),
                phone=form.phone.data,
                password_hash=generate_password_hash(form.password.data),
                role="customer",
            )

            try:
                db.session.add(new_user)
                db.session.commit()

            except Exception:
                db.session.rollback()
                flash("Registration failed. Please try again.", "danger")
                return render_template("register.html", form=form)

            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))

        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if session.get("user_id"):
            if session.get("role") == "admin":
                return redirect(url_for("admin_dashboard"))

            elif session.get("role") == "customer":
                return redirect(url_for("customer_dashboard"))

            return redirect(url_for("home"))

        form = LoginForm()

        if form.validate_on_submit():
            user = User.query.filter_by(
                email=form.email.data.strip().lower()
            ).first()

            if user and check_password_hash(
                user.password_hash, form.password.data
            ):
                session.clear()
                session["user_id"] = user.user_id
                session["role"] = user.role

                flash("Login successful!", "success")

                if user.role == "admin":
                    return redirect(url_for("admin_dashboard"))

                elif user.role == "customer":
                    return redirect(url_for("customer_dashboard"))

                return redirect(url_for("home"))

            flash("Invalid email or password.", "danger")

        return render_template("login.html", form=form)

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))

    @app.route("/customer/dashboard")
    @login_required
    @role_required("customer")
    def customer_dashboard():
        customer = db.session.get(User, session.get("user_id"))

        return render_template(
            "customer_dashboard.html",
            customer=customer
        )

    @app.route("/admin/dashboard")
    @login_required
    @role_required("admin")
    def admin_dashboard():
        total_rooms = Room.query.count()
        total_customers = User.query.filter_by(role="customer").count()
        total_bookings = Booking.query.count()

        pending_bookings = Booking.query.filter_by(status="pending").count()
        confirmed_bookings = Booking.query.filter_by(status="confirmed").count()
        cancelled_bookings = Booking.query.filter_by(status="cancelled").count()
        completed_bookings = Booking.query.filter_by(status="completed").count()

        total_revenue = (
            db.session.query(
                db.func.coalesce(
                    db.func.sum(Booking.total_amount), 0
                )
            )
            .filter(Booking.status.in_(["confirmed", "completed"]))
            .scalar()
        )

        recent_bookings = (
            Booking.query.order_by(
                Booking.created_at.desc()
            ).limit(5).all()
        )

        return render_template(
            "admin_dashboard.html",
            total_rooms=total_rooms,
            total_customers=total_customers,
            total_bookings=total_bookings,
            pending_bookings=pending_bookings,
            confirmed_bookings=confirmed_bookings,
            cancelled_bookings=cancelled_bookings,
            completed_bookings=completed_bookings,
            total_revenue=total_revenue,
            recent_bookings=recent_bookings,
        )

    @app.route("/admin/rooms")
    @login_required
    @role_required("admin")
    def admin_rooms():
        rooms = Room.query.order_by(Room.room_number).all()
        return render_template("admin_rooms.html", rooms=rooms)

    @app.route("/customer/rooms")
    @login_required
    @role_required("customer")
    def customer_rooms():
        rooms = (
            Room.query.filter_by(status="available")
            .order_by(Room.room_number)
            .all()
        )

        return render_template("customer_rooms.html", rooms=rooms)

    @app.route("/admin/rooms/add", methods=["GET", "POST"])
    @login_required
    @role_required("admin")
    def add_room():
        if request.method == "POST":
            room_number = request.form.get("room_number", "").strip()
            room_type = request.form.get("room_type", "").strip()
            description = request.form.get("description", "").strip()
            price = request.form.get("price_per_night", "").strip()
            capacity = request.form.get("capacity", "").strip()
            status = request.form.get("status", "").strip()

            if not room_number or not room_type or not price or not capacity:
                flash("Please complete all required fields.", "danger")
                return redirect(url_for("add_room"))

            try:
                price = float(price)
                capacity = int(capacity)

                if price <= 0 or capacity <= 0:
                    raise ValueError

                if status not in ["available", "maintenance"]:
                    raise ValueError

            except ValueError:
                flash(
                    "Please enter valid price, capacity, and status.",
                    "danger"
                )
                return redirect(url_for("add_room"))

            existing_room = Room.query.filter_by(
                room_number=room_number
            ).first()

            if existing_room:
                flash("Room number already exists.", "danger")
                return redirect(url_for("add_room"))

            new_room = Room(
                room_number=room_number,
                room_type=room_type,
                description=description,
                price_per_night=price,
                capacity=capacity,
                status=status,
            )

            try:
                db.session.add(new_room)
                db.session.commit()

            except Exception:
                db.session.rollback()
                flash("Failed to add room. Please try again.", "danger")
                return redirect(url_for("add_room"))

            flash("Room added successfully.", "success")
            return redirect(url_for("admin_rooms"))

        return render_template("add_room.html")

    @app.route("/admin/rooms/edit/<int:room_id>", methods=["GET", "POST"])
    @login_required
    @role_required("admin")
    def edit_room(room_id):
        room = db.session.get(Room, room_id)

        if room is None:
            flash("Room not found.", "danger")
            return redirect(url_for("admin_rooms"))

        if request.method == "POST":
            room_number = request.form.get("room_number", "").strip()
            room_type = request.form.get("room_type", "").strip()
            description = request.form.get("description", "").strip()
            price = request.form.get("price_per_night", "").strip()
            capacity = request.form.get("capacity", "").strip()
            status = request.form.get("status", "").strip()

            if not room_number or not room_type or not price or not capacity:
                flash("Please complete all required fields.", "danger")
                return redirect(
                    url_for("edit_room", room_id=room_id)
                )

            try:
                price = float(price)
                capacity = int(capacity)

                if (
                    price <= 0
                    or price > 9999999999.99
                    or capacity <= 0
                ):
                    raise ValueError

                if status not in ["available", "maintenance"]:
                    raise ValueError

            except ValueError:
                flash("Please enter valid room information.", "danger")
                return redirect(
                    url_for("edit_room", room_id=room_id)
                )

            duplicate = Room.query.filter(
                Room.room_number == room_number,
                Room.room_id != room_id
            ).first()

            if duplicate:
                flash(
                    "Room number already exists. Please use a different room number.",
                    "danger"
                )
                return redirect(
                    url_for("edit_room", room_id=room_id)
                )

            room.room_number = room_number
            room.room_type = room_type
            room.description = description
            room.price_per_night = price
            room.capacity = capacity
            room.status = status

            try:
                db.session.commit()

            except Exception:
                db.session.rollback()
                flash("Failed to update room. Please try again.", "danger")
                return redirect(
                    url_for("edit_room", room_id=room_id)
                )

            flash("Room updated successfully.", "success")
            return redirect(url_for("admin_rooms"))

        return render_template("edit_room.html", room=room)

    @app.route("/admin/rooms/delete/<int:room_id>", methods=["POST"])
    @login_required
    @role_required("admin")
    def delete_room(room_id):
        room = db.session.get(Room, room_id)

        if room is None:
            flash("Room not found.", "danger")
            return redirect(url_for("admin_rooms"))

        existing_booking = Booking.query.filter_by(
            room_id=room_id
        ).first()

        if existing_booking:
            flash(
                "This room cannot be deleted because it has booking records.",
                "warning"
            )
            return redirect(url_for("admin_rooms"))

        try:
            db.session.delete(room)
            db.session.commit()

            flash("Room deleted successfully.", "success")

        except Exception as error:
            db.session.rollback()
            print("Delete Room Error:", error)
            flash("Failed to delete room. Please try again.", "danger")

        return redirect(url_for("admin_rooms"))

    @app.route("/admin/customers")
    @login_required
    @role_required("admin")
    def admin_customers():
        customers = (
            User.query.filter_by(role="customer")
            .order_by(User.created_at.desc())
            .all()
        )

        return render_template(
            "admin_customers.html",
            customers=customers
        )

    @app.route("/admin/bookings")
    @login_required
    @role_required("admin")
    def admin_bookings():
        bookings = Booking.query.order_by(
            Booking.created_at.desc()
        ).all()

        return render_template(
            "admin_bookings.html",
            bookings=bookings
        )

    @app.route("/admin/reports")
    @login_required
    @role_required("admin")
    def admin_reports():
        start_date = request.args.get("start_date", "").strip()
        end_date = request.args.get("end_date", "").strip()
        status = request.args.get("status", "").strip()

        query = Booking.query

        if start_date:
            try:
                start_date = datetime.strptime(
                    start_date, "%Y-%m-%d"
                ).date()

                query = query.filter(
                    Booking.check_in >= start_date
                )

            except ValueError:
                flash("Invalid start date.", "danger")
                return redirect(url_for("admin_reports"))

        if end_date:
            try:
                end_date = datetime.strptime(
                    end_date, "%Y-%m-%d"
                ).date()

                query = query.filter(
                    Booking.check_out <= end_date
                )

            except ValueError:
                flash("Invalid end date.", "danger")
                return redirect(url_for("admin_reports"))

        valid_statuses = [
            "pending",
            "confirmed",
            "cancelled",
            "completed"
        ]

        if status:
            if status not in valid_statuses:
                flash("Invalid booking status.", "danger")
                return redirect(url_for("admin_reports"))

            query = query.filter(
                Booking.status == status
            )

        bookings = query.order_by(
            Booking.created_at.desc()
        ).all()

        total_bookings = len(bookings)

        total_revenue = sum(
            float(booking.total_amount)
            for booking in bookings
            if booking.status in ["confirmed", "completed"]
        )

        return render_template(
            "admin_reports.html",
            bookings=bookings,
            total_bookings=total_bookings,
            total_revenue=total_revenue,
            start_date=start_date.isoformat() if start_date else "",
            end_date=end_date.isoformat() if end_date else "",
            selected_status=status,
        )

    @app.route("/customer/bookings")
    @login_required
    @role_required("customer")
    def customer_bookings():
        bookings = (
            Booking.query.filter_by(
                user_id=session.get("user_id")
            )
            .order_by(Booking.created_at.desc())
            .all()
        )

        return render_template(
            "customer_bookings.html",
            bookings=bookings
        )

    @app.route("/customer/profile")
    @login_required
    @role_required("customer")
    def customer_profile():
        customer = db.session.get(
            User, session.get("user_id")
        )

        if customer is None:
            session.clear()
            flash(
                "Customer account not found. Please log in again.",
                "warning"
            )
            return redirect(url_for("login"))

        return render_template(
            "customer_profile.html",
            customer=customer
        )

    @app.route("/customer/book/<int:room_id>", methods=["GET", "POST"])
    @login_required
    @role_required("customer")
    def create_booking(room_id):
        room = db.session.get(Room, room_id)

        if room is None or room.status != "available":
            flash("Room is not available.", "danger")
            return redirect(url_for("customer_rooms"))

        if request.method == "POST":
            try:
                check_in = datetime.strptime(
                    request.form.get("check_in", ""),
                    "%Y-%m-%d"
                ).date()

                check_out = datetime.strptime(
                    request.form.get("check_out", ""),
                    "%Y-%m-%d"
                ).date()

                guests = int(
                    request.form.get("guests", "")
                )

                if check_in < date.today():
                    raise ValueError(
                        "Check-in date cannot be in the past."
                    )

                if check_out <= check_in:
                    raise ValueError(
                        "Check-out must be after check-in."
                    )

                if guests < 1 or guests > room.capacity:
                    raise ValueError(
                        "Invalid number of guests."
                    )

            except ValueError as error:
                flash(
                    str(error) or "Please enter valid booking information.",
                    "danger"
                )
                return redirect(
                    url_for("create_booking", room_id=room_id)
                )

            overlapping_booking = Booking.query.filter(
                Booking.room_id == room_id,
                Booking.status != "cancelled",
                Booking.check_in < check_out,
                Booking.check_out > check_in,
            ).first()

            if overlapping_booking:
                flash(
                    "Room is already booked for these dates.",
                    "danger"
                )
                return redirect(
                    url_for("create_booking", room_id=room_id)
                )

            nights = (check_out - check_in).days
            total_amount = room.price_per_night * nights

            new_booking = Booking(
                user_id=session.get("user_id"),
                room_id=room_id,
                check_in=check_in,
                check_out=check_out,
                guests=guests,
                total_amount=total_amount,
                status="pending",
            )

            try:
                db.session.add(new_booking)
                db.session.commit()

            except Exception:
                db.session.rollback()
                flash("Failed to create booking. Please try again.", "danger")
                return redirect(
                    url_for("create_booking", room_id=room_id)
                )

            flash("Booking created successfully!", "success")
            return redirect(url_for("customer_bookings"))

        return render_template(
            "booking_form.html",
            room=room,
            today=date.today().isoformat()
        )

    @app.route("/customer/payment/<int:booking_id>", methods=["GET", "POST"])
    @login_required
    @role_required("customer")
    def customer_payment(booking_id):
        booking = Booking.query.filter_by(
            booking_id=booking_id,
            user_id=session.get("user_id")
        ).first_or_404()

        if booking.status != "pending":
            flash(
                "Payment is only available for pending bookings.",
                "warning"
            )
            return redirect(url_for("customer_bookings"))

        existing_payment = Payment.query.filter(
            Payment.booking_id == booking_id,
            Payment.status.in_(["pending", "verified"]),
        ).first()

        if existing_payment:
            flash(
                "Payment information has already been submitted.",
                "info"
            )
            return redirect(url_for("customer_bookings"))

        if request.method == "POST":
            payment_method = request.form.get(
                "payment_method", ""
            ).strip()

            transaction_reference = request.form.get(
                "transaction_reference", ""
            ).strip()

            file = request.files.get("payment_proof")

            if payment_method not in ["Bank Transfer", "E-Wallet"]:
                flash("Please select a valid payment method.", "danger")
                return redirect(
                    url_for("customer_payment", booking_id=booking_id)
                )

            if not file or file.filename == "":
                flash("Please upload payment proof.", "danger")
                return redirect(
                    url_for("customer_payment", booking_id=booking_id)
                )

            if not allowed_file(file.filename) or not validate_image(file):
                flash(
                    "Invalid image. Only genuine JPG, JPEG, and PNG files are allowed.",
                    "danger"
                )
                return redirect(
                    url_for("customer_payment", booking_id=booking_id)
                )

            os.makedirs(
                app.config["UPLOAD_FOLDER"],
                exist_ok=True
            )

            filename = secure_filename(file.filename)

            unique_filename = (
                f"{booking_id}_{int(datetime.now().timestamp())}_{filename}"
            )

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                unique_filename
            )

            file.save(file_path)

            new_payment = Payment(
                booking_id=booking_id,
                amount=booking.total_amount,
                payment_method=payment_method,
                transaction_reference=transaction_reference or None,
                payment_proof=unique_filename,
                status="pending",
            )

            try:
                db.session.add(new_payment)
                db.session.commit()

            except Exception:
                db.session.rollback()

                if os.path.exists(file_path):
                    os.remove(file_path)

                flash(
                    "Payment submission failed. Please try again.",
                    "danger"
                )
                return redirect(
                    url_for("customer_payment", booking_id=booking_id)
                )

            flash(
                "Payment information submitted successfully!",
                "success"
            )

            return redirect(url_for("customer_bookings"))

        return render_template(
            "payment_form.html",
            booking=booking
        )

    @app.route("/admin/payments")
    @login_required
    @role_required("admin")
    def admin_payments():
        payments = Payment.query.order_by(
            Payment.created_at.desc()
        ).all()

        return render_template(
            "admin_payments.html",
            payments=payments
        )

    @app.route("/admin/payments/<int:payment_id>/verify", methods=["POST"])
    @login_required
    @role_required("admin")
    def verify_payment(payment_id):
        payment = db.session.get(
            Payment, payment_id
        )

        if payment is None:
            flash("Payment not found.", "danger")
            return redirect(url_for("admin_payments"))

        if payment.status != "pending":
            flash(
                "This payment has already been processed.",
                "warning"
            )
            return redirect(url_for("admin_payments"))

        if payment.booking.status == "cancelled":
            flash(
                "Cannot verify payment for a cancelled booking.",
                "danger"
            )
            return redirect(url_for("admin_payments"))

        if payment.booking.status != "pending":
            flash(
                "This booking cannot be confirmed.",
                "warning"
            )
            return redirect(url_for("admin_payments"))

        payment.status = "verified"
        payment.booking.status = "confirmed"

        try:
            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Payment verification failed.", "danger")
            return redirect(url_for("admin_payments"))

        flash(
            "Payment verified and booking confirmed successfully.",
            "success"
        )
        return redirect(url_for("admin_payments"))

    @app.route("/admin/payments/<int:payment_id>/reject", methods=["POST"])
    @login_required
    @role_required("admin")
    def reject_payment(payment_id):
        payment = db.session.get(
            Payment, payment_id
        )

        if payment is None:
            flash("Payment not found.", "danger")
            return redirect(url_for("admin_payments"))

        if payment.status != "pending":
            flash(
                "This payment has already been processed.",
                "warning"
            )
            return redirect(url_for("admin_payments"))

        payment.status = "rejected"

        try:
            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Payment rejection failed.", "danger")
            return redirect(url_for("admin_payments"))

        flash("Payment rejected successfully.", "success")
        return redirect(url_for("admin_payments"))

    @app.route(
        "/customer/bookings/<int:booking_id>/cancel",
        methods=["POST"]
    )
    @login_required
    @role_required("customer")
    def cancel_booking(booking_id):
        booking = Booking.query.filter_by(
            booking_id=booking_id,
            user_id=session.get("user_id")
        ).first_or_404()

        if booking.status != "pending":
            flash(
                "Only pending bookings can be cancelled.",
                "warning"
            )
            return redirect(url_for("customer_bookings"))

        booking.status = "cancelled"

        existing_payment = Payment.query.filter_by(
            booking_id=booking_id
        ).first()

        if existing_payment and existing_payment.status == "pending":
            existing_payment.status = "rejected"

        try:
            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Booking cancellation failed.", "danger")
            return redirect(url_for("customer_bookings"))

        flash("Booking cancelled successfully.", "success")
        return redirect(url_for("customer_bookings"))

    @app.route(
        "/admin/bookings/<int:booking_id>/complete",
        methods=["POST"]
    )
    @login_required
    @role_required("admin")
    def complete_booking(booking_id):
        booking = db.session.get(
            Booking, booking_id
        )

        if booking is None:
            flash("Booking not found.", "danger")
            return redirect(url_for("admin_bookings"))

        if booking.status != "confirmed":
            flash(
                "Only confirmed bookings can be completed.",
                "warning"
            )
            return redirect(url_for("admin_bookings"))

        booking.status = "completed"

        try:
            db.session.commit()

        except Exception:
            db.session.rollback()
            flash("Failed to complete booking.", "danger")
            return redirect(url_for("admin_bookings"))

        flash(
            "Booking marked as completed successfully.",
            "success"
        )
        return redirect(url_for("admin_bookings"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=False)
