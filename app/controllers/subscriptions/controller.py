from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db

subscriptions_bp = Blueprint('subscriptions', __name__, url_prefix='/subscriptions')

@subscriptions_bp.route('/')
def view_subscriptions():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM subscriptions")
    subscriptions = cursor.fetchall()
    cursor.close()
    return render_template("Subscriptions/index.html", subscriptions=subscriptions)


@subscriptions_bp.route('/new', methods=['GET', 'POST'])
def new_subscription():
    if request.method == 'POST':
        type = request.form['type']
        price = request.form['price']
        discount = request.form['discount']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO subscriptions (type, price, discount, start_date, end_date) VALUES (%s, %s, %s, %s, %s)",
            (type, price, discount, start_date, end_date)
        )
        db.commit()
        cursor.close()

        flash('Subscription added successfully!', 'success')
        return redirect(url_for('subscriptions.view_subscriptions'))

    return render_template("Subscriptions/new.html")


@subscriptions_bp.route('/<int:subscription_id>')
def show_subscription(subscription_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM subscriptions WHERE ID = %s", (subscription_id,))
    subscription = cursor.fetchone()
    cursor.close()

    if not subscription:
        flash('Subscription not found!', 'danger')
        return redirect(url_for('subscriptions.view_subscriptions'))

    return render_template("Subscriptions/show.html", subscription=subscription)



@subscriptions_bp.route('/edit/<int:subscription_id>', methods=['GET', 'POST'])
def edit_subscription(subscription_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM subscriptions WHERE ID = %s", (subscription_id,))
    subscription = cursor.fetchone()
    cursor.close()

    if request.method == 'POST':
        type = request.form['type']
        price = request.form['price']
        discount = request.form['discount']
        start_date = request.form['start_date']
        end_date = request.form['end_date']

        cursor = db.cursor()
        cursor.execute(
            "UPDATE subscriptions SET type = %s, price = %s , discount = %s, start_date = %s, end_date = %s WHERE ID = %s",
            (type, price, discount, start_date, end_date, subscription_id)
        )
        db.commit()
        cursor.close()

        flash('Subscription updated successfully!', 'success')
        return redirect(url_for('subscriptions.view_subscriptions'))

    return render_template("Subscriptions/edit.html", subscription=subscription)


@subscriptions_bp.route('/delete/<int:subscription_id>', methods=['POST'])
def delete_subscription(subscription_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM readers WHERE subscriptionID = %s", (subscription_id,))
    cursor.execute("DELETE FROM subscriptions WHERE ID = %s", (subscription_id,))

    db.commit()
    cursor.close()

    flash('Subscription deleted successfully!', 'success')
    return redirect(url_for('subscriptions.view_subscriptions'))



@subscriptions_bp.route('/daily-counts', methods=['GET'])
def daily_subscription_counts():
    cursor = db.cursor(dictionary=True)
    query = """
        SELECT start_date AS start_date, COUNT(ID) AS count
        FROM Subscriptions
        WHERE start_date >= STR_TO_DATE(CONCAT('01-01-', YEAR(SYSDATE())), '%d-%m-%Y')
        GROUP BY start_date
        ORDER BY start_date
    """
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()

    return render_template("subscriptions/daily_counts.html", results=results)