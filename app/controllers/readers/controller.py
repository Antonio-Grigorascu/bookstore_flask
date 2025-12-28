from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db

readers_bp = Blueprint('readers', __name__, url_prefix='/readers')

@readers_bp.route('/')
def view_readers():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM readers")
    readers = cursor.fetchall()
    cursor.close()
    return render_template("Readers/index.html", readers=readers)


@readers_bp.route('/new', methods=['GET', 'POST'])
def new_reader():
    cursor = db.cursor(dictionary=True)

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        birth_date = request.form['birth_date']
        email = request.form['email']
        phone_number = request.form['phone_number']
        subscription_id = request.form['subscription']

        cursor.execute(
            """INSERT INTO readers (first_name, last_name, birth_date, email, phone_number, subscriptionID)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (first_name, last_name, birth_date, email, phone_number, subscription_id)
        )
        db.commit()
        cursor.close()

        flash('Reader added successfully!', 'success')
        return redirect(url_for('readers.view_readers'))

    cursor.execute("SELECT ID, type FROM subscriptions")
    subscriptions = cursor.fetchall()
    cursor.close()

    return render_template("Readers/new.html", subscriptions=subscriptions)



@readers_bp.route('/<int:reader_id>')
def show_reader(reader_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM readers WHERE ID = %s", (reader_id,))
    reader = cursor.fetchone()
    cursor.close()

    if not reader:
        flash('Reader not found!', 'danger')
        return redirect(url_for('readers.view_readers'))


    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT readers.*, subscriptions.type AS subscription_type
        FROM readers
        JOIN subscriptions ON readers.subscriptionID = subscriptions.ID
        WHERE readers.ID = %s
    """, (reader_id,))
    reader = cursor.fetchone()
    cursor.close()

    return render_template("Readers/show.html", reader=reader)



# @readers_bp.route('/edit/<int:reader_id>', methods=['GET', 'POST'])
# def edit_reader(reader_id):
#     cursor = db.cursor(dictionary=True)
#
#     if request.method == 'POST':
#         first_name = request.form['first_name']
#         last_name = request.form['last_name']
#         birth_date = request.form['birth_date']
#         email = request.form['email']
#         phone_number = request.form['phone_number']
#         subscription_type = request.form['subscription']
#
#         cursor.execute("SELECT ID FROM subscriptions WHERE type = %s", (subscription_type,))
#         subscription = cursor.fetchone()
#
#         if subscription:
#             subscription_id = subscription['ID']
#         else:
#             flash('Subscription type not found!', 'danger')
#             cursor.close()
#             return redirect(url_for('readers.edit_reader', reader_id=reader_id))
#
#         cursor.execute(
#             "UPDATE readers SET first_name = %s, last_name = %s, birth_date = %s, email = %s, phone_number = %s, subscriptionID = %s WHERE ID = %s",
#             (first_name, last_name, birth_date, email, phone_number, subscription_id, reader_id)
#         )
#         db.commit()
#         cursor.close()
#
#         flash('Reader updated successfully!', 'success')
#         return redirect(url_for('readers.view_readers'))
#
#     cursor.execute("""
#         SELECT readers.*, subscriptions.type AS subscription_type
#         FROM readers
#         JOIN subscriptions ON readers.subscriptionID = subscriptions.ID
#         WHERE readers.ID = %s
#     """, (reader_id,))
#     reader = cursor.fetchone()
#     cursor.close()
#
#     return render_template("Readers/edit.html", reader=reader)


@readers_bp.route('/edit/<int:reader_id>', methods=['GET', 'POST'])
def edit_reader(reader_id):
    cursor = db.cursor(dictionary=True)

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        birth_date = request.form['birth_date']
        email = request.form['email']
        phone_number = request.form['phone_number']
        # subscription_type = request.form['subscription']
        subscription_id = request.form['subscription']



        cursor.execute(
            "UPDATE readers SET first_name = %s, last_name = %s, birth_date = %s, email = %s, phone_number = %s, subscriptionID = %s WHERE ID = %s",
            (first_name, last_name, birth_date, email, phone_number, subscription_id, reader_id)
        )
        db.commit()
        cursor.close()

        flash('Reader updated successfully!', 'success')
        return redirect(url_for('readers.view_readers'))

    cursor.execute("""
        SELECT readers.*, subscriptions.type AS subscription_type
        FROM readers
        JOIN subscriptions ON readers.subscriptionID = subscriptions.ID
        WHERE readers.ID = %s
    """, (reader_id,))
    reader = cursor.fetchone()

    cursor.execute("SELECT ID, type FROM subscriptions")
    subscriptions = cursor.fetchall()
    cursor.close()

    return render_template("Readers/edit.html", reader=reader, subscriptions=subscriptions)



@readers_bp.route('/delete/<int:reader_id>', methods=['POST'])
def delete_reader(reader_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM readers_loans_books WHERE readerID = %s", (reader_id,))
    cursor.execute("DELETE FROM readers WHERE ID = %s", (reader_id,))

    db.commit()
    cursor.close()

    flash('Reader deleted successfully!', 'success')
    return redirect(url_for('readers.view_readers'))

@readers_bp.route('/frequent', methods=['GET'])
def frequent_readers():
    cursor = db.cursor(dictionary=True)
    query = """
        SELECT readers.first_name, readers.last_name
        FROM readers
        WHERE readers.ID IN (
            SELECT readerID
            FROM readers_loans_books
            GROUP BY readerID
            HAVING COUNT(bookID) > 3
        )
    """
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    return render_template("readers/frequent.html", readers=results)