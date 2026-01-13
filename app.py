"""
Meal Planner - A simple web app for planning family meals
Main Flask application file
"""
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from datetime import datetime, date, timedelta
import sqlite3
import random
import os

app = Flask(__name__)

# Configuration from environment variables (with sensible defaults for local dev)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Database file path - different locations for different environments
if os.environ.get('FLY_IO'):
    # Fly.io: Use persistent volume mounted at /data
    DATABASE = '/data/meals.db'
elif os.environ.get('RENDER'):
    # Render: Use /tmp (ephemeral, resets on deploy)
    DATABASE = '/tmp/meals.db'
else:
    # Local development
    DATABASE = 'meals.db'


def get_db():
    """Connect to the SQLite database."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # This lets us access columns by name
    return conn


def init_db():
    """Create the database tables if they don't exist."""
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS meals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            date_cooked DATE,
            protein_type TEXT,
            vegetables TEXT,
            cooking_time INTEGER
        )
    ''')
    conn.commit()
    conn.close()


def get_week_bounds():
    """Get the start (Sunday) and end (Thursday) of the current week."""
    today = date.today()
    days_since_sunday = (today.weekday() + 1) % 7
    start_of_week = today - timedelta(days=days_since_sunday)
    end_of_week = start_of_week + timedelta(days=4)  # Thursday
    return start_of_week, end_of_week


# Initialize database when app starts
init_db()


@app.route('/health')
def health_check():
    """Health check endpoint for Fly.io to verify the app is running."""
    try:
        # Test database connection
        conn = get_db()
        conn.execute('SELECT 1')
        conn.close()
        return jsonify({'status': 'healthy', 'database': 'connected'}), 200
    except Exception as e:
        return jsonify({'status': 'unhealthy', 'error': str(e)}), 500


@app.route('/')
def home():
    """Home page - Shows this week's meals (Sunday to Thursday)."""
    conn = get_db()
    start_of_week, end_of_week = get_week_bounds()

    # Fetch meals cooked this week
    meals = conn.execute('''
        SELECT * FROM meals
        WHERE date_cooked BETWEEN ? AND ?
        ORDER BY date_cooked
    ''', (start_of_week, end_of_week)).fetchall()

    conn.close()

    return render_template('home.html',
                         meals=meals,
                         start_of_week=start_of_week,
                         end_of_week=end_of_week)


@app.route('/add', methods=['GET', 'POST'])
def add_meal():
    """Add Meal page - Form to log a new meal."""
    if request.method == 'POST':
        # Get form data
        name = request.form['name']
        description = request.form.get('description', '')
        date_cooked = request.form.get('date_cooked', date.today().isoformat())
        protein_type = request.form.get('protein_type', '')
        vegetables = request.form.get('vegetables', '')
        cooking_time = request.form.get('cooking_time', '')

        # Convert cooking_time to integer or None
        cooking_time = int(cooking_time) if cooking_time else None

        # Save to database
        conn = get_db()
        conn.execute('''
            INSERT INTO meals (name, description, date_cooked, protein_type, vegetables, cooking_time)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, description, date_cooked, protein_type, vegetables, cooking_time))
        conn.commit()
        conn.close()

        flash(f'"{name}" has been added to your meal history!', 'success')
        return redirect(url_for('home'))

    # For GET request, show the form with today's date as default
    return render_template('add_meal.html', today=date.today().isoformat())


@app.route('/history')
def meal_history():
    """Meal History page - Shows all logged meals."""
    conn = get_db()
    meals = conn.execute('''
        SELECT * FROM meals ORDER BY date_cooked DESC
    ''').fetchall()
    conn.close()

    return render_template('history.html', meals=meals)


@app.route('/generate')
def generate_plan():
    """Generate Plan page - Weekly meal planning with recommendations."""
    conn = get_db()

    # Get unique meal count for display
    unique_meals = conn.execute('''
        SELECT COUNT(DISTINCT name) as count FROM meals
    ''').fetchone()['count']

    # Check if there are meals this week already
    start_of_week, end_of_week = get_week_bounds()
    this_week_meals = conn.execute('''
        SELECT * FROM meals
        WHERE date_cooked BETWEEN ? AND ?
        ORDER BY date_cooked
    ''', (start_of_week, end_of_week)).fetchall()

    conn.close()

    return render_template('generate.html',
                         unique_meals=unique_meals,
                         this_week_meals=this_week_meals,
                         start_of_week=start_of_week,
                         end_of_week=end_of_week)


@app.route('/api/recommendations')
def get_recommendations():
    """API endpoint to get meal recommendations."""
    conn = get_db()

    # Get meals cooked in the last 2 weeks
    two_weeks_ago = date.today() - timedelta(days=14)

    recent_meal_names = conn.execute('''
        SELECT DISTINCT name FROM meals
        WHERE date_cooked >= ?
    ''', (two_weeks_ago,)).fetchall()
    recent_names = [m['name'] for m in recent_meal_names]

    # Get all unique meals with their most recent cook date
    all_meals = conn.execute('''
        SELECT name, description, protein_type, vegetables, cooking_time,
               MAX(date_cooked) as last_cooked
        FROM meals
        GROUP BY name
        ORDER BY last_cooked ASC
    ''').fetchall()

    # Filter out recently cooked meals
    available_meals = []
    for meal in all_meals:
        if meal['name'] not in recent_names:
            available_meals.append({
                'name': meal['name'],
                'description': meal['description'],
                'protein_type': meal['protein_type'],
                'vegetables': meal['vegetables'],
                'cooking_time': meal['cooking_time'],
                'last_cooked': meal['last_cooked']
            })

    conn.close()

    # Shuffle and take up to 5
    random.shuffle(available_meals)
    recommendations = available_meals[:5]

    # If we don't have enough, add placeholders
    placeholders_needed = 5 - len(recommendations)

    return jsonify({
        'recommendations': recommendations,
        'placeholders_needed': placeholders_needed,
        'total_available': len(available_meals)
    })


@app.route('/api/confirm-plan', methods=['POST'])
def confirm_plan():
    """API endpoint to confirm and save the weekly plan."""
    data = request.get_json()
    meals = data.get('meals', [])

    if not meals:
        return jsonify({'success': False, 'error': 'No meals provided'}), 400

    conn = get_db()
    start_of_week, end_of_week = get_week_bounds()

    # Generate dates for Sunday through Thursday
    plan_dates = [start_of_week + timedelta(days=i) for i in range(5)]

    # Add each meal to the database with a date from this week
    for i, meal in enumerate(meals[:5]):
        meal_date = plan_dates[i] if i < len(plan_dates) else plan_dates[-1]

        # Look up the original meal data
        original = conn.execute('''
            SELECT description, protein_type, vegetables, cooking_time
            FROM meals WHERE name = ?
            ORDER BY date_cooked DESC LIMIT 1
        ''', (meal['name'],)).fetchone()

        if original:
            conn.execute('''
                INSERT INTO meals (name, description, date_cooked, protein_type, vegetables, cooking_time)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (meal['name'], original['description'], meal_date.isoformat(),
                  original['protein_type'], original['vegetables'], original['cooking_time']))
        else:
            # For placeholder meals that don't exist yet
            conn.execute('''
                INSERT INTO meals (name, description, date_cooked, protein_type, vegetables, cooking_time)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (meal['name'], '', meal_date.isoformat(), '', '', None))

    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': f'Added {len(meals)} meals to this week\'s plan'})


@app.route('/delete/<int:meal_id>', methods=['POST'])
def delete_meal(meal_id):
    """Delete a meal from history."""
    conn = get_db()
    conn.execute('DELETE FROM meals WHERE id = ?', (meal_id,))
    conn.commit()
    conn.close()

    flash('Meal deleted successfully!', 'success')
    return redirect(url_for('meal_history'))


@app.route('/api/seed-database', methods=['POST'])
def seed_database():
    """Add sample meals for testing the recommendation feature."""
    sample_meals = [
        {
            'name': 'Grilled Chicken with Roasted Vegetables',
            'description': 'Juicy grilled chicken breast served with a medley of roasted seasonal vegetables.',
            'protein_type': 'Chicken',
            'vegetables': 'Bell peppers, zucchini, onions',
            'cooking_time': 35
        },
        {
            'name': 'Beef Stir Fry with Broccoli',
            'description': 'Tender beef strips stir-fried with fresh broccoli in a savory sauce.',
            'protein_type': 'Beef',
            'vegetables': 'Broccoli, garlic, ginger',
            'cooking_time': 25
        },
        {
            'name': 'Baked Salmon with Asparagus',
            'description': 'Oven-baked salmon fillet with lemon and herbs, alongside roasted asparagus.',
            'protein_type': 'Salmon',
            'vegetables': 'Asparagus, lemon, dill',
            'cooking_time': 30
        },
        {
            'name': 'Pork Chops with Sweet Potato',
            'description': 'Pan-seared pork chops with a side of mashed sweet potato.',
            'protein_type': 'Pork',
            'vegetables': 'Sweet potato, rosemary',
            'cooking_time': 40
        },
        {
            'name': 'Vegetarian Pasta Primavera',
            'description': 'Colorful pasta loaded with fresh spring vegetables in a light garlic sauce.',
            'protein_type': 'None',
            'vegetables': 'Tomatoes, spinach, mushrooms, bell peppers',
            'cooking_time': 25
        },
        {
            'name': 'Chicken Tacos with Black Beans',
            'description': 'Seasoned chicken tacos topped with black beans, salsa, and fresh cilantro.',
            'protein_type': 'Chicken',
            'vegetables': 'Black beans, tomatoes, lettuce, cilantro',
            'cooking_time': 30
        },
        {
            'name': 'Teriyaki Salmon with Rice',
            'description': 'Glazed teriyaki salmon served over steamed jasmine rice.',
            'protein_type': 'Salmon',
            'vegetables': 'Green onions, sesame seeds',
            'cooking_time': 25
        },
        {
            'name': 'Beef and Veggie Kabobs',
            'description': 'Grilled beef kabobs with colorful vegetables on skewers.',
            'protein_type': 'Beef',
            'vegetables': 'Bell peppers, onions, mushrooms, zucchini',
            'cooking_time': 35
        },
        {
            'name': 'Lemon Herb Chicken with Green Beans',
            'description': 'Bright and zesty lemon herb chicken with sautéed green beans.',
            'protein_type': 'Chicken',
            'vegetables': 'Green beans, lemon, parsley',
            'cooking_time': 30
        },
        {
            'name': 'Shrimp Scampi with Zucchini',
            'description': 'Garlic butter shrimp scampi served over spiralized zucchini noodles.',
            'protein_type': 'Shrimp',
            'vegetables': 'Zucchini, garlic, parsley',
            'cooking_time': 20
        }
    ]

    conn = get_db()

    # Generate dates 3-4 weeks ago (spread across 10 days)
    base_date = date.today() - timedelta(days=25)

    for i, meal in enumerate(sample_meals):
        # Spread meals across days 21-30 days ago
        meal_date = base_date + timedelta(days=i % 10)

        conn.execute('''
            INSERT INTO meals (name, description, date_cooked, protein_type, vegetables, cooking_time)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (meal['name'], meal['description'], meal_date.isoformat(),
              meal['protein_type'], meal['vegetables'], meal['cooking_time']))

    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': f'Added {len(sample_meals)} sample meals to the database'})


if __name__ == '__main__':
    # Run the app
    # In production (Render), gunicorn runs the app instead
    debug_mode = os.environ.get('FLASK_DEBUG', 'true').lower() == 'true'
    port = int(os.environ.get('PORT', 5001))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
