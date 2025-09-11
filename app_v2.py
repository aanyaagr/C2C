from flask import Flask, jsonify, request, render_template
from scheduler import schedule_daily_tasks, schedule_weekly_tasks
from datetime import datetime, timedelta

app = Flask(__name__)

# Define the time blocks and meal times as they are constants specific to the scheduling logic.
MORNING_BLOCKS = {
    'focus':      [(5, 9)],
    'creative': [(15, 18)],
    'physical': [(18, 20)],
    'rest':       [(21, 23)],
}

NIGHT_BLOCKS = {
    'focus':      [(21, 23), (23, 2)], 
    'creative': [(11, 14)],
    'physical': [(14, 18)],
    'rest':       [(2, 5)],
}

MEAL_TIMES = {
    'morning': [
        {'title': 'Breakfast', 'start_time': '07:00', 'end_time': '08:00', 'category': 'meal'},
        {'title': 'Lunch', 'start_time': '12:30', 'end_time': '13:30', 'category': 'meal'},
        {'title': 'Dinner', 'start_time': '20:00', 'end_time': '21:00', 'category': 'meal'},
    ],
    'night': [
        {'title': 'Breakfast', 'start_time': '10:00', 'end_time': '11:00', 'category': 'meal'},
        {'title': 'Lunch', 'start_time': '12:30', 'end_time': '13:30', 'category': 'meal'},
        {'title': 'Dinner', 'start_time': '20:00', 'end_time': '21:00', 'category': 'meal'}
    ]
}

def tinyllama_suggestions(schedule):
    """
    Simulates the TinyLlama model's output for schedule suggestions.
    This function analyzes the schedule and suggests science-backed additions.
    """
    suggestions = []
    
    # Check for a gap after lunch for a power nap
    lunch_end = next((item['end'] for item in schedule if item['title'] == 'Lunch'), None)
    if lunch_end:
        lunch_end_dt = datetime.fromisoformat(lunch_end)
        nap_start = lunch_end_dt
        nap_end = nap_start + timedelta(minutes=20)
        suggestions.append({
            "title": "Power Nap",
            "start": nap_start.isoformat(),
            "end": nap_end.isoformat(),
            "color": "#32CD32",
            "reason": "A short nap after lunch improves alertness and cognitive performance for the rest of the afternoon."
        })

    # Suggest short exercise in the evening
    dinner_start = next((item['start'] for item in schedule if item['title'] == 'Dinner'), None)
    if dinner_start:
        dinner_start_dt = datetime.fromisoformat(dinner_start)
        exercise_start = dinner_start_dt - timedelta(minutes=60)
        exercise_end = dinner_start_dt - timedelta(minutes=30)
        suggestions.append({
            "title": "Short Exercise",
            "start": exercise_start.isoformat(),
            "end": exercise_end.isoformat(),
            "color": "#FF4500",
            "reason": "Physical activity helps to reduce stress, boost mood, and improve concentration for subsequent tasks."
        })
    
    # Suggest a quick review before bed
    last_event_end = max(datetime.fromisoformat(item['end']) for item in schedule)
    review_start = last_event_end + timedelta(minutes=30)
    review_end = review_start + timedelta(minutes=30)
    suggestions.append({
        "title": "Review Day's Work",
        "start": review_start.isoformat(),
        "end": review_end.isoformat(),
        "color": "#8A2BE2",
        "reason": "Reviewing new information before sleep aids in memory consolidation and long-term retention."
    })
    
    return suggestions

@app.route('/', methods=['GET', 'POST'])
def handle_requests():
    """
    This endpoint handles both GET and POST requests.
    - GET: Serves the HTML content to the user's browser.
    - POST: Handles the task scheduling logic from the form.
    """
    if request.method == 'GET':
        return render_template('index.html')
    
    data = request.json
    tasks = data.get('tasks', [])
    mode = data.get('mode', 'daily')
    person_type = data.get('person_type', 'morning')
    current_date_str = data.get('current_date')

    if person_type == 'morning':
        category_blocks = MORNING_BLOCKS
    else:
        category_blocks = NIGHT_BLOCKS
    
    # Use the date from the frontend if provided, otherwise use today's date
    if current_date_str:
        today = datetime.strptime(current_date_str, '%Y-%m-%d').date()
    else:
        today = datetime.now().date()

    if mode == 'daily':
        scheduled_events = schedule_daily_tasks(tasks, today, category_blocks, person_type, MEAL_TIMES)
    else: # mode == 'weekly'
        scheduled_events = schedule_weekly_tasks(tasks, today - timedelta(days=today.weekday()), category_blocks, person_type, MEAL_TIMES)
    
    fullcalendar_events = []
    category_colors = {
        'focus': '#2986cc',
        'creative': '#6cbf43',
        'physical': '#4599a7',
        'breaks': '#FFD700',
        'rest': '#add8e6',
        'lecture': '#d65f5f', 
        'meal': '#ff6347',
        'default': '#808080'
    }
    
    for event in scheduled_events:
        fullcalendar_events.append({
            'title': event['title'],
            'start': event['start'].isoformat(),
            'end': event['end'].isoformat(),
            'color': category_colors.get(event['category'], category_colors['default'])
        })
        
    return jsonify(fullcalendar_events)


@app.route('/get-suggestions', methods=['POST'])
def get_suggestions_endpoint():
    """
    Endpoint to provide AI-like suggestions.
    """
    data = request.json
    suggestions = tinyllama_suggestions(data)
    return jsonify(suggestions)


if __name__ == '__main__':
    app.run(debug=True)





