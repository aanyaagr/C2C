from datetime import datetime, timedelta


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
        # Check for any overlap with already scheduled events
        overlap = any(not (end_time <= event['start'] or start_time >= event['end']) for event in scheduled)
        
        if not overlap:
            return start_time, end_time
            
        start_time += step
        
    return None, None


def schedule_daily_tasks(tasks, day, blocks, person_type, MEAL_TIMES):
    """
    Schedules tasks for a single day, without adding breaks.
    """
    scheduled = []
    
    # Add fixed meal times first
    for meal in MEAL_TIMES.get(person_type, []):
        start_time = datetime.combine(day, datetime.strptime(meal['start_time'], '%H:%M').time())
        end_time = datetime.combine(day, datetime.strptime(meal['end_time'], '%H:%M').time())
        scheduled.append({'title': meal['title'], 'start': start_time, 'end': end_time, 'category': meal['category']})

    lectures = []
    customs = []
    flexible_tasks = []

    for task in tasks:
        if task['category'] == 'lecture':
            lectures.append(task)
        elif task['category'] == 'custom':
            customs.append(task)
        else:
            flexible_tasks.append(task)
            
    # Add lectures
    for lecture in lectures:
        start_time_str = lecture['start_time']
        end_time_str = lecture['end_time']
        start_time = datetime.combine(day, datetime.strptime(start_time_str, '%H:%M').time())
        end_time = datetime.combine(day, datetime.strptime(end_time_str, '%H:%M').time())
        scheduled.append({'title': lecture['title'], 'start': start_time, 'end': end_time, 'category': 'lecture'})

    # Add custom tasks with fixed times
    for custom_task in customs:
        start_time_str = custom_task['start_time']
        end_time_str = custom_task['end_time']
        start_time = datetime.combine(day, datetime.strptime(start_time_str, '%H:%M').time())
        end_time = datetime.combine(day, datetime.strptime(end_time_str, '%H:%M').time())
        scheduled.append({'title': custom_task['title'], 'start': start_time, 'end': end_time, 'category': 'custom'})
    
    scheduled.sort(key=lambda x: x['start'])
    
    # Schedule flexible tasks
    for task in flexible_tasks:
        category = task['category'].lower()
        
        # Determine the correct time blocks for the category
        time_blocks = blocks.get(category, [(9, 20)])
        
        start_slot, end_slot = None, None
        for hour_start, hour_end in time_blocks:
            start_slot, end_slot = find_next_slot(day, scheduled, hour_start, hour_end, int(task['duration']))
            if start_slot:
                break
        
        if start_slot is None:
            continue

        scheduled.append({'title': task['title'], 'start': start_slot, 'end': end_slot, 'category': category})
        scheduled.sort(key=lambda x: x['start'])
    
    return scheduled


def schedule_weekly_tasks(tasks, start_day, blocks, person_type, MEAL_TIMES):
    """
    Schedules tasks for an entire week, without adding breaks.
    """
    scheduled = []
    lectures = []
    customs = []
    flexible_tasks = []

    for task in tasks:
        if task['category'] == 'lecture':
            lectures.append(task)
        elif task['category'] == 'custom':
            customs.append(task)
        else:
            flexible_tasks.append({'title': task['title'], 'category': task['category'], 'minutes_left': int(task['weekly_hours']) * 60})
            
    # Add fixed meal times for each day of the week
    for day_offset in range(7):
        day = start_day + timedelta(days=day_offset)
        for meal in MEAL_TIMES.get(person_type, []):
            start_time = datetime.combine(day, datetime.strptime(meal['start_time'], '%H:%M').time())
            end_time = datetime.combine(day, datetime.strptime(meal['end_time'], '%H:%M').time())
            scheduled.append({'title': meal['title'], 'start': start_time, 'end': end_time, 'category': meal['category']})

    # Add lectures for each day
    for day_offset in range(7):
        day = start_day + timedelta(days=day_offset)
        for lecture in lectures:
            start_time_str = lecture['start_time']
            end_time_str = lecture['end_time']
            start_time = datetime.combine(day, datetime.strptime(start_time_str, '%H:%M').time())
            end_time = datetime.combine(day, datetime.strptime(end_time_str, '%H:%M').time())
            scheduled.append({'title': lecture['title'], 'start': start_time, 'end': end_time, 'category': 'lecture'})

    # Add custom tasks with fixed times for each day
    for day_offset in range(7):
        day = start_day + timedelta(days=day_offset)
        for custom_task in customs:
            start_time_str = custom_task['start_time']
            end_time_str = custom_task['end_time']
            start_time = datetime.combine(day, datetime.strptime(start_time_str, '%H:%M').time())
            end_time = datetime.combine(day, datetime.strptime(end_time_str, '%H:%M').time())
            scheduled.append({'title': custom_task['title'], 'start': start_time, 'end': end_time, 'category': 'custom'})
    
    scheduled.sort(key=lambda x: x['start'])

    # Schedule flexible tasks across the week
    for day_offset in range(7):
        day = start_day + timedelta(days=day_offset)
        for task in flexible_tasks:
            while task['minutes_left'] > 0:
                category = task['category'].lower()
                time_blocks = blocks.get(category, [(9, 20)])
                
                chunk_duration = min(60, task['minutes_left'])
                
                start_slot, end_slot = None, None
                
                for hour_start, hour_end in time_blocks:
                    if hour_start > hour_end:  # Handle night person's overnight blocks
                        # Try to schedule on the current day first
                        start_slot, end_slot = find_next_slot(day, scheduled, hour_start, 24, chunk_duration)
                        if start_slot:
                            break
                        # Then try to schedule on the next day
                        next_day = day + timedelta(days=1)
                        start_slot, end_slot = find_next_slot(next_day, scheduled, 0, hour_end, chunk_duration)
                        if start_slot:
                            break
                    else:
                        start_slot, end_slot = find_next_slot(day, scheduled, hour_start, hour_end, chunk_duration)
                        if start_slot:
                            break

                if start_slot is None:
                    break
                
                scheduled.append({'title': task['title'], 'start': start_slot, 'end': end_slot, 'category': category})
                task['minutes_left'] -= chunk_duration

    scheduled.sort(key=lambda x: x['start'])
    return scheduled
