from admissions.utils import get_upcoming_events


def notifications_context(request):
    upcoming_events = get_upcoming_events()
    
    total_count = (
        upcoming_events['holidays'].count() +
        upcoming_events['festivals'].count() +
        upcoming_events['activities'].count() +
        upcoming_events['exams'].count() +
        upcoming_events['exam_schedules'].count()
    )

    return {
        'notification_count': total_count,
        'upcoming_events': upcoming_events
    }
