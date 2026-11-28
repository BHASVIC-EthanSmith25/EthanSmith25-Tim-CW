from flask import Flask, render_template, request, redirect
import requests
import sqlite3

def createConnection():
    connection = sqlite3.connect("reviews.db") #creates a connection to the database
    connection.row_factory = sqlite3.Row #sets the row factory to sqlite3.Row to allow for dictionary-like access to rows
    return connection #returns the connection object

def createTable():
    connection = createConnection() #creates a connection to the database
    cursor = connection.cursor() #creates a cursor object
    cursor.execute(
        """CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tmdb_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            rating TEXT NOT NULL,
            review TEXT,
            dateWatched TEXT NOT NULL
        )"""
    ) #creates a table called reviews with columns for id, title, dateWatched, and rating
    connection.commit() #commits the changes to the database
    connection.close() #closes the connection to the database


app = Flask(__name__) #creates a new web application

APIKey = "80e56bb69b5b76bdccb8df79f57f71dd"

def searchMovies(searchInput):
    url = "https://api.themoviedb.org/3/search/movie" #the URL for the movie database API
    parameters = {
        "api_key": APIKey,
        "query": searchInput 
    } # parameters for the request 
    response = requests.get(url, params=parameters) #sends a request to the API
    data = response.json() 
    return data["results"] #returns the results from the API response

def getDetails(movieId):
    url = f"https://api.themoviedb.org/3/movie/{movieId}?append_to_response=credits" #the URL for the movie database API
    parameters = {"api_key": APIKey} # parameters for the request
    response = requests.get(url, params=parameters) #sends a request to the API
    data = response.json()

    director = ""
    for crew_member in data["credits"]["crew"]:
        if crew_member["job"] == "Director":
            director = crew_member["name"]
    data["director"] = director
    return data #returns the results from the API response

@app.route("/", methods=["GET", "POST"]) #defines the route for the home page
def home():
    movieList = [] #creates an empty list to store the search results
    if request.method == "POST": 
        searchInput = request.form["movie"].strip()
        movieList = searchMovies(searchInput) #calls the searchMovies function with the search input
        if searchInput:
            movieList = searchMovies(searchInput) #calls the searchMovies function with the search input
    connection = createConnection() #creates a connection to the database

    reviews = connection.execute(""" SELECT * FROM reviews ORDER BY dateWatched DESC """).fetchall() #fetches all the reviews from the database
    connection.close() #closes the connection to the database

    return render_template("index.html", movies=movieList, reviews=reviews) #renders the index.html template with the search results and logged movies

@app.route("/edit/<int:reviewId>")
def editReview(reviewId):
    connection = createConnection() #creates a connection to the database
    review = connection.execute("SELECT * FROM reviews WHERE id = ?", (reviewId,)).fetchone() #fetches the review with the given ID from the database
    connection.close() #closes the connection to the database
    movie = getDetails(review["tmdb_id"]) #calls the getDetails function with the movie ID
    return render_template("movie.html", review=review, movie=movie, editing=True) #renders the edit.html template with the review details

@app.route("/update/<int:reviewId>", methods=["POST"]) #defines the route for the update page
def updateReview(reviewId):
    rating = request.form["rating"] #gets the rating from the form
    if rating == "": #if the rating is empty
        rating = "N/A" #set the rating to N/A
    else: 
        rating = f"{rating}/10" #otherwise, set the rating to the value entered by the user

    review = request.form["review"]
    dateWatched = request.form["dateWatched"]

    connection = createConnection() #creates a connection to the database
    connection.execute(
        "UPDATE reviews SET rating = ?, review = ?, dateWatched = ? WHERE id = ?",
        (rating, review, dateWatched, reviewId)
    ) #updates the review with the given ID in the database
    connection.commit() 
    connection.close()

    return redirect("/") #redirects the user to the home page

@app.route("/details/<int:movieId>") #defines the route for the details page
def moviePage(movieId):
    movie = getDetails(movieId) #calls the getDetails function with the movie ID
    return render_template("movie.html", movie=movie) #renders the details.html template with the movie details

@app.route("/log/<int:movieId>", methods=["POST"]) #defines the route for the log page#
def logMovie(movieId):
    rating = request.form["rating"] #gets the rating from the form
    if rating == "": #if the rating is empty
        rating = "N/A" #set the rating to N/A
    else: 
        rating = f"{rating}/10" #otherwise, set the rating to the value entered by the user

    review = request.form["review"]
    dateWatched = request.form["dateWatched"]

    movie = getDetails(movieId) #calls the getDetails function with the movie ID
    title = movie["title"] #gets the title of the movie
    connection = createConnection() #creates a connection to the database

    connection.execute(
        "INSERT INTO reviews (tmdb_id, title, rating, review, dateWatched) VALUES (?, ?, ?, ?, ?)",
        (movieId, title, rating, review, dateWatched)
    )
    connection.commit() 
    connection.close()

    return redirect("/") #redirects the user to the home page



    
if __name__ == "__main__": 
    createTable() #creates the movies table if it doesn't exist
    app.run(debug=True) 