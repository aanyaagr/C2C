from flask import Flask, jsonify, request
from datetime import datetime, timedelta

app = Flask(__name__)

CATEGORY_BLOCKS = {
    'focus':    (9, 12),
    'creative': (13, 16),
    'physical': (17, 20),
    'breaks':   (12, 13),
}

HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Interactive Task Scheduler</title>
    <!-- Tailwind CSS for styling -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- FullCalendar CSS and JS -->
    <link href='https://cdn.jsdelivr.net/npm/fullcalendar@6.1.13/main.min.css' rel='stylesheet' />
    <script src='https://cdn.jsdelivr.net/npm/fullcalendar@6.1.13/index.global.min.js'></script>
    <style>
        .full-calendar-container {
            width: 100%;
            height: 100%;
            display: flex;
            flex-direction: column;
        }

        @media (min-width: 1024px) {
            .full-calendar-container {
                flex-direction: row;
            }
        }
    </style>
</head>
<body class="bg-gray-100 font-sans p-4 md:p-8">
    <div class="full-calendar-container max-w-7xl mx-auto space-y-8 lg:space-y-0 lg:space-x-8">

        <!-- Form Section -->
        <div class="bg-white p-6 rounded-lg shadow-xl w-full lg:w-1/3">
            <h1 class="text-3xl font-bold mb-6 text-gray-800 text-center">Schedule Your Day</h1>
            
            <form id="task-form" class="space-y-4">
                <div id="tasks-container" class="space-y-4">
                    <!-- Initial task input -->
                    <div class="task-input-group bg-gray-50 p-4 rounded-md border border-gray-200">
                        <div class="space-y-2">
                            <label class="block text-sm font-medium text-gray-700">Task Title</label>
                            <input type="text" name="title" placeholder="e.g., Portfolio Project" class="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                        </div>
                        <div class="mt-4 space-y-2">
                            <label class="block text-sm font-medium text-gray-700">Category</label>
                            <select name="category" class="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                                <option value="focus">Focus</option>
                                <option value="creative">Creative</option>
                                <option value="physical">Physical</option>
                                <option value="breaks">Breaks</option>
                            </select>
                        </div>
                        <div class="mt-4 space-y-2">
                            <label class="block text-sm font-medium text-gray-700">Duration (minutes)</label>
                            <input type="number" name="duration" placeholder="e.g., 60" min="15" step="15" class="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                        </div>
                    </div>
                </div>

                <div class="flex justify-end space-x-2 pt-4">
                    <button type="button" id="add-task-btn" class="px-4 py-2 bg-gray-200 text-gray-700 rounded-md shadow-sm hover:bg-gray-300 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-gray-500">
                        Add Task
                    </button>
                    <button type="submit" class="px-4 py-2 bg-blue-600 text-white font-semibold rounded-md shadow-sm hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500">
                        Schedule
                    </button>
                </div>
            </form>
            <div id="message-box" class="mt-4 text-center text-sm font-medium text-red-500 hidden"></div>
        </div>

        <!-- Calendar Section -->
        <div class="bg-white p-6 rounded-lg shadow-xl w-full lg:w-2/3">
            <div id='calendar' class="full-calendar-h"></div>
        </div>

    </div>

    <script>
        document.addEventListener('DOMContentLoaded', function () {
            const calendarEl = document.getElementById('calendar');
            const form = document.getElementById('task-form');
            const tasksContainer = document.getElementById('tasks-container');
            const addTaskBtn = document.getElementById('add-task-btn');
            const messageBox = document.getElementById('message-box');

            // Initialize the calendar
            const calendar = new FullCalendar.Calendar(calendarEl, {
                initialView: 'timeGridWeek',
                headerToolbar: {
                    left: 'prev,next today',
                    center: 'title',
                    right: 'timeGridWeek,timeGridDay'
                },
                slotMinTime: "08:00:00",
                slotMaxTime: "21:00:00",
                allDaySlot: false,
                initialDate: new Date(),
                events: []
            });
            calendar.render();

            // Function to add a new task input group to the form
            function addTaskGroup() {
                const newTaskGroup = document.createElement('div');
                newTaskGroup.className = 'task-input-group bg-gray-50 p-4 rounded-md border border-gray-200 mt-4';
                newTaskGroup.innerHTML = `
                    <div class="flex justify-end">
                        <button type="button" class="remove-task-btn text-gray-400 hover:text-red-500">&times;</button>
                    </div>
                    <div class="space-y-2">
                        <label class="block text-sm font-medium text-gray-700">Task Title</label>
                        <input type="text" name="title" placeholder="e.g., Math Lecture" class="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                    </div>
                    <div class="mt-4 space-y-2">
                        <label class="block text-sm font-medium text-gray-700">Category</label>
                        <select name="category" class="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                            <option value="focus">Focus</option>
                            <option value="creative">Creative</option>
                            <option value="physical">Physical</option>
                            <option value="breaks">Breaks</option>
                        </select>
                    </div>
                    <div class="mt-4 space-y-2">
                        <label class="block text-sm font-medium text-gray-700">Duration (minutes)</label>
                        <input type="number" name="duration" placeholder="e.g., 60" min="15" step="15" class="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500">
                    </div>
                `;
                tasksContainer.appendChild(newTaskGroup);
            }

            // Event listener for the "Add Task" button
            addTaskBtn.addEventListener('click', addTaskGroup);

            // Event delegation for removing a task
            tasksContainer.addEventListener('click', function(event) {
                if (event.target.classList.contains('remove-task-btn')) {
                    const taskGroup = event.target.closest('.task-input-group');
                    if (taskGroup) {
                        taskGroup.remove();
                    }
                }
            });

            // Handle form submission
            form.addEventListener('submit', async function(event) {
                event.preventDefault();
                messageBox.classList.add('hidden');
                
                // Collect form data from all task input groups
                const tasks = [];
                const taskGroups = document.querySelectorAll('.task-input-group');
                let hasEmptyField = false;
                taskGroups.forEach(group => {
                    const title = group.querySelector('input[name="title"]').value.trim();
                    const category = group.querySelector('select[name="category"]').value;
                    const duration = group.querySelector('input[name="duration"]').value;

                    if (!title || !duration) {
                        hasEmptyField = true;
                    }
                    tasks.push({ title, category, duration });
                });

                if (hasEmptyField) {
                    messageBox.textContent = 'Please fill out all task fields.';
                    messageBox.classList.remove('hidden');
                    return;
                }

                try {
                    // Send data to the Flask backend
                    const response = await fetch('/', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({ tasks }),
                    });
                    
                    if (!response.ok) {
                        throw new Error('Network response was not ok');
                    }
                    
                    const scheduledEvents = await response.json();
                    
                    // Clear existing events and add the new ones
                    calendar.removeAllEvents();
                    calendar.addEventSource(scheduledEvents);
                    
                } catch (error) {
                    console.error('There was a problem with the fetch operation:', error);
                    messageBox.textContent = 'Failed to schedule tasks. Please try again.';
                    messageBox.classList.remove('hidden');
                }
            });
        });
    </script>
</body>
</html>
"""

def find_next_slot(day, scheduled, hour_start, hour_end, duration_minutes):
    """
    Finds the next available time slot for a task.
    Iterates through a day in 15-minute steps to find a non-overlapping slot.
    """
    step = timedelta(minutes=15)
    start_time = datetime.combine(day, datetime.min.time()).replace(hour=hour_start)
    end_limit = datetime.combine(day, datetime.min.time()).replace(hour=hour_end)
    
    while start_time + timedelta(minutes=duration_minutes) <= end_limit:
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        overlap = any(not (end_time <= event['start'] or start_time >= event['end']) for event in scheduled)
        
        if not overlap:
            return start_time, end_time
            
        start_time += step
        
    return None, None

def schedule_tasks(tasks, day):
    """
    Schedules task for the day
    finds next available slot after sorting it 
    """
    scheduled = []
    
    for task in tasks:
        category = task['category'].lower()
        hours = CATEGORY_BLOCKS.get(category, (9, 20))
        duration = int(task['duration'])
        
        start_slot, end_slot = find_next_slot(day, scheduled, hours[0], hours[1], duration)
        
        
        if start_slot is None:
            if scheduled:
                start_slot = scheduled[-1]['end']
                end_slot = start_slot + timedelta(minutes=duration)
            else:
                
                start_slot = datetime.combine(day, datetime.min.time()).replace(hour=hours[0])
                end_slot = start_slot + timedelta(minutes=duration)
        
        scheduled.append({'title': task['title'], 'start': start_slot, 'end': end_slot, 'category': category})
        
        scheduled.sort(key=lambda x: x['start'])
        
    return scheduled

@app.route('/', methods=['GET', 'POST'])
def handle_requests():
    """
    end point gets both get and post 
    - Get serves html concept
    - post is to handle task scheduling logic
    """
    if request.method == 'GET':
        return HTML_CONTENT
    
    # POST request
    data = request.json
    tasks = data.get('tasks', [])
    
    today = datetime.now().date()
    scheduled_events = schedule_tasks(tasks, today)
    
    
    fullcalendar_events = []
    
    category_colors = {
        'focus': '#2986cc',
        'creative': '#6cbf43',
        'physical': "#a77445",
        'breaks': "#a04284",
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

if __name__ == '__main__':
    app.run(debug=True)
