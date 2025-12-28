from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db

genres_bp = Blueprint('genres', __name__, url_prefix='/genres')

@genres_bp.route('/')
def view_genres():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM genres")
    genres = cursor.fetchall()
    cursor.close()
    return render_template("Genres/index.html", genres=genres)


@genres_bp.route('/new', methods=['GET', 'POST'])
def new_genre():
    if request.method == 'POST':
        name = request.form['name']
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO genres (name) VALUES (%s)", (name,)
        )
        db.commit()
        cursor.close()

        flash('Genre added successfully!', 'success')
        return redirect(url_for('genres.view_genres'))

    return render_template("Genres/new.html")


@genres_bp.route('/<int:genre_id>')
def show_genre(genre_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM genres WHERE ID = %s", (genre_id,))
    genre = cursor.fetchone()
    cursor.close()

    if not genre:
        flash('Genre not found!', 'danger')
        return redirect(url_for('genres.view_genres'))

    return render_template("Genres/show.html", genre=genre)



@genres_bp.route('/edit/<int:genre_id>', methods=['GET', 'POST'])
def edit_genre(genre_id):
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM genres WHERE ID = %s", (genre_id,))
    genre = cursor.fetchone()
    cursor.close()

    if request.method == 'POST':
        name = request.form['name']

        cursor = db.cursor()
        cursor.execute(
            "UPDATE genres SET name = %s WHERE ID = %s",
            (name, genre_id)
        )
        db.commit()
        cursor.close()

        flash('Genre updated successfully!', 'success')
        return redirect(url_for('genres.view_genres'))

    return render_template("Genres/edit.html", genre=genre)


@genres_bp.route('/delete/<int:genre_id>', methods=['POST'])
def delete_genre(genre_id):
    cursor = db.cursor()

    cursor.execute("DELETE FROM books WHERE genreID = %s", (genre_id,))
    cursor.execute("DELETE FROM genres WHERE ID = %s", (genre_id,))

    db.commit()
    cursor.close()

    flash('Genre deleted successfully!', 'success')
    return redirect(url_for('genres.view_genres'))
