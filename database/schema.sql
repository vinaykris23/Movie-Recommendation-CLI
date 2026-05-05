-- ============================================
-- Movie Recommendation App - MySQL Schema
-- ============================================

CREATE DATABASE IF NOT EXISTS movie_db;
USE movie_db;

-- Genres Table
CREATE TABLE IF NOT EXISTS genres (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- Movies Table (UNIQUE on title prevents duplicate inserts)
CREATE TABLE IF NOT EXISTS movies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    genre_id INT,
    release_year INT,
    rating DECIMAL(3,1),
    director VARCHAR(100),
    duration_min INT,
    description TEXT,
    language VARCHAR(50) DEFAULT 'English',
    UNIQUE KEY unique_movie_title (title),
    FOREIGN KEY (genre_id) REFERENCES genres(id)
);

-- Add UNIQUE constraint to existing installations (safe to run multiple times)
ALTER TABLE movies ADD UNIQUE KEY unique_movie_title (title);

-- Users Table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User Watchlist
CREATE TABLE IF NOT EXISTS watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    movie_id INT,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    watched BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (movie_id) REFERENCES movies(id),
    UNIQUE KEY unique_watchlist (user_id, movie_id)
);

-- User Ratings
CREATE TABLE IF NOT EXISTS user_ratings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    movie_id INT,
    rating DECIMAL(2,1),
    review TEXT,
    rated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (movie_id) REFERENCES movies(id),
    UNIQUE KEY unique_rating (user_id, movie_id)
);

-- ============================================
-- Seed Data - Genres
-- ============================================
INSERT IGNORE INTO genres (name) VALUES
('Action'), ('Comedy'), ('Drama'), ('Horror'), ('Sci-Fi'),
('Romance'), ('Thriller'), ('Animation'), ('Documentary'), ('Fantasy');

-- ============================================
-- Seed Data - Movies (INSERT IGNORE = safe to re-run, UNIQUE title prevents duplicates)
-- ============================================
INSERT IGNORE INTO movies (title, genre_id, release_year, rating, director, duration_min, description, language) VALUES
-- Action
('The Dark Knight', 1, 2008, 9.0, 'Christopher Nolan', 152, 'Batman faces the Joker, a criminal mastermind who wants to plunge Gotham into anarchy.', 'English'),
('Mad Max: Fury Road', 1, 2015, 8.1, 'George Miller', 120, 'A woman rebels against a tyrannical ruler in the post-apocalyptic desert wasteland.', 'English'),
('John Wick', 1, 2014, 7.4, 'Chad Stahelski', 101, 'An ex-hitman comes out of retirement to track down the gangsters that took everything from him.', 'English'),
('Avengers: Endgame', 1, 2019, 8.4, 'Russo Brothers', 181, 'The Avengers assemble to reverse Thanos''s actions and restore balance to the universe.', 'English'),
('Top Gun: Maverick', 1, 2022, 8.3, 'Joseph Kosinski', 130, 'Maverick faces his past while training a group of Top Gun graduates for a mission.', 'English'),

-- Comedy
('The Grand Budapest Hotel', 2, 2014, 8.1, 'Wes Anderson', 99, 'Adventures of a legendary concierge and his protégé at a famous European hotel.', 'English'),
('Superbad', 2, 2007, 7.6, 'Greg Mottola', 113, 'Two high school friends try to get alcohol for a party and experience many misadventures.', 'English'),
('Knives Out', 2, 2019, 7.9, 'Rian Johnson', 130, 'A detective investigates the death of a patriarch of an eccentric, combative family.', 'English'),

-- Drama
('The Shawshank Redemption', 3, 1994, 9.3, 'Frank Darabont', 142, 'Two imprisoned men bond over years, finding solace and redemption through acts of decency.', 'English'),
('Forrest Gump', 3, 1994, 8.8, 'Robert Zemeckis', 142, 'The story of a man with low IQ who witnesses and inadvertently influences historical events.', 'English'),
('Parasite', 3, 2019, 8.5, 'Bong Joon-ho', 132, 'A poor family schemes to become employed by a wealthy family and infiltrate their household.', 'Korean'),
('The Godfather', 3, 1972, 9.2, 'Francis Ford Coppola', 175, 'The aging patriarch of an organized crime dynasty transfers control to his reluctant son.', 'English'),

-- Horror
('Get Out', 4, 2017, 7.7, 'Jordan Peele', 104, 'A young Black man visits his White girlfriend''s family estate and uncovers disturbing secrets.', 'English'),
('A Quiet Place', 4, 2018, 7.5, 'John Krasinski', 90, 'A family struggles to survive in a post-apocalyptic world inhabited by blind monsters.', 'English'),
('Hereditary', 4, 2018, 7.3, 'Ari Aster', 127, 'A grieving family is haunted by a mysterious presence after their grandmother passes away.', 'English'),

-- Sci-Fi
('Interstellar', 5, 2014, 8.6, 'Christopher Nolan', 169, 'A team of explorers travel through a wormhole in space to ensure humanity''s survival.', 'English'),
('The Matrix', 5, 1999, 8.7, 'Wachowski Sisters', 136, 'A hacker discovers that reality as he knows it is a simulation and joins a rebellion.', 'English'),
('Arrival', 5, 2016, 7.9, 'Denis Villeneuve', 116, 'A linguist works with the military to communicate with alien lifeforms after their craft lands.', 'English'),
('Dune', 5, 2021, 8.0, 'Denis Villeneuve', 155, 'A noble family becomes embroiled in a war for control over the galaxy''s most valuable asset.', 'English'),
('Blade Runner 2049', 5, 2017, 8.0, 'Denis Villeneuve', 164, 'A blade runner discovers a secret that could plunge society into chaos.', 'English'),

-- Romance
('La La Land', 6, 2016, 8.0, 'Damien Chazelle', 128, 'An aspiring actress and jazz musician fall in love while chasing their dreams in Los Angeles.', 'English'),
('Before Sunrise', 6, 1995, 8.1, 'Richard Linklater', 101, 'A chance encounter on a train leads two strangers to spend a night together in Vienna.', 'English'),

-- Thriller
('Gone Girl', 7, 2014, 8.1, 'David Fincher', 149, 'On the day of his wedding anniversary, a man becomes the main suspect in his wife''s disappearance.', 'English'),
('Se7en', 7, 1995, 8.6, 'David Fincher', 127, 'Two detectives hunt a serial killer who uses the seven deadly sins as motives.', 'English'),
('Prisoners', 7, 2013, 8.1, 'Denis Villeneuve', 153, 'When two girls go missing, a desperate father takes matters into his own hands.', 'English'),

-- Animation
('Spider-Man: Into the Spider-Verse', 8, 2018, 8.4, 'Bob Persichetti', 117, 'Teen Miles Morales becomes Spider-Man and teams up with alternate universe counterparts.', 'English'),
('Spirited Away', 8, 2001, 8.6, 'Hayao Miyazaki', 125, 'A young girl wanders into a world ruled by gods, witches and spirits.', 'Japanese'),
('The Lion King', 8, 1994, 8.5, 'Roger Allers', 88, 'A young lion prince flees his kingdom after the murder of his father by his uncle.', 'English'),

-- Documentary
('Free Solo', 9, 2018, 8.2, 'Jimmy Chin', 100, 'Follows rock climber Alex Honnold as he attempts to free solo climb El Capitan.', 'English'),
('Making a Murderer', 9, 2015, 8.6, 'Laura Ricciardi', 60, 'Follows Steven Avery''s case of wrongful conviction and subsequent murder charges.', 'English'),

-- Fantasy
('The Lord of the Rings: Fellowship', 10, 2001, 8.8, 'Peter Jackson', 178, 'A hobbit sets out on a quest to destroy a powerful ring that could save or doom the world.', 'English'),
('Harry Potter and the Sorcerer''s Stone', 10, 2001, 7.6, 'Chris Columbus', 152, 'A young boy discovers he is a wizard and begins his education at Hogwarts.', 'English'),
('Pan''s Labyrinth', 10, 2006, 8.2, 'Guillermo del Toro', 118, 'A girl in post-war Spain escapes her harsh reality through an eerie but captivating fantasy world.', 'Spanish');
