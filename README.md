# Showcase Video: https://youtu.be/0fufbKiuAWc

# How To Use

To run the program, launch the `Project.exe` file included in the download. That's all. If you want to launch the
source code, import the folder into your code editor of choice (e.g. PyCharm, VS Code) and run `main.py`.

Use the mouse to aim where you want to slice. Use Left Click to slice the polygon, and Right Click to change aiming
modes.
- Static mode rotates the slice line around the centre of the polygon. Easier to aim, but a bit boring. (Default)
- Free mode centers the slice line on your mouse cursor and rotates it based on its velocity. Gives more freedom,
but a little harder to aim.

**Note:** Don't move the `Project.exe` file out of the folder it's in! If you really need to launch it from elsewhere,
create a shortcut to the `.exe` and move *that* out of the folder. The program needs the scripts and audio files in
the right file paths to work properly.

# Project Description

This is a relatively silly project made using Pygame.

You slice up a polygon (either a square or a hexagon, you get to pick!) and the program shows you data on the slices,
including a highlight of the biggest/smallest slices, the mean area of the slices, and the number of pieces you cut
the poor polygon into. You monster.

The program implements a custom quicksort to sort the pieces of the polygon by area. This is used to find the largest
and smallest areas. Classes, functions, and various data types were also used extensively in the code.

Pygame doesn't have much to work with when it comes to polygons and lines, other than a function to draw them using a
list of coordinates. Because of this, I used Shapely to do most of the polygon and line math in the program. Before I
knew about Shapely, I tried to make my own sort of library to handle the math myself. This did not go well, but I've
kept the old files in the repository as proof of process.

# Lessons Learned

1. Linear algebra is very useful for computer programming, which frustrates me because I was hoping it would be something
I wouldn't need to worry about after this year. I used it in a lot of functions; notably `split_and_separate()` and
`get_slice_line()`.
2. I didn't realize just how similar Python's data structure was to Godot until I wrote `pizza: List[Polygon] = ...` and
realized they worked exactly the same. It was a fun epiphany to have, but I'm surprised I didn't know about this earlier.
3. I learned a lot of miscellaneous stuff about Pygame, and I exercised and expanded on my programming skills and
problem-solving as a whole. I can't count the amount of times in this project I found myself drawing diagrams on MS Paint.

# Opportunities
1. In my opinion, by far the biggest thing that I could improve is the cleanliness of the code. As the codebase expanded,
I found myself getting caught on my previous decisions and having to work around them more and more, as I'd already made
too much progress to personally justify remaking large sections of the code. For this project, the code does exactly
what it needs to do; but for something on a larger scale or something that I'd be actively maintaining, I'd definitely
want to have cleaner and more thought-out code.
2. I think that if I did this project again, I'd like to have some sort of graph to visually represent the areas of the
polygon's pieces. Seeing that update in real-time would be pretty cool.
3. I think that improved visuals, such as actual images being cut up would be very cool to see. I'm not sure if that
example is  something I could realistically do with Pygame, though, as Surface objects can only be axis-aligned
rectangles.

# Wins
I think the things that I'm most proud of in this program are:
1. Making the GUI classes by hand with no frame of reference. I completely freestyled them, and admittedly, it shows;
but I'm still quite proud of making a GUI framework that is both functional and relatively easy to build off of.
2. Making a modified quick sort algorithm that takes a list of tuples as input and sorts by the second value. While
the implementation was admittedly simple, figuring out how to do it was something I was proud of, and I feel like it
showcases my understanding of data types well.
3. I'm quite happy with problem-solving the `split_and_separate()` function. While splitting a polygon is a one-liner
thanks to Shapely, separating them used elements of linear algebra that I learned in MATH 110 this semester, and seeing
my knowledge from two different courses coming together was very cool.

# AI Acknowledgement / Programming Process

**Generative AI was not used in any aspect of this project's creation.** I am wholly against the use of generative AI
and will not willingly participate in its use.

I already had an existing understanding of Pygame going into this project, as I used it to make simple games throughout
high school. However, I largely relied on the [Shapely documentation](https://shapely.readthedocs.io/en/stable/) to
learn how to use it, and occasionally checked forums such as Stack Overflow for ideas on how to approach certain
problems (such as the separating part of the `split_and_separate()` function in `main.py`.)

# Credits

### The two sound effects used are sourced from [freesound.org](https://freesound.org/). No other external assets are used.

Button Click 1.wav by Mellau -- https://freesound.org/s/506054/ -- Licence: Attribution NonCommercial 4.0

Knife Attack Slash by qubodup -- https://freesound.org/s/727592/ -- Licence: Attribution 4.0