from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
import random


books_bp = Blueprint('books', __name__, url_prefix='/books')

@books_bp.route('/')
def view_books():
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
            SELECT books.*, authors.name AS author, genres.name AS genre 
            FROM books JOIN authors ON books.authorID = authors.ID 
            JOIN genres ON books.genreID = genres.ID""")
    books = cursor.fetchall()
    cursor.close()
    return render_template("Books/index.html", books=books)




@books_bp.route('/new', methods=['GET', 'POST'])
def new_book():
    cursor = db.cursor(dictionary=True)

    if request.method == 'POST':
        title = request.form['title']
        author_id = request.form['author']
        genre_id = request.form['genre']
        year = request.form['year']
        pages = request.form['pages']

        isbn = request.form['isbn']
        if not isbn:
            isbn = ''.join([str(random.randint(0, 9)) for _ in range(13)])

        cursor.execute(
            "INSERT INTO books (title, ISBN, publication_year, pages, authorID, genreID) VALUES (%s, %s, %s, %s, %s, %s)",
            (title, isbn, year, pages, author_id, genre_id)
        )
        db.commit()
        cursor.close()

        flash('Book added successfully!', 'success')
        return redirect(url_for('books.view_books'))

    cursor.execute("SELECT ID, name FROM authors")
    authors = cursor.fetchall()

    cursor.execute("SELECT ID, name FROM genres")
    genres = cursor.fetchall()

    cursor.close()
    return render_template("Books/new.html", authors=authors, genres=genres)



@books_bp.route('/<int:book_id>', methods=['GET'])
def show_book(book_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
            SELECT books.*, authors.name AS author, genres.name AS genre FROM books
            JOIN authors ON books.authorID = authors.ID
            JOIN genres ON books.genreID = genres.ID
            WHERE books.ID = %s""", (book_id,))
    book = cursor.fetchone()
    cursor.close()

    if not book:
        flash('Book not found!', 'danger')
        return redirect(url_for('books.view_books'))

    return render_template("Books/show.html", book=book)





@books_bp.route('/edit/<int:book_id>', methods=['GET', 'POST'])
def edit_book(book_id):
    cursor = db.cursor(dictionary=True)

    if request.method == 'POST':
        title = request.form['title']
        author_id = request.form['author']
        genre_id = request.form['genre']
        year = request.form['year']
        pages = request.form['pages']

        cursor.execute(
            "UPDATE books SET title = %s, publication_year = %s, pages = %s, authorID = %s, genreID = %s WHERE ID = %s",
            (title, year, pages, author_id, genre_id, book_id)
        )
        db.commit()
        cursor.close()

        flash('Book updated successfully!', 'success')
        return redirect(url_for('books.view_books'))

    cursor.execute("""
        SELECT books.*, authors.name AS author, genres.name AS genre
        FROM books
        JOIN authors ON books.authorID = authors.ID
        JOIN genres ON books.genreID = genres.ID
        WHERE books.ID = %s
    """, (book_id,))
    book = cursor.fetchone()

    cursor.execute("SELECT ID, name FROM authors")
    authors = cursor.fetchall()

    cursor.execute("SELECT ID, name FROM genres")
    genres = cursor.fetchall()

    cursor.close()

    if not book:
        flash('Book not found!', 'danger')
        return redirect(url_for('books.view_books'))

    return render_template("Books/edit.html", book=book, authors=authors, genres=genres)




@books_bp.route('/delete/<int:book_id>', methods=['POST'])
def delete_book(book_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM readers_loans_books WHERE bookID = %s", (book_id,))
    cursor.execute("DELETE FROM books WHERE ID = %s", (book_id,))

    db.commit()
    cursor.close()

    flash('Book deleted successfully!', 'success')
    return redirect(url_for('books.view_books'))


@books_bp.route('/search', methods=['GET'])
def search_books():
    query = request.args.get('q', '')
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT title FROM books WHERE title LIKE %s
    """, (f"{query}%",))
    result = cursor.fetchall()
    cursor.close()
    return render_template("Books/search.html", result=result, query=query)


@books_bp.route('/average', methods=['GET'])
def average_books():
    search_year = request.args.get('q', '')
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT genres.name AS genre_name, ROUND(AVG(books.pages)) AS average_pages
        FROM books
        INNER JOIN genres ON books.genreID = genres.ID
        WHERE books.publication_year >= %s
        GROUP BY genres.name
    """, (search_year,))
    result = cursor.fetchall()
    cursor.close()
    return render_template("Books/average.html", result=result, search_year=search_year)