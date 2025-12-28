from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db

authors_bp = Blueprint('authors', __name__, url_prefix='/authors')

@authors_bp.route('/')
def view_authors():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM authors")
    authors = cursor.fetchall()
    cursor.close()
    return render_template("Authors/index.html", authors=authors)


@authors_bp.route('/new', methods=['GET', 'POST'])
def new_author():
    if request.method == 'POST':
        name = request.form['name']
        nationality = request.form['nationality']
        birth_year = request.form['birth_year']
        death_year = request.form['death_year'] if request.form['death_year'] else None
        cursor = db.cursor()


        cursor.execute(
            "INSERT INTO authors (name, nationality, birth_year, death_year) VALUES (%s, %s, %s, %s)",
            (name, nationality, birth_year, death_year)
        )
        db.commit()
        cursor.close()

        flash('Author added successfully!', 'success')
        return redirect(url_for('authors.view_authors'))

    return render_template("Authors/new.html")


@authors_bp.route('/<int:author_id>')
def show_author(author_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM authors WHERE ID = %s", (author_id,))
    author = cursor.fetchone()
    cursor.close()

    if not author:
        flash('Author not found!', 'danger')
        return redirect(url_for('authors.view_authors'))

    return render_template("Authors/show.html", author=author)



@authors_bp.route('/edit/<int:author_id>', methods=['GET', 'POST'])
def edit_author(author_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM authors WHERE ID = %s", (author_id,))
    author = cursor.fetchone()
    cursor.close()

    if request.method == 'POST':
        name = request.form['name']
        nationality = request.form['nationality']
        birth_year = request.form['birth_year']
        death_year = request.form['death_year'] if request.form['death_year'] else None

        cursor = db.cursor()
        cursor.execute(
            "UPDATE authors SET name = %s, nationality = %s , birth_year = %s, death_year = %s WHERE ID = %s",
            (name, nationality, birth_year, death_year, author_id)
        )
        db.commit()
        cursor.close()

        flash('Author updated successfully!', 'success')
        return redirect(url_for('authors.view_authors'))

    return render_template("Authors/edit.html", author=author)


@authors_bp.route('/delete/<int:author_id>', methods=['POST'])
def delete_author(author_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM books WHERE authorID = %s", (author_id,))
    cursor.execute("DELETE FROM authors WHERE ID = %s", (author_id,))

    db.commit()
    cursor.close()

    flash('Author deleted successfully!', 'success')
    return redirect(url_for('authors.view_authors'))
