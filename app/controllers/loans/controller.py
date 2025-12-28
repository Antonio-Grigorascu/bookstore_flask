from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db

loans_bp = Blueprint('loans', __name__, url_prefix='/loans')

@loans_bp.route('/')
def view_loans():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM loans ORDER BY return_date ASC, loan_date ASC")
    loans = cursor.fetchall()
    cursor.close()
    return render_template("Loans/index.html", loans=loans)


@loans_bp.route('/new', methods=['GET', 'POST'])
def new_loan():
    cursor = db.cursor()

    if request.method == 'POST':
        loan_date = request.form['loan_date']
        return_date = request.form['return_date']
        reader_id = request.form['reader_id']
        book_id = request.form['book_id']

        cursor.execute(
            "INSERT INTO loans (loan_date, return_date) VALUES (%s, %s)",
            (loan_date, return_date)
        )
        loan_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO readers_loans_books (readerID, loanID, bookID) VALUES (%s, %s, %s)",
            (reader_id, loan_id, book_id)
        )

        db.commit()
        cursor.close()

        flash('Împrumut adăugat cu succes!', 'success')
        return redirect(url_for('loans.view_loans'))

    cursor.execute("SELECT ID, first_name, last_name FROM readers")
    readers = cursor.fetchall()

    cursor.execute("SELECT ID, title FROM books")
    books = cursor.fetchall()

    cursor.close()
    return render_template("Loans/new.html", readers=readers, books=books)



@loans_bp.route('/<int:loan_id>')
def show_loan(loan_id):
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            loans.ID AS loan_id,
            loans.loan_date,
            loans.return_date,

            readers.ID AS reader_id,
            readers.first_name,
            readers.last_name,

            books.ID AS book_id,
            books.title,
            books.ISBN,

            authors.name AS author_name,
            authors.nationality,
            authors.birth_year,
            authors.death_year,

            genres.name AS genre_name

        FROM loans
        JOIN readers_loans_books rlb ON loans.ID = rlb.loanID
        JOIN readers ON rlb.readerID = readers.ID
        JOIN books ON rlb.bookID = books.ID
        JOIN authors ON books.authorID = authors.ID
        JOIN genres ON books.genreID = genres.ID
        WHERE loans.ID = %s
    """, (loan_id,))

    loan_details = cursor.fetchone()
    cursor.close()

    if not loan_details:
        flash('Loan not found!', 'danger')
        return redirect(url_for('loans.view_loans'))

    return render_template("Loans/show.html", loan=loan_details)


@loans_bp.route('/edit/<int:loan_id>', methods=['GET', 'POST'])
def edit_loan(loan_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM loans WHERE ID = %s", (loan_id,))
    loan = cursor.fetchone()
    cursor.close()

    if request.method == 'POST':
        loan_date = request.form['loan_date']
        return_date = request.form['return_date']

        cursor = db.cursor()
        cursor.execute(
            "UPDATE loans SET loan_date = %s, return_date = %s WHERE ID = %s",
            (loan_date, return_date, loan_id)
        )
        db.commit()
        cursor.close()

        flash('Loan updated successfully!', 'success')
        return redirect(url_for('loans.view_loans'))

    return render_template("Loans/edit.html", loan=loan)


@loans_bp.route('/delete/<int:loan_id>', methods=['POST'])
def delete_loan(loan_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM readers_loans_books WHERE loanID = %s", (loan_id,))
    cursor.execute("DELETE FROM loans WHERE ID = %s", (loan_id,))

    db.commit()
    cursor.close()

    flash('Loan deleted successfully!', 'success')
    return redirect(url_for('loans.view_loans'))
