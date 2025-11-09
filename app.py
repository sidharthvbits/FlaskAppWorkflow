from flask import Flask, render_template, request, redirect, url_for, flash
import re
import os
from config import config

app = Flask(__name__)

# Load configuration
env = os.environ.get('FLASK_ENV', 'development')
app.config.from_object(config[env])

workouts = []

def parse_duration(duration_str):
    """
    Parse duration from various formats:
    - "10" or "10m" or "10 m" -> 10 minutes
    - "ten minutes" -> 10 minutes
    - "200s" or "200 s" -> 3.33 minutes (rounded)
    - "1h" or "1 h" -> 60 minutes
    """
    if not duration_str:
        raise ValueError("Duration cannot be empty")
    
    duration_str = duration_str.strip().lower()
    
    # Word to number mapping
    word_to_num = {
        'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
        'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
        'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20,
        'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70,
        'eighty': 80, 'ninety': 90, 'hundred': 100
    }
    
    # Pattern for "ten minutes", "five mins", etc.
    word_pattern = r'^([a-z]+)\s*(minutes?|mins?|seconds?|secs?|hours?|hrs?)?$'
    match = re.match(word_pattern, duration_str)
    if match:
        word = match.group(1)
        unit = match.group(2) if match.group(2) else 'minutes'
        
        if word in word_to_num:
            value = word_to_num[word]
            return convert_to_minutes(value, unit)
    
    # Pattern for "10m", "10 m", "200s", "200 s", "1h", "1 h"
    number_pattern = r'^(\d+\.?\d*)\s*([a-z]+)?$'
    match = re.match(number_pattern, duration_str)
    if match:
        value = float(match.group(1))
        unit = match.group(2) if match.group(2) else 'minutes'
        return convert_to_minutes(value, unit)
    
    raise ValueError(f"Invalid duration format: {duration_str}")

def convert_to_minutes(value, unit):
    """Convert various time units to minutes"""
    unit = unit.lower() if unit else 'minutes'
    
    if unit in ['m', 'min', 'mins', 'minute', 'minutes']:
        return round(value, 2)
    elif unit in ['s', 'sec', 'secs', 'second', 'seconds']:
        return round(value / 60, 2)
    elif unit in ['h', 'hr', 'hrs', 'hour', 'hours']:
        return round(value * 60, 2)
    else:
        raise ValueError(f"Unknown unit: {unit}")

@app.route('/')
def index():
    version = f"{app.config['VERSION']}.{app.config['BUILD_NUMBER']}"
    return render_template('index.html', workouts=workouts, version=version)

@app.route('/health')
def health():
    """Health check endpoint"""
    return {
        'status': 'healthy',
        'version': app.config['VERSION'],
        'build': app.config['BUILD_NUMBER']
    }, 200

@app.route('/version')
def version():
    """Version endpoint"""
    return {
        'version': app.config['VERSION'],
        'build_number': app.config['BUILD_NUMBER'],
        'environment': app.config['ENV']
    }, 200

@app.route('/add_workout', methods=['POST'])
def add_workout():
    workout = request.form.get('workout')
    duration_str = request.form.get('duration')
    
    if not workout or not duration_str:
        flash('Please enter both workout and duration.', 'error')
        return redirect(url_for('index'))
    
    try:
        duration = parse_duration(duration_str)
        workouts.append({"workout": workout, "duration": duration})
        flash(f"'{workout}' added successfully!", 'success')
    except ValueError as e:
        flash(f'Invalid duration: {str(e)}', 'error')
    
    return redirect(url_for('index'))

@app.route('/clear_workouts', methods=['POST'])
def clear_workouts():
    """Helper route for testing"""
    workouts.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
