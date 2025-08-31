from flask import Flask, render_template, redirect, url_for, request
from flask_bootstrap import Bootstrap5
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Float
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
import requests

movie_api_url = "https://api.npoint.io/58117c9b9038a54847fc"


app = Flask(__name__)
app.config['SECRET_KEY'] = '8BYkEfBA6O6donzWlSihBXox7C0sKR6b'
Bootstrap5(app)

# CREATE DB
class Base(DeclarativeBase):
    pass
db = SQLAlchemy(model_class=Base)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///movie-database.db"
db.init_app(app)

# CREATE TABLE
class Movie(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    year: Mapped[int] = mapped_column(Integer)
    description: Mapped[str] = mapped_column(String)
    rating: Mapped[float] = mapped_column(Float, nullable=False)
    ranking: Mapped[int] = mapped_column(Integer)
    review: Mapped[str] = mapped_column(String)
    img_url: Mapped[str] = mapped_column(String)

with app.app_context():
    db.create_all()

#create forms
class Edit_Form(FlaskForm):
    rating = StringField("Your Rating Out of 10 e.g 7.5", validators=[DataRequired()])
    review = StringField("Your Review", validators=[DataRequired()])
    submit = SubmitField("Done")

class Add_Form(FlaskForm):
    movie_title = StringField("Movie Title", validators=[DataRequired()])
    add_button = SubmitField("Add Movie")


# with app.app_context():
#     second_movie = Movie(
#         title="Avatar The Way of Water",
#         year=2022,
#         description="Set more than a decade after the events of the first film, learn the story of the Sully family (Jake, Neytiri, and their kids), the trouble that follows them, the lengths they go to keep each other safe, the battles they fight to stay alive, and the tragedies they endure.",
#         rating=7.3,
#         ranking=9,
#         review="I liked the water.",
#         img_url="https://image.tmdb.org/t/p/w500/t6HIqrRAclMCA60NsSmeqe9RmNV.jpg"
#     )
#     db.session.add(second_movie)
#     db.session.commit()

@app.route("/")
def home():
    all_movies = db.session.execute(db.select(Movie).order_by(Movie.ranking)).scalars()
    return render_template("index.html", all_movies=all_movies)

@app.route("/edit", methods=['GET','POST'])
def edit():
    movie_id = request.args.get("id")
    curr_movie = db.get_or_404(Movie, movie_id)
    form = Edit_Form()

    if form.validate_on_submit():
        new_rating = float(form.rating.data)
        new_review = form.review.data

        curr_movie.rating = new_rating
        curr_movie.review = new_review
        db.session.commit()

        return redirect(url_for('home'))
    return render_template("edit.html", movie=curr_movie, form=form)


@app.route("/delete")
def delete():
    curr_id = request.args.get("id")
    movie_to_delete = db.get_or_404(Movie, curr_id)
    db.session.delete(movie_to_delete)
    db.session.commit()

    return redirect(url_for('home'))

@app.route("/add", methods=['GET','POST'])
def add():
    form = Add_Form()
    movie_present = True

    if form.validate_on_submit():
        movie_title = form.movie_title.data

        try:
            response = requests.get(url=movie_api_url).json()[movie_title]

            new_movie = Movie(title=movie_title, year=response["year"], description=response["description"], rating=response["rating"], ranking=response["ranking"], review=response["review"], img_url=response["img_url"])
            db.session.add(new_movie)
            db.session.commit()
            return redirect( url_for('home'))
        except Exception:
            print("No Such Movie Found!\nTry Again.")
            movie_present = False

    return render_template("add.html", form=form, movie_present=movie_present)

if __name__ == '__main__':
    app.run(debug=True)
