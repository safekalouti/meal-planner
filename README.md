# Family Meal Planner

A simple web application to help your family track and plan meals.

## Project Structure

```
meal-planner/
├── app.py              # Main Flask application (all the Python code)
├── meals.db            # SQLite database (created automatically when you run the app)
├── README.md           # This file
├── templates/          # HTML templates
│   ├── base.html       # Base template with navigation (shared by all pages)
│   ├── home.html       # Home page - shows this week's meals
│   ├── add_meal.html   # Form to add a new meal
│   ├── history.html    # List of all meals you've logged
│   └── generate.html   # Placeholder for meal plan generation
└── static/
    └── style.css       # All the styling (mobile-friendly!)
```

## What Each File Does

### `app.py`
The main application file. Contains:
- Database setup (creates the meals table automatically)
- Routes for each page (home, add meal, history, generate plan)
- Logic for saving and retrieving meals

### `templates/base.html`
The "skeleton" that all pages share. Includes the navigation bar and footer. Other templates "extend" this file so we don't repeat the same HTML everywhere.

### `templates/home.html`
Shows meals you've cooked this week (Monday-Sunday). Great for seeing what you've already made.

### `templates/add_meal.html`
A form to log a meal. You can enter:
- Meal name (required)
- Description (optional - good for notes)
- Date cooked
- Protein type (chicken, beef, fish, etc.)
- Vegetables used
- How long it took to cook

### `templates/history.html`
Shows ALL meals you've ever logged, newest first. You can delete meals from here too.

### `templates/generate.html`
A placeholder page for future meal plan generation. For now, it shows your recent meals.

### `static/style.css`
All the styling. Uses a green color scheme and is designed to work well on phones.

## How to Run the Application

### Step 1: Install Python (if you don't have it)
Check if Python is installed by opening Terminal and typing:
```bash
python3 --version
```
If you see a version number (like 3.9.0), you're good! If not, download Python from https://python.org

### Step 2: Install Flask
Open Terminal and run:
```bash
pip3 install flask
```

### Step 3: Run the Application
Navigate to the meal-planner folder and run:
```bash
cd /Users/safe/Documents/meal-planner
python3 app.py
```

You should see output like:
```
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

### Step 4: Open in Browser
- On your computer: Go to http://localhost:5000
- On your phone (same WiFi): Use the http://192.168.x.x:5000 address shown in Terminal

## What You Should See

1. **Home Page**: Shows "This Week's Meals" with the current week's dates. If you haven't added any meals yet, you'll see a message encouraging you to add your first meal.

2. **Add Meal Page**: A form with fields for meal name, description, date, protein type, vegetables, and cooking time. Fill it out and click "Save Meal".

3. **History Page**: Shows all meals you've logged, with the most recent at the top. Each meal shows its details and has a "Delete" button.

4. **Generate Plan Page**: Shows a "Coming Soon" message with a preview of planned features.

## Tips

- **To stop the app**: Press `Ctrl+C` in Terminal
- **Your data is saved**: The `meals.db` file stores all your meals. Even if you stop and restart the app, your meals will still be there.
- **Phone access**: For your wife to use it on her phone, make sure she's on the same WiFi network and uses the 192.168.x.x address.

## Troubleshooting

**"Address already in use"**: Another app is using port 5000. Either close it, or change `port=5000` to `port=5001` in app.py

**"Module not found: flask"**: Run `pip3 install flask` again

**Page looks broken on phone**: Make sure you're loading the full URL with http://

## Next Steps (Future Improvements)

Once you're comfortable with the app, you could add:
- Edit existing meals
- Mark meals as "favorites"
- Generate weekly meal plans automatically
- Shopping list generation
- Recipe links or photos
